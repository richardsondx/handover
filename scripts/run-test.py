#!/usr/bin/env python3
"""Isolated test runner for Handover research mode.

Run from the repo root:

  python3 scripts/run-test.py --spec SPEC.json --log LOG.jsonl \
      --key-file KEY.hex --expected-prev-head HEX \
      --test-id TEST_ID --author IDENTITY

The spec file is JSON:

  {"command": ["python3", "probe.py"],
   "inputs": {"probe.py": "path/to/probe.py"},
   "artifacts": ["out.json"],
   "timeoutSec": 60}

The runner copies the declared inputs into a fresh temp dir, hashes
each one, appends a sealed start record to the log, runs the command
in the temp dir with a scrubbed environment (shell=False, timeout),
hashes the declared artifacts, and appends a sealed finish record.
Each append is fsynced before the runner moves on.

--expected-prev-head is required. It is the recordHash of the log's
current last record, or the word "genesis" for a new log. The runner
verifies the whole existing chain and its head before appending, and
exits 3 without appending on any mismatch. This is the supervisor
anchor: the supervisor launches the runner, reads the printed head,
and holds it outside the log.

On success the runner prints three lines:

  RUNID <run id>
  HEAD <recordHash of the finish record>
  RUNLOGREF <finish seq>:<finish recordHash>

The graph's provenance record for this test carries runId and
runLogRef exactly as printed here; the checker resolves them against
the log.

The runner exits 0 when the execution completed and was logged,
whatever the test's own exit code was. A run and a pass are different
facts; the finish record carries the exit code.

Stdlib only. Trust limits: the temp dir is not hermetic. The command
runs under the same user, can read files outside the temp dir by
absolute path, and can reach the network. Declared inputs are the
only inputs hashed. See README.md for the full trust limits.
"""

import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provenance_lib as pl

SCRUBBED_ENV_KEYS = ("PATH", "LANG", "LC_ALL")


def utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def read_log(log_path):
    if not log_path.exists():
        return []
    records = []
    for line in log_path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            records.append(json.loads(line))
    return records


def append_record(log_path, record):
    with open(log_path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, sort_keys=True) + "\n")
        fh.flush()
        os.fsync(fh.fileno())


def base_environment(timeout_sec):
    return {
        "os": platform.system().lower(),
        "arch": platform.machine(),
        "pythonVersion": platform.python_version(),
        "cwd": "",  # filled with the temp dir at run time
        "envKeys": sorted(SCRUBBED_ENV_KEYS) + ["PYTHONHASHSEED"],
        "timeoutSec": timeout_sec,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run one frozen test spec in isolation and log sealed provenance records.")
    parser.add_argument("--spec", required=True, help="path to the frozen spec JSON")
    parser.add_argument("--log", required=True, help="path to the JSONL run log")
    parser.add_argument("--key-file", help="path to a file holding the per-run key as hex")
    parser.add_argument("--expected-prev-head", required=True,
                        help="recordHash of the log's current head, or 'genesis' for a new log")
    parser.add_argument("--test-id", required=True)
    parser.add_argument("--author", required=True)
    args = parser.parse_args(argv)

    key_hex = os.environ.get("HANDOVER_RUN_KEY")
    try:
        key = pl.load_key(key_file=args.key_file, key_hex=key_hex if not args.key_file else None)
    except (ValueError, OSError) as exc:
        print(f"FAIL runner: cannot load key: {exc}", file=sys.stderr)
        return 2

    log_path = Path(args.log)
    try:
        existing = read_log(log_path)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"FAIL runner: cannot read existing log: {exc}", file=sys.stderr)
        return 3
    errors = pl.verify_chain(key, existing)
    if errors:
        print(f"FAIL runner: existing log does not verify: {errors[0]}", file=sys.stderr)
        return 3
    expected = pl.GENESIS_HASH if args.expected_prev_head == "genesis" else args.expected_prev_head
    head = pl.chain_head(existing)
    if head != expected:
        print(f"FAIL runner: log head {head} does not match --expected-prev-head {expected}; nothing appended", file=sys.stderr)
        return 3

    try:
        spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"FAIL runner: cannot read spec: {exc}", file=sys.stderr)
        return 2
    command = spec.get("command")
    if not isinstance(command, list) or not command or not all(isinstance(c, str) for c in command):
        print("FAIL runner: spec command must be a non-empty list of strings", file=sys.stderr)
        return 2
    inputs = spec.get("inputs", {})
    if not isinstance(inputs, dict):
        print("FAIL runner: spec inputs must be an object of name to path", file=sys.stderr)
        return 2
    artifacts = spec.get("artifacts", [])
    timeout_sec = spec.get("timeoutSec", 60)
    if not isinstance(timeout_sec, int) or isinstance(timeout_sec, bool) or timeout_sec <= 0:
        print("FAIL runner: spec timeoutSec must be a positive integer", file=sys.stderr)
        return 2

    input_hashes = {}
    for name, src in inputs.items():
        try:
            input_hashes[name] = pl.file_hash(src)
        except OSError as exc:
            print(f"FAIL runner: cannot hash input {name!r}: {exc}", file=sys.stderr)
            return 2
    frozen_spec = {
        "testId": args.test_id,
        "command": command,
        "inputs": input_hashes,
        "artifacts": artifacts,
        "timeoutSec": timeout_sec,
    }
    spec_sha = pl.content_hash(frozen_spec)
    input_sha = pl.content_hash(input_hashes)
    # The graph-form spec: the research graph's provenance record
    # carries testSpec as {command: string, inputSha: string}. The
    # runner derives that form from the frozen spec and freezes its
    # hash too, so the checker can bind the graph record to this run.
    graph_spec = {"command": " ".join(command), "inputSha": input_sha}
    graph_spec_sha = pl.content_hash(graph_spec)
    run_id = uuid.uuid4().hex
    runner_version = pl.file_hash(Path(__file__).resolve())

    seq = len(existing)
    start = pl.seal_record(key, {
        "type": "start", "seq": seq, "prevHash": head,
        "runId": run_id, "testId": args.test_id, "author": args.author,
        "specSha": spec_sha, "graphSpecSha": graph_spec_sha, "inputSha": input_sha,
        "startedAt": utc_now(), "runnerVersion": runner_version,
        "isolationMode": "tempdir",
        "environment": dict(base_environment(timeout_sec), cwd="<tempdir>"),
    })
    append_record(log_path, start)

    env = {k: os.environ[k] for k in SCRUBBED_ENV_KEYS if k in os.environ}
    env["PYTHONHASHSEED"] = "0"
    started = time.monotonic()
    timed_out = False
    with tempfile.TemporaryDirectory(prefix="handover-run-") as tmp:
        tmp_path = Path(tmp)
        for name, src in inputs.items():
            dest = tmp_path / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dest)
        try:
            proc = subprocess.run(command, cwd=tmp, env=env, shell=False,
                                  capture_output=True, text=True,
                                  timeout=timeout_sec, errors="replace")
            stdout, stderr, exit_code = proc.stdout, proc.stderr, proc.returncode
        except subprocess.TimeoutExpired as exc:
            timed_out = True
            stdout = (exc.stdout or "") if isinstance(exc.stdout, str) else ""
            stderr = (exc.stderr or "") if isinstance(exc.stderr, str) else ""
            exit_code = -1
        duration_ms = int((time.monotonic() - started) * 1000)
        artifact_hashes = {}
        missing = []
        for name in artifacts:
            candidate = tmp_path / name
            if candidate.is_file():
                artifact_hashes[name] = pl.file_hash(candidate)
            else:
                missing.append(name)
        finish_env = dict(base_environment(timeout_sec), cwd="<tempdir>", durationMs=duration_ms)

    runner_output = {
        "stdout": stdout,
        "exitCode": exit_code,
        "environment": finish_env,
        "artifactHashes": artifact_hashes,
    }
    finish = pl.seal_record(key, {
        "type": "finish", "seq": seq + 1, "prevHash": start["recordHash"],
        "runId": run_id, "testId": args.test_id, "startSeq": seq,
        "specSha": spec_sha, "graphSpecSha": graph_spec_sha,
        "runnerOutputSha": pl.content_hash(runner_output),
        "runnerOutput": runner_output,
        "stderr": stderr,
        "timedOut": timed_out,
        "missingArtifacts": missing,
        "finishedAt": utc_now(), "durationMs": duration_ms,
    })
    append_record(log_path, finish)
    print(f"RUNID {run_id}")
    print(f"HEAD {finish['recordHash']}")
    print(f"RUNLOGREF {finish['seq']}:{finish['recordHash']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
