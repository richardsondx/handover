import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from campaign_graph import impact, snapshot, digest
from test_campaign import sample, policy
import test_research_checks as legacy


class Graph(unittest.TestCase):
    def test_dependency_change(self):
        def node(key, *deps):
            return dict(id=key, dependsOn=list(deps), status="unverified")

        a, b, c, d = node("a"), node("b", "a"), node("c", "b"), node("d", "a", "e")
        d["proofs"] = [dict(id=k, uses=[k], evidence="checked") for k in ("a", "e")]
        graph = dict(
            obligations=[a, b, c, d, node("e")],
            routes=[dict(id="r", status="abandoned", dependencies=["b"])],
        )
        old = snapshot(graph)
        a["claim"] = "corrected theorem"
        change = impact(old, graph)
        self.assertEqual(change["review"], ["a", "b", "c"])
        self.assertEqual(change["reopen"], ["r"])
        self.assertEqual(change["surviving"], {"d": ["e"]})

    def test_runner(self):
        case = legacy.ResearchChecks()
        case.setUp()
        g = case.graph
        g.update(
            researchChecksVersion=2, researchPasses=1, passesWithoutObligationChange=1
        )
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            rows = [sample(root, target=digest(g["target"]))]
            base = dict(
                target=g["target"]["statement"],
                scope=digest(g["target"]),
                initial="open",
            )
            claim = dict(
                parent=digest(base),
                author="A",
                route="wilson",
                burden="uniform rate",
                before="open",
                after="open",
                kind="unchanged",
                dependencies={},
                evidence=digest([rows[0]["campaign"]["evidence"]["sha256"]]),
                substitution="finite control only",
                reopen=None,
            )
            g["progressHistory"] = [base, dict(claim=claim, review=None)]
            trust = dict(policy(rows), graph=digest(g), basis=snapshot(g))
            ledger = root / "ledger"
            graph = root / "graph"
            config = root / "policy"
            ledger.write_text(json.dumps(rows[0]))
            graph.write_text(json.dumps(g))
            config.write_text(json.dumps(trust))
            cmd = [
                sys.executable,
                str(Path(__file__).with_name("check-research-mode.py")),
                str(graph),
            ]
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
            cmd += [
                "--ledger",
                str(ledger),
                "--artifacts",
                folder,
                "--campaign-policy",
                str(config),
            ]
            result = subprocess.run(cmd, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stdout)
            prior = snapshot(g)
            prior["wilson-transfer"]["claim"] = "superseded version"
            config.write_text(json.dumps(dict(trust, basis=prior)))
            self.assertIn(
                b"stale dependency", subprocess.run(cmd, capture_output=True).stdout
            )
            history = g.pop("progressHistory")
            graph.write_text(json.dumps(g))
            config.write_text(json.dumps(dict(trust, graph=digest(g))))
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
            g["progressHistory"] = history
            for key, value in (("route", "unrelated"), ("evidence", "fiction")):
                old = claim[key]
                claim[key] = value
                graph.write_text(json.dumps(g))
                config.write_text(json.dumps(dict(trust, graph=digest(g))))
                self.assertIn(
                    b"progress pass binding",
                    subprocess.run(cmd, capture_output=True).stdout,
                )
                claim[key] = old
            audit = g["routes"][0].pop("frontierAudit")
            graph.write_text(json.dumps(g))
            config.write_text(json.dumps(dict(trust, graph=digest(g))))
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
            g["routes"][0]["frontierAudit"] = audit
            g["researchPasses"] = 0
            graph.write_text(json.dumps(g))
            config.write_text(json.dumps(dict(trust, graph=digest(g))))
            self.assertIn(
                b"counters disagree", subprocess.run(cmd, capture_output=True).stdout
            )
