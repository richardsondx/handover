#!/usr/bin/env python3
"""End-to-end and adversarial tests for strict provenance in
scripts/check-research-mode.py. Stdlib only.

Run from the repo root: python3 scripts/test_checker_provenance.py
Exit 0 only when every test passes.

The end-to-end case runs two tests through scripts/run-test.py,
assembles a research graph that marks both executed, and requires
the checker to pass in strict mode. Each adversarial case mutates
one thing and requires the checker to fail.
"""

import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHECKER = ROOT / "scripts" / "check-research-mode.py"
RUNNER = ROOT / "scripts" / "run-test.py"
sys.path.insert(0, str(ROOT / "scripts"))
import provenance_lib as pl

KEY = bytes(range(32))
AUTHOR = "test-author-01"
ADJUDICATOR = "adjudicator-02"


def graph_for(records, executed=("probe-a", "probe-b")):
    tests = []
    for tid in ("probe-a", "probe-b"):
        test = {
            "id": tid,
            "routesDistinguished": ["route-1"],
            "outcomes": [
                {"outcome": "signal found", "action": "Advance the route."},
                {"outcome": "no signal", "action": "Drop the route."},
                {"outcome": "inconclusive", "action": "Pick a sharper test."},
                {"outcome": "execution error", "action": "Fix the setup and stop."},
            ],
        }
        if tid in executed:
            test["executed"] = True
        tests.append(test)
    return {
        "target": {"statement": "A generic target statement.", "version": "v1", "source": "test fixture"},
        "obligations": [{"id": "ob-1", "status": "unverified", "dependsOn": []}],
        "routes": [{"id": "route-1", "rationale": "One route.", "bottleneck": "One bottleneck.",
                    "failureCondition": "One failure condition.", "status": "active"}],
        "tests": tests,
        "targetComplete": False,
        "provenance": records,
    }


class StrictProvenanceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        (self.dir / "key.hex").write_text(KEY.hex())
        (self.dir / "probe.py").write_text("print('probe output')\n")
        self.log = self.dir / "run.jsonl"
        self.head = "genesis"
        self.finishes = {}
        for tid in ("probe-a", "probe-b"):
            spec = self.dir / f"spec-{tid}.json"
            spec.write_text(json.dumps({
                "command": [sys.executable, "probe.py"],
                "inputs": {"probe.py": str(self.dir / "probe.py")},
                "artifacts": [], "timeoutSec": 30}))
            proc = subprocess.run(
                [sys.executable, str(RUNNER), "--spec", str(spec), "--log", str(self.log),
                 "--key-file", str(self.dir / "key.hex"), "--expected-prev-head", self.head,
                 "--test-id", tid, "--author", AUTHOR],
                capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            lines = dict(line.split(" ", 1) for line in proc.stdout.splitlines())
            self.head = lines["HEAD"]
            self.run_id = lines["RUNID"]
        records = [json.loads(l) for l in self.log.read_text().splitlines() if l.strip()]
        self.log_records = records
        self.graph_records = []
        for rec in records:
            if rec["type"] != "finish":
                continue
            start = next(r for r in records if r["type"] == "start" and r["runId"] == rec["runId"])
            # The graph testSpec is the graph form the runner derived
            # and froze as graphSpecSha in the start record.
            test_spec = {"command": " ".join([sys.executable, "probe.py"]),
                         "inputSha": start["inputSha"]}
            self.assertEqual(pl.content_hash(test_spec), start["graphSpecSha"])
            self.graph_records.append({
                "testId": rec["testId"],
                "author": AUTHOR,
                "adjudicator": ADJUDICATOR,
                "runId": rec["runId"],
                "testSpec": test_spec,
                "testSpecHash": start["graphSpecSha"],
                "runnerOutput": rec["runnerOutput"],
                "runnerOutputHash": rec["runnerOutputSha"],
                "runLogRef": f"{rec['seq']}:{rec['recordHash']}",
            })

    def tearDown(self):
        self.tmp.cleanup()

    def run_checker(self, graph, log=None, head="KEEP", key=True, extra=()):
        gpath = self.dir / "graph.json"
        gpath.write_text(json.dumps(graph))
        cmd = [sys.executable, str(CHECKER), str(gpath)]
        if log is not False:
            cmd += ["--run-log", str(log or self.log)]
        if key:
            cmd += ["--hmac-key-file", str(self.dir / "key.hex")]
        if head == "KEEP":
            cmd += ["--expected-head", self.head]
        elif head:
            cmd += ["--expected-head", head]
        cmd += list(extra)
        return subprocess.run(cmd, capture_output=True, text=True)

    def good_graph(self):
        return graph_for(copy.deepcopy(self.graph_records))

    # --- the pass case -------------------------------------------------
    def test_end_to_end_passes(self):
        proc = self.run_checker(self.good_graph())
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("verified against the run log", proc.stdout)

    def test_legacy_path_still_passes_without_flags(self):
        graph = self.good_graph()
        for test in graph["tests"]:
            test.pop("executed", None)
        for rec in graph["provenance"]:
            rec.pop("runId", None)
            rec["runLogRef"] = "run-logs/legacy.log"
        proc = self.run_checker(graph, log=False, head=None, key=False)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    # --- adversarial cases: each must fail ------------------------------
    def test_fabricated_record_fails(self):
        graph = self.good_graph()
        fake_spec = {"command": "python3 never_ran.py", "inputSha": "f" * 40}
        fake_output = {"stdout": "invented\n", "exitCode": 0,
                       "environment": {"os": "linux"}, "artifactHashes": {}}
        graph["provenance"][0] = {
            "testId": "probe-a", "author": AUTHOR, "adjudicator": ADJUDICATOR,
            "runId": "forged-run", "testSpec": fake_spec,
            "testSpecHash": pl.content_hash(fake_spec),
            "runnerOutput": fake_output,
            "runnerOutputHash": pl.content_hash(fake_output),
            "runLogRef": "0:" + "a" * 64}
        proc = self.run_checker(graph)
        self.assertNotEqual(proc.returncode, 0, proc.stdout)

    def test_fabricated_log_line_fails(self):
        lines = self.log.read_text().splitlines()
        forged = {"type": "finish", "seq": 99}
        forged["recordHash"] = pl.content_hash(forged)
        forged["recordHmac"] = "0" * 64
        (self.dir / "bad.jsonl").write_text("\n".join(lines + [json.dumps(forged)]) + "\n")
        proc = self.run_checker(self.good_graph(), log=self.dir / "bad.jsonl")
        self.assertNotEqual(proc.returncode, 0, proc.stdout)

    def test_edited_log_line_fails(self):
        records = [json.loads(l) for l in self.log.read_text().splitlines()]
        records[1]["runnerOutput"]["stdout"] = "edited\n"
        bad = self.dir / "edited.jsonl"
        bad.write_text("\n".join(json.dumps(r, sort_keys=True) for r in records) + "\n")
        proc = self.run_checker(self.good_graph(), log=bad)
        self.assertNotEqual(proc.returncode, 0, proc.stdout)

    def test_missing_record_fails(self):
        graph = self.good_graph()
        graph["provenance"] = graph["provenance"][:1]
        proc = self.run_checker(graph)
        self.assertNotEqual(proc.returncode, 0, proc.stdout)

    def test_reordered_records_fail(self):
        lines = self.log.read_text().splitlines()
        lines[0], lines[1] = lines[1], lines[0]
        bad = self.dir / "reordered.jsonl"
        bad.write_text("\n".join(lines) + "\n")
        proc = self.run_checker(self.good_graph(), log=bad)
        self.assertNotEqual(proc.returncode, 0, proc.stdout)

    def test_author_equals_adjudicator_fails(self):
        graph = self.good_graph()
        graph["provenance"][0]["adjudicator"] = AUTHOR
        proc = self.run_checker(graph)
        self.assertNotEqual(proc.returncode, 0, proc.stdout)

    def test_spec_changed_after_run_fails(self):
        graph = self.good_graph()
        rec = graph["provenance"][0]
        rec["testSpec"] = dict(rec["testSpec"], command=rec["testSpec"]["command"] + " --tampered")
        rec["testSpecHash"] = pl.content_hash(rec["testSpec"])  # legacy hashes stay valid
        proc = self.run_checker(graph)
        self.assertNotEqual(proc.returncode, 0, proc.stdout)

    def test_head_mismatch_fails(self):
        proc = self.run_checker(self.good_graph(), head="e" * 64)
        self.assertNotEqual(proc.returncode, 0, proc.stdout)

    def test_omitted_expected_head_fails(self):
        proc = self.run_checker(self.good_graph(), head=None)
        self.assertNotEqual(proc.returncode, 0, proc.stdout)

    def test_truncated_log_fails(self):
        lines = self.log.read_text().splitlines()
        bad = self.dir / "truncated.jsonl"
        bad.write_text("\n".join(lines[:-1]) + "\n")
        proc = self.run_checker(self.good_graph(), log=bad)
        self.assertNotEqual(proc.returncode, 0, proc.stdout)

    def test_executed_without_log_fails(self):
        proc = self.run_checker(self.good_graph(), log=False, head=None, key=False)
        self.assertNotEqual(proc.returncode, 0, proc.stdout)

    def test_duplicate_finish_fails(self):
        # Run probe-a a second time into the same log: v1 allows one
        # attempt per test per log.
        spec = self.dir / "spec-probe-a.json"
        proc = subprocess.run(
            [sys.executable, str(RUNNER), "--spec", str(spec), "--log", str(self.log),
             "--key-file", str(self.dir / "key.hex"), "--expected-prev-head", self.head,
             "--test-id", "probe-a", "--author", AUTHOR],
            capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        new_head = dict(l.split(" ", 1) for l in proc.stdout.splitlines())["HEAD"]
        proc = self.run_checker(self.good_graph(), head=new_head)
        self.assertNotEqual(proc.returncode, 0, proc.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=1)
