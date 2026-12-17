"""Agent-side bootstrap. Keep user projects separate from Handover state."""
import argparse
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace

import finalize_run
import verify_run as verify


def discover(project):
    project = project.resolve(strict=True)
    markers = ["package.json", "pyproject.toml", "Cargo.toml", "go.mod", "Makefile",
               "tests", "test", "playwright.config.ts", "playwright.config.js",
               "pytest.ini", ".github/workflows", "AGENTS.md"]
    return {
        "project": str(project),
        "inspect": [name for name in markers if (project / name).exists()],
        "codex": shutil.which("codex"),
        "host_verifier": bool(os.getenv("HANDOVER_VERIFIER")),
        "judge_adapter": bool(os.getenv("HANDOVER_JUDGE")),
    }


def reviewer(role):
    path = os.getenv("HANDOVER_" + role.upper())
    mode = "process"
    if not path and role == "verifier":
        path = shutil.which("codex")
        mode = "codex"
    verify.require(path and Path(path).is_absolute() and os.access(path, os.X_OK),
                   "No available " + role + " executable")
    return dict(path=path, sha256=verify.pl.file_hash(path), mode=mode)


def question(data):
    """Review a proposed answer using only explicitly selected local evidence."""
    source = Path(data["project"]).resolve(strict=True)
    verify.require(data["question"].strip() and data["answer"].strip(), "missing question or answer")
    files = data["files"]
    verify.require(isinstance(files, list) and files, "missing evidence")
    plan = dict(verifier=reviewer("verifier"), timeout=120)
    with tempfile.TemporaryDirectory(prefix="handover-question-") as directory:
        snapshot = Path(directory).resolve()
        for name in files:
            relative = Path(name)
            verify.require(not relative.is_absolute() and ".." not in relative.parts,
                           "invalid evidence path")
            original = source / relative
            verify.require(original.resolve().is_relative_to(source) and original.is_file()
                           and not original.is_symlink(), "invalid evidence file")
            destination = snapshot / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(original, destination)
        hashes = verify.tree(snapshot)
        payload = dict(session=secrets.token_hex(16), role="verifier",
                       request=data["question"], proposed_answer=data["answer"],
                       snapshot=str(snapshot), evidence=str(snapshot), evidence_hashes=hashes,
                       challenge="Derive the answer from the files. Cite supporting paths. "
                                 "Missing evidence requires INCONCLUSIVE.")
        review = verify.adapter(plan, "verifier", payload)
        verify.require(verify.tree(snapshot) == hashes and all(
            verify.pl.file_hash(source / path) == digest for path, digest in hashes.items()
        ), "evidence changed during review")
        return dict(review, evidence=hashes, answer_digest=verify.pl.content_hash(data["answer"]))


def prepare(plan):
    """Pin the supervisor's proposed scope before Stage 2 approval."""
    plan = dict(plan)
    plan["artifact"] = str(Path(plan["artifact"]).resolve())
    plan["verifier"] = reviewer("verifier")
    if plan.get("judge_off_approved") is not True:
        plan["judge"] = reviewer("judge")
    plan.setdefault("timeout", 120)
    plan.setdefault("repairs", 0)
    verify.require(plan["author"].strip() and plan["checks"] and plan["challenge"].strip(),
                   "missing author, checks or challenge")
    root = Path(tempfile.mkdtemp(prefix="handover-run-")).resolve()
    verify.require(not root.is_relative_to(Path(plan["artifact"])), "use a separate artifact directory")
    verify.write(root / "plan.json", plan)
    key = root / "key"
    with key.open("x") as handle:
        os.chmod(key, 0o600)
        handle.write(secrets.token_hex(32))
    return dict(directory=str(root), plan=plan, digest=verify.pl.content_hash(plan))


def finish(data):
    root = Path(data["directory"]).resolve(strict=True)
    record = Path(data["record"]).resolve(strict=True)
    state = root / "state"
    key = root / "key"
    args = SimpleNamespace(plan=root / "plan.json", plan_sha=data["approved_digest"],
                           record=record, state_dir=state, key_file=key)
    if verify.run(args):
        return 2
    result, code = finalize_run.finalize(verify.read(record), str(state), key_file=str(key),
                                        record_base_dir=str(record.parent))
    print(json.dumps(result))
    return code


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["discover", "question", "prepare", "finish"])
    args = parser.parse_args()
    try:
        if args.action == "discover":
            result = discover(Path.cwd())
        else:
            data = json.load(sys.stdin)
            if args.action == "finish":
                return finish(data)
            result = question(data) if args.action == "question" else prepare(data)
        print(json.dumps(result))
        return 0 if result.get("verdict", "PASS") == "PASS" else 2
    except (OSError, ValueError, KeyError, TypeError, AttributeError, subprocess.SubprocessError) as exc:
        print(json.dumps({"verdict": "INCONCLUSIVE", "reason": str(exc)}))
        return 2


if __name__ == "__main__":
    sys.exit(main())
