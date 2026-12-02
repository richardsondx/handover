#!/usr/bin/env python3
"""Tests for scripts/run-test.py. Stdlib only.

Run from the repo root: python3 scripts/test_run_test.py
Exit 0 only when every test passes.
"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / "scripts" / "run-test.py"
sys.path.insert(0, str(ROOT / "scripts"))
import provenance_lib as pl

KEY = bytes(range(32))


class RunnerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        (self.dir / "key.hex").write_text(KEY.hex())
        (self.dir / "probe.py").write_text(
            "import pathlib\n"
            "print('probe ran')\n"
            "pathlib.Path('out.txt').write_text('result\\n')\n")
        self.log = self.dir / "run.jsonl"

    def tearDown(self):
        self.tmp.cleanup()

    def write_spec(self, name, spec):
        path = self.dir / name
        path.write_text(json.dumps(spec))
        return path

    def run_runner(self, spec, head="genesis", test_id="t1"):
        return subprocess.run(
            [sys.executable, str(RUNNER), "--spec", str(spec), "--log", str(self.log),
             "--key-file", str(self.dir / "key.hex"), "--expected-prev-head", head,
             "--test-id", test_id, "--author", "author-1"],
            capture_output=True, text=True)

    def records(self):
        return [json.loads(line) for line in self.log.read_text().splitlines() if line.strip()]

    def good_spec(self):
        return self.write_spec("spec.json", {
            "command": [sys.executable, "probe.py"],
            "inputs": {"probe.py": str(self.dir / "probe.py")},
            "artifacts": ["out.txt"],
            "timeoutSec": 30,
        })

    def test_end_to_end_two_records_and_head(self):
        proc = self.run_runner(self.good_spec())
        self.assertEqual(proc.returncode, 0, proc.stderr)
        records = self.records()
        self.assertEqual(len(records), 2)
        self.assertEqual(pl.verify_chain(KEY, records), [])
        head_line = [l for l in proc.stdout.splitlines() if l.startswith("HEAD ")][0]
        self.assertEqual(head_line.split()[1], records[-1]["recordHash"])
        finish = records[1]
        self.assertEqual(finish["runnerOutput"]["stdout"], "probe ran\n")
        self.assertEqual(finish["runnerOutput"]["exitCode"], 0)
        self.assertIn("out.txt", finish["runnerOutput"]["artifactHashes"])
        # The start record froze the spec before the finish existed.
        self.assertEqual(records[0]["specSha"], finish["specSha"])

    def test_second_run_chains_onto_head(self):
        first = self.run_runner(self.good_spec())
        head = [l for l in first.stdout.splitlines() if l.startswith("HEAD ")][0].split()[1]
        second = self.run_runner(self.good_spec(), head=head, test_id="t2")
        self.assertEqual(second.returncode, 0, second.stderr)
        records = self.records()
        self.assertEqual(len(records), 4)
        self.assertEqual(pl.verify_chain(KEY, records), [])

    def test_wrong_expected_head_appends_nothing(self):
        proc = self.run_runner(self.good_spec(), head="f" * 64)
        self.assertEqual(proc.returncode, 3)
        self.assertFalse(self.log.exists())

    def test_nonzero_exit_is_captured_not_fatal(self):
        spec = self.write_spec("fail.json", {
            "command": [sys.executable, "-c", "import sys; sys.exit(7)"],
            "inputs": {}, "artifacts": [], "timeoutSec": 30})
        proc = self.run_runner(spec)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(self.records()[1]["runnerOutput"]["exitCode"], 7)

    def test_timeout_is_captured(self):
        spec = self.write_spec("slow.json", {
            "command": [sys.executable, "-c", "import time; time.sleep(30)"],
            "inputs": {}, "artifacts": [], "timeoutSec": 1})
        proc = self.run_runner(spec)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        finish = self.records()[1]
        self.assertEqual(finish["runnerOutput"]["exitCode"], -1)
        self.assertTrue(finish["timedOut"])

    def test_tampered_existing_log_blocks_append(self):
        self.run_runner(self.good_spec())
        lines = self.log.read_text().splitlines()
        record = json.loads(lines[0])
        record["author"] = "mallory"
        lines[0] = json.dumps(record, sort_keys=True)
        self.log.write_text("\n".join(lines) + "\n")
        head = json.loads(lines[1])["recordHash"]
        proc = self.run_runner(self.good_spec(), head=head, test_id="t2")
        self.assertEqual(proc.returncode, 3)


if __name__ == "__main__":
    unittest.main(verbosity=1)
