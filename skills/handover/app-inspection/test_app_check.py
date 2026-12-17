import functools
import http.server
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest

HERE = Path(__file__).resolve().parent


class Inspection(unittest.TestCase):
    def test_menu(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            site = root / "public"
            shutil.copytree(HERE.parents[2] / "website/public", site)
            handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(site))
            with http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
                threading.Thread(target=server.serve_forever, daemon=True).start()
                self.addCleanup(server.shutdown)
                scenario = root / "menu.json"
                scenario.write_text((HERE / "menu.json").read_text().replace(":8765", f":{server.server_port}"))
                cli = [sys.executable, str(HERE / "app_check.py")]
                script = site / "script.js"
                good = script.read_text()
                script.write_text(good.replace('e.key === "Escape"', 'false'))
                bad = root / "bad"
                run = subprocess.run(cli + ["inspect", scenario, "--out", bad])
                self.assertEqual(run.returncode, 1)
                report = json.loads((bad / "report.json").read_text())
                self.assertTrue(report["observations"][4]["actual"])
                self.assertTrue((bad / "05.png").is_file())
                script.write_text(good)
                fixed = root / "fixed"
                subprocess.run(cli + ["replay", bad, "--out", fixed, "--video"], check=True)
                self.assertTrue(any(p.stat().st_size for p in fixed.glob("*.webm")))
                self.assertEqual((bad / "scenario.json").read_bytes(), (fixed / "scenario.json").read_bytes())
                self.assertTrue(json.loads(subprocess.check_output(cli + ["evidence", fixed]))["passed"])
                (bad / "scenario.json").write_text("{}")
                self.assertNotEqual(subprocess.run(cli + ["replay", bad, "--out", root / "changed"]).returncode, 0)
                server.shutdown()


if __name__ == "__main__":
    unittest.main()
