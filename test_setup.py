"""Smoke tests. Never use real chats, accounts or the user's vault."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from tools import t3_context as ctx

ROOT = Path(__file__).resolve().parent


class Smoke(unittest.TestCase):
    def test_flow(self):
        with tempfile.TemporaryDirectory() as d:
            home = Path(d).resolve()
            def run(*args, data="", fail=False, script="gm.py"):
                proc = subprocess.run([sys.executable, "-I", str(ROOT / script), *args],
                    env=dict(os.environ, HOME=str(home), USERPROFILE=str(home)),
                    cwd=home, text=True, capture_output=True, input=data)
                self.assertEqual(proc.returncode != 0, fail, proc.stderr)
                return proc.stdout

            run("setup")
            rules = home / "GodMode-Brain/brain/RULES.md"
            rules.write_text("customized")
            run("setup")
            self.assertEqual(rules.read_text(), "customized")
            run("doctor")
            run("hooks")
            app = home / "my app"
            app.mkdir()
            run("project", "demo", str(app))
            run("project", "demo", str(app), fail=True)
            self.assertFalse(list(app.iterdir()))
            self.assertIn("ONBOARDING", run("search", "my app"))
            run("chat", "link", str(app), "11111111-2222-4333-8444-555555555555")
            routes = json.loads((home / ".godmode-kit/routes.json").read_text())
            self.assertIsNone(ctx.resolve(routes, str(home)))
            self.assertEqual(ctx.resolve(routes, str(app)), routes[0])
            self.assertIn("paused", run("chat", "pause"))
            run("chat", "resume")

            def work(*args, **kwargs):
                return run(*args, script="tools/gm_work.py", **kwargs)
            task = json.loads(work("begin", "codex", str(app)))["task"]
            work("begin", "claude", str(app / "file"), fail=True)
            note = dict(objective="demo", progress="built", evidence="tested", blocker="none", next="review")
            work("save", task, data=json.dumps(note))
            work("precompact", "codex", data=json.dumps(dict(hook_event_name="PreCompact",
                 trigger="manual", cwd=str(home))))
            self.assertEqual(json.loads(work("resume", task, "--frozen"))["reference_only"], note)
            work("finish", task)

    def test_excerpt(self):
        data = ctx.excerpt([("assistant", "hello" * 500)] * 12 + [("user", "password: fake-value")])
        self.assertNotIn("fake-value", data)
        self.assertLessEqual(len(data.encode()), 4000)
        self.assertLessEqual(len(data.splitlines()), 6)


if __name__ == "__main__":
    unittest.main()
