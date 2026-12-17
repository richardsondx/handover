#!/usr/bin/env python3
"""Exercise the shipped Research-mode checker against before/after records."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = ROOT / "skills/handover/examples/research-evals/research-mode/fixtures"


class ResearchChecks(unittest.TestCase):
    def setUp(self):
        self.graph = json.loads((FIXTURES / "valid-yang-mills.json").read_text())
        self.graph["researchChecksVersion"] = 1
        self.audit = {
            "targetVersion": self.graph["target"]["version"],
            "obligationId": "spectral-gap",
            "coverage": "limited",
            "coverageNote": "Search incomplete; construction full text unavailable.",
            "sources": [],
            "decision": "continue",
            "nextAction": "Run only the finite-box control, independent of the missing text.",
        }
        for route in self.graph["routes"]:
            route["frontierAudit"] = copy.deepcopy(self.audit)
        self.audit = self.graph["routes"][0]["frontierAudit"]
        self.obligation = self.graph["obligations"][0]

    def test_priority_atlas(self):
        receipt = dict(schema="priority-atlas/1", priority="unresolved",
                       frontierAudit=copy.deepcopy(self.audit), targetSHA256="a"*64,
                       searchSHA256="b"*64, claims=[dict(status="unresolved",
                       reason="Abstract only", sources=["source"])])
        self.graph["routes"][0]["priorityAtlas"] = receipt
        self.run_graph(True)
        receipt["priority"] = "novel"
        self.run_graph(False, "Priority Atlas")
        receipt["priority"] = "unresolved"
        receipt["frontierAudit"]["targetVersion"] = "stale"
        self.run_graph(False, "Priority Atlas")

    def run_graph(self, success, expected=""):
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "graph.json"
            file.write_text(json.dumps(self.graph))
            run = subprocess.run(
                [sys.executable, str(ROOT / "scripts/check-research-mode.py"), str(file)],
                capture_output=True, text=True, check=False,
            )
        self.assertEqual(run.returncode, 0 if success else 1, run.stdout + run.stderr)
        self.assertIn(expected, run.stdout)

    def attack(self, verdict):
        self.obligation["ambiguityAttack"] = {
            "targetVersion": self.graph["target"]["version"],
            "evidenceRef": "finite-lag control v1",
            "inference": "The available lag excludes soft spectrum.",
            "verdict": verdict,
            "basis": "Different spectral measures agree on the finite lag.",
            "nextAction": "Identify an all-state bound in the actual theory.",
        }

    def settle(self):
        self.obligation.update(status="formally proved", evidence={"status": "formally proved"})

    def test_limited_audit_keeps_scoped_work_open(self):
        self.attack("open")
        self.run_graph(True)

    def test_missing_audit_blocks_versioned_route(self):
        del self.graph["routes"][0]["frontierAudit"]
        self.run_graph(False, "lacks a complete frontierAudit")

    def test_abstract_cannot_drive_reuse(self):
        self.audit.update(decision="reuse", sources=[{
            "pin": "paper v1", "locator": "abstract", "scope": "finite volume",
            "inspection": "abstract",
        }])
        self.run_graph(False, "beyond its abstract")

    def test_stale_target_rejects_previous_audit(self):
        self.audit["targetVersion"] = "superseded"
        self.run_graph(False, "needs the current target")

    def test_unresolved_rival_blocks_settlement(self):
        self.settle()
        self.attack("inconclusive")
        self.run_graph(False, "leaves a settled obligation undecided")

    def test_missing_attack_blocks_settlement(self):
        self.settle()
        self.run_graph(False, "ambiguityAttack is missing")

    def test_resolved_attack_allows_scoped_settlement(self):
        self.settle()
        self.attack("resolved")
        self.obligation["ambiguityAttack"]["basis"] = "Independent proof directly establishes the claim."
        self.run_graph(True)

    def test_legacy_graph_still_loads(self):
        del self.graph["researchChecksVersion"]
        for route in self.graph["routes"]:
            del route["frontierAudit"]
        self.run_graph(True)


if __name__ == "__main__":
    unittest.main()
