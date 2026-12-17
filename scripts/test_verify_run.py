import json
import os
from pathlib import Path
import runpy
import secrets
import shutil
import subprocess
import sys
import tempfile
import unittest

import provenance_lib as pl

HERE = Path(__file__).resolve().parent
KIT = HERE.parent / "skills/handover/app-inspection"


class Workflow(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.state = self.root / "state"
        self.key = self.root / "key"
        self.key.write_text(secrets.token_hex(32))
        self.artifact = self.root / "site"
        self.artifact.mkdir()
        self.data = self.artifact / "ledger.json"
        self.data.write_text('{"charges":1}')
        self.record = self.root / "record.json"
        record = json.loads((HERE / "fixtures-finalize/goal_met.json").read_text())
        record["original_request"] = "Confirm one charge in the supplied ledger"
        self.record.write_text(json.dumps(record))
        self.plan = dict(author="build-session", artifact=str(self.artifact),
                         target_pin=record["target_pin"], original_request=record["original_request"],
                         timeout=30, repairs=0, challenge="Check a hidden duplicate charge",
                         checks=[dict(kind="json", file="ledger.json", fields=["charges"], expected=1)])
        self.role("verifier", "PASS")
        self.role("judge", "PASS")

    def role(self, name, verdict, extra=""):
        path = self.root / name
        path.write_text(f"""#!{sys.executable}
import json, sys
from pathlib import Path
data = json.load(sys.stdin)
assert data['role'] == '{name}'
{extra}
print(json.dumps(dict(verdict='{verdict}', reason='fixture {name}')))
""")
        path.chmod(0o700)
        self.plan[name] = dict(path=str(path), sha256=pl.file_hash(path))

    def invoke(self, cmd, code):
        p = subprocess.run([sys.executable, *cmd, "--state-dir", self.state,
                            "--key-file", self.key], text=True, capture_output=True)
        self.assertEqual(p.returncode, code, p.stderr + p.stdout)
        return json.loads(p.stdout)

    def verify(self, code=0):
        plan = self.root / "plan.json"
        plan.write_text(json.dumps(self.plan))
        return self.invoke([HERE / "verify_run.py", "--record", self.record, "--plan", plan,
                            "--plan-sha", pl.content_hash(self.plan)], code)

    def finish(self, code=2):
        result = self.invoke([HERE / "finalize_run.py", self.record], code)
        self.assertEqual(result["outcome"], "blocked" if code else "final")
        if code:
            self.assertFalse((self.state / "final-report.md").exists())

    def link(self, action, data, expected=0, **env):
        proc = subprocess.run([sys.executable, HERE / "link_start.py", action],
                              input=json.dumps(data), text=True, capture_output=True,
                              cwd=self.artifact, env=dict(os.environ, **env))
        self.assertEqual(proc.returncode, expected, proc.stderr + proc.stdout)
        return json.loads(proc.stdout.splitlines()[-1])

    def test_link_to_sealed_report(self):
        verifier = self.plan.pop("verifier")
        judge = self.plan.pop("judge")
        run = self.link("prepare", self.plan, HANDOVER_VERIFIER=verifier["path"],
                        HANDOVER_JUDGE=judge["path"], TMPDIR=str(self.root))
        directory = Path(run["directory"])
        self.assertEqual((directory / "key").stat().st_mode & 0o777, 0o600)
        args = dict(record=str(self.record), directory=str(directory), approved_digest="changed")
        self.link("finish", args, 2)
        args["approved_digest"] = run["digest"]
        self.assertEqual(self.link("finish", args)["outcome"], "final")
        self.assertTrue((directory / "state/verification.json").exists())

    def test_link_refuses_missing_verifier_or_escaped_input(self):
        data = dict(project=str(self.artifact), question="How many charges?",
                    answer="One", files=["ledger.json"])
        result = self.link("question", data, 2, HANDOVER_VERIFIER="", PATH="")
        self.assertEqual(result["verdict"], "INCONCLUSIVE")
        data["files"] = ["../key"]
        result = self.link("question", data, 2, HANDOVER_VERIFIER=self.plan["verifier"]["path"])
        self.assertIn("invalid evidence", result["reason"])

    def test_link_judge_needs_explicit_opt_out(self):
        self.link("prepare", self.plan, 2, HANDOVER_VERIFIER=self.plan["verifier"]["path"],
                  HANDOVER_JUDGE="")

    def test_no_receipt(self):
        self.finish()

    def test_duplicate_charge(self):
        self.data.write_text('{"charges":2}')
        self.assertEqual(self.verify(2)["action"], "stop")
        self.finish()

    def test_codex_protocol(self):
        path = self.root / "verifier"
        path.write_text(f"""#!{sys.executable}
import sys,json
from pathlib import Path
assert "--ephemeral" in sys.argv and "read-only" in sys.argv
assert "independent verifier" in sys.stdin.read()
Path("answer.json").write_text(json.dumps(dict(verdict="PASS", reason="test")))
""")
        self.plan["verifier"].update(mode="codex", sha256=pl.file_hash(path))
        self.verify()
        self.finish(0)

    def test_inconclusive(self):
        self.data.write_text('{}')
        self.assertEqual(self.verify(2)["action"], "replan")
        self.finish()

    def test_judge_rejects(self):
        self.role("judge", "FAIL")
        self.assertEqual(self.verify(2)["action"], "replan")
        self.finish()

    def test_stronger_check(self):
        self.plan["additional_checks"] = [dict(kind="file", file="ledger.json",
                                               expected=pl.file_hash(self.data))]
        self.role("judge", "PASS", """if len(data["checks"]) == 1:
    print(json.dumps(dict(verdict="INCONCLUSIVE", reason="check file too")))
    sys.exit(0)
assert len(data["checks"]) == 2""")
        self.verify()
        self.assertTrue((self.state / "verification/1/1/observation.json").exists())
        self.finish(0)

    def test_changed_build(self):
        self.verify()
        self.data.write_text("{}")
        self.finish()

    def test_changed_record(self):
        self.verify()
        r = json.loads(self.record.read_text())
        r["cost"] = 2
        self.record.write_text(json.dumps(r))
        self.finish()

    def test_edited_receipt(self):
        self.verify()
        path = self.state / "verification.json"
        receipt = json.loads(path.read_text())
        receipt["author"] = "different"
        path.write_text(json.dumps(receipt))
        self.finish()

    def test_same_session(self):
        self.verify()
        path = self.state / "verification.json"
        receipt = json.loads(path.read_text())
        receipt["author"] = receipt["reviews"][0]["session"]
        path.write_text(json.dumps(pl.seal_record(pl.load_key(self.key), receipt)))
        self.finish()

    def test_judge_off(self):
        self.plan["judge_off_approved"] = True
        del self.plan["judge"]
        self.verify()
        self.finish(0)

    def test_repair_limit(self):
        self.data.write_text('{"charges":2}')
        self.plan["repairs"] = 1
        self.role("repair", "PASS")
        self.verify(2)
        self.assertTrue((self.state / "verification/1/decision.json").exists())
        self.finish()

    def test_routine(self):
        gate = runpy.run_path(str(HERE / "check-acceptance-gate.py"))
        r = gate["selftest_fixtures"]()["routine_observed_postcondition"]
        self.assertEqual(gate["check_record"](r)["verdict"], "accept")
        for result in ("setting observed disabled", ""):
            r["evidence"][0]["result"] = result
            self.assertEqual(gate["check_record"](r)["verdict"], "reject")

    @unittest.skipUnless(os.getenv("HANDOVER_BROWSER_TEST"), "requires Chrome and Playwright")
    def test_real_menu(self):
        shutil.copytree(HERE.parent / "website/public", self.artifact, dirs_exist_ok=True)
        script = self.artifact / "script.js"
        script.write_text(script.read_text().replace('e.key === "Escape"', 'false'))
        record = json.loads(self.record.read_text())
        record["original_request"] = "Open the mobile menu and close it with Escape"
        record["obligations"][0]["claim"] = "Menu opens"
        record["obligations"][1]["claim"] = "Escape hides the open menu"
        self.record.write_text(json.dumps(record))
        self.plan.update(original_request=record["original_request"], repairs=1, video=True, challenge="Does Escape actually hide navigation?")
        self.plan["checks"] = [dict(kind="web", scenario=json.loads((KIT / "menu.json").read_text()))]
        self.role("repair", "PASS", """p = Path(data["artifact"]) / "script.js"
p.write_text(p.read_text().replace("if (false) setMenu", 'if (e.key === "Escape") setMenu'))""")
        self.role("verifier", "PASS", """r = json.loads((Path(data["evidence"]) / "0/capture/report.json").read_text())
assert [x["actual"] for x in r["observations"] if "actual" in x] == [False, True, False]""")
        self.role("judge", "PASS", """assert data["reviews"][0]["verdict"] == "PASS"
assert data["challenge"] == "Does Escape actually hide navigation?" """)
        self.verify()
        root = self.state / "verification"
        self.assertEqual(json.loads((root / "0/decision.json").read_text())["verdict"], "FAIL")
        image = root / "1/0/capture/05.png"
        original = image.read_bytes()
        image.write_bytes(b"edited")
        self.finish()
        image.write_bytes(original)
        self.finish(0)


if __name__ == "__main__":
    unittest.main()
