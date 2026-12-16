"""Synthetic, independently reproducible campaign contract tests."""

from hashlib import sha256
import json
from pathlib import Path
import tempfile
import unittest
from campaign import audit, digest, replay

SCOPE = dict(
    law="interacting",
    quantifier="all states",
    regime="physical",
    limit_order="mesh then time",
)


def sample(root, i=1, n=1, route="wilson", target="target"):
    data = f"outcome for input {i}".encode()
    path = root / str(i)
    path.write_bytes(data)
    receipt = sha256(data).hexdigest()
    c = dict(
        author="A",
        claim="decay",
        mechanism="pressure",
        input=str(i),
        before="open",
        after="finite control fails",
        discriminator=route,
        pass_action="extend",
        fail_action="replace",
        next_action="compare tails",
        maturity="empirical",
        route=route,
        target=target,
        evidence=dict(path=path.name, sha256=receipt),
        relation="clarified",
        residual="tail",
    )
    c["pass"] = n
    p = dict(
        id=str(i),
        run_id=str(n),
        blocker_id="spectral-gap",
        decision="replace",
        kind="research",
        counts=dict(research_completed=1, controls_completed=0),
    )
    if i > 1:
        p["delta"] = dict(
            against=str(i - 1),
            kind="input",
            before=str(i - 1),
            after=str(i),
            receipt=receipt,
            decision_effect="replace",
        )
    return dict(
        progress=p,
        campaign=c,
        required_scope=SCOPE.copy(),
        test_scope=SCOPE.copy(),
        execution_receipt=receipt,
        started=True,
        leaf="decay",
        baseline="unfiltered",
        fingerprint=str(i),
        acceptance="exclude tail",
        used=1,
        cap=3,
        witness="tiny mass",
        gap="mathematics",
        next_action=c["next_action"],
    )


def policy(rows):
    return dict(
        version=1,
        head=digest(rows),
        target=rows[-1]["campaign"]["target"],
        blockers={"spectral-gap": digest(SCOPE)},
        reviewers=["B"],
        reviews={
            r["progress"]["id"]: dict(
                row=digest(r),
                reviewer="B",
                challenge="limit?",
                ruling="finite only",
                accepted=True,
            )
            for r in rows
        },
    )


class Replay(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.rows = [
            sample(self.root, i, i, "route" + str((i - 1) // 2)) for i in range(1, 8)
        ]
        for r in self.rows[2:]:
            r["campaign"]["reframe"] = "new discriminator"

    def run_rows(self, rows):
        return replay(rows, policy(rows), self.root)

    def test_stalls(self):
        self.assertEqual(self.run_rows(self.rows[:2])["decision"], "reframe_or_stop")
        self.assertEqual(self.run_rows(self.rows[:6])["decision"], "stop_and_report")
        with self.assertRaisesRegex(ValueError, "six-pass"):
            self.run_rows(self.rows)
        self.rows[2]["campaign"]["discriminator"] = "route0"
        with self.assertRaisesRegex(ValueError, "renamed"):
            self.run_rows(self.rows[:3])

    def test_thirty_equivalences(self):
        rows = [sample(self.root, i, 1 + (i - 1) // 15) for i in range(1, 31)]
        for r in rows:
            r["campaign"].update(
                relation="equivalent",
                maturity="proof",
                old_implies_new="forward",
                new_implies_old="inverse",
            )
        report = self.run_rows(rows)
        self.assertEqual((report["stagnant"], report["settled"]), (2, {}))

    def test_unproved_strengthening_and_scope(self):
        r = self.rows[0]
        r["campaign"].update(
            relation="strictly_simplified",
            maturity="proof",
            old_implies_new="A",
            new_implies_parent="B",
            strict_witness="C",
        )
        for k in ["law", "limit_order"]:
            r["test_scope"] = {**SCOPE, k: "proxy"}
            with self.assertRaisesRegex(ValueError, "bridge"):
                self.run_rows([r])
        r["test_scope"] = SCOPE
        r["campaign"].update(
            relation="regressed", extra_assumption="all regulator states"
        )
        self.assertEqual(self.run_rows([r])["stagnant"], 1)

    def test_repeated_controls_and_aliases(self):
        rows = [sample(self.root, i) for i in range(1, 16)]
        for r in rows:
            r["campaign"]["input"] = "same arithmetic"
        with self.assertRaisesRegex(ValueError, "duplicate research"):
            self.run_rows(rows)
        rows[1]["campaign"].update(claim="renamed", author="C")
        with self.assertRaisesRegex(ValueError, "consolidate"):
            replay(
                rows[:2],
                dict(policy(rows[:2]), aliases={"renamed": "decay"}),
                self.root,
            )
        rows[1]["campaign"]["evidence"] = rows[0]["campaign"]["evidence"]
        rows[1]["execution_receipt"] = rows[0]["execution_receipt"]
        with self.assertRaisesRegex(ValueError, "reused evidence"):
            self.run_rows(rows[:2])

    def test_history_and_review(self):
        rows = self.rows[:2]
        trust = policy(rows)
        with self.assertRaisesRegex(ValueError, "truncated"):
            replay(rows[:1], trust, self.root)
        trust["reviews"]["1"]["reviewer"] = "A"
        with self.assertRaisesRegex(ValueError, "independent"):
            replay(rows, trust, self.root)
        (self.root / "1").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "digest mismatch"):
            self.run_rows(rows)

    def test_conflict(self):
        a, b = self.root / "a", self.root / "b"
        r = self.rows[0]
        a.write_text(json.dumps(r))
        b.write_text(json.dumps(r))
        self.assertEqual(audit([a, b])["shared_rows"], 1)
        b.write_text(json.dumps(dict(r, leaf="other")))
        self.assertIsNone(audit([a, b])["declared"])

    def test_control_and_settlement(self):
        control, r = self.rows[:2]
        control["progress"].update(
            kind="control", counts=dict(research_completed=0, controls_completed=1)
        )
        control["campaign"].update(maturity="control")
        r["campaign"].update(
            relation="discharged",
            implication="full implication",
            verdict="formally proved",
            maturity="proof",
        )
        r["campaign"]["pass"] = 1
        r["progress"].pop("delta")
        r.update(
            close_leaf=True,
            evidence_type="proof",
            independent_verification="B",
            implication="full implication",
            evidence="argument",
        )
        report = self.run_rows([control, r])
        self.assertEqual(
            (report["research"], report["controls"], report["stagnant"]), (1, 1, 0)
        )
        self.assertEqual(report["settled"], {"spectral-gap": "formally proved"})
        r["test_scope"]["law"] = "wrong law"
        with self.assertRaisesRegex(ValueError, "bridge"):
            self.run_rows([control, r])

    def test_migration(self):
        rows = self.rows[:2]
        old = rows[0]
        old.pop("campaign")
        trust = dict(
            policy(rows),
            legacy_count=1,
            legacy_hash=digest(rows[:1]),
            migration_review="reviewed old scope",
            migration_reviewer="B",
        )
        rows[1]["campaign"]["pass"] = 1
        trust.update(head=digest(rows), reviews=policy(rows)["reviews"])
        self.assertEqual(replay(rows, trust, self.root)["historical_uncredited"], 1)
        old["leaf"] = "rewrite"
        trust["head"] = digest(rows)
        with self.assertRaisesRegex(ValueError, "prefix"):
            replay(rows, trust, self.root)

    def test_no_automatic_reset_at_migration(self):
        rows = self.rows[:1]
        t = policy(rows)
        rows[0].pop("campaign")
        t.update(
            head=digest(rows),
            legacy_count=1,
            legacy_hash=digest(rows),
            graph_author="A",
            migration_review="prior history",
            migration_reviewer="B",
        )
        with self.assertRaisesRegex(ValueError, "opening"):
            replay(rows, t, self.root)
        t["opening_review"] = dict(
            head=t["head"],
            target=t["target"],
            reviewer="B",
            accepted=True,
            prior_stalls="two",
            budget_ruling="new distinct task authorized",
            new_discriminator="fresh observation",
        )
        self.assertEqual(replay(rows, t, self.root)["research"], 0)
        t["opening_review"]["reviewer"] = "A"
        with self.assertRaisesRegex(ValueError, "opening"):
            replay(rows, t, self.root)
