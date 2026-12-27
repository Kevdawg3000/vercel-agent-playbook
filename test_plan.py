import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent
SCRIPT = ROOT / "plan.py"
SPEC = importlib.util.spec_from_file_location("plan", SCRIPT)
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)
BASE = {"target_verified":True,"deployment":"ready","response":"ok","cost_focus":"none","evidence":[]}


class PlannerTests(unittest.TestCase):
    def test_lanes_and_priority(self):
        for change, expected in [
            ({"target_verified":False,"response":"server_error"},"target"),
            ({"deployment":"unknown"},"deployment"),
            ({"deployment":"build_failed"},"conflict"),
            ({"deployment":"building","response":"not_checked"},"wait"),
            ({"deployment":"build_failed","response":"not_checked"},"build"),
            ({"response":"blocked","cost_focus":"inference"},"access"),
            ({"response":"not_found"},"routing"),
            ({"response":"server_error"},"runtime"),
            ({"response":"stale"},"cache"),
            ({"response":"not_checked"},"verify"),
            ({"cost_focus":"agent"},"cost"),
            ({},"done"),
        ]:
            with self.subTest(change=change):
                result = MOD.plan(BASE | change)
                self.assertEqual(result["lane"], expected)
                self.assertIs(result["redeploy_recommended"], False)
                self.assertIs(result["writes_performed"], False)

    def test_existing_trace_changes_next_step(self):
        p = BASE | {"response":"server_error"}
        self.assertIn("Find one", MOD.plan(p)["next_step"])
        self.assertIn("Isolate", MOD.plan(p | {"evidence":["request_log"]})["next_step"])

    def test_build_evidence_avoids_rereading_logs(self):
        p = BASE | {"deployment":"build_failed","response":"not_checked"}
        self.assertIn("Read", MOD.plan(p)["next_step"])
        self.assertIn("Reproduce", MOD.plan(p | {"evidence":["build_error"]})["next_step"])

    def test_inference_budget_needs_baseline(self):
        p = BASE | {"cost_focus":"inference"}
        self.assertIn("baseline", MOD.plan(p)["next_step"])
        self.assertIn("experiment", MOD.plan(p | {"evidence":["cost_baseline"]})["next_step"])

    def test_rejects_raw_data_and_ambiguous_values(self):
        for change in [{"target_verified":1}, {"cost_focus":[]}, {"evidence":["request_log", "request_log"]},
                       {"evidence":[{}]}, {"raw_logs":"SECRET"}, {"response":"mixed"}]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                MOD.plan(BASE | change)

    def test_example_cli_read_only(self):
        for name, lane in [("build-failed","build"),("runtime-with-trace","runtime"),("unknown-team","target")]:
            with self.subTest(name=name):
                fixture = ROOT / (name + ".json")
                before = fixture.read_bytes()
                run = subprocess.run([sys.executable, str(SCRIPT), str(fixture)], capture_output=True, check=True)
                self.assertEqual(json.loads(run.stdout)["lane"], lane)
                self.assertEqual(fixture.read_bytes(), before)

    def test_cli_does_not_echo_bad_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            fixture = Path(tmp) / "invalid.json"
            for data in ('{"x":"SECRET","x":2}', 'X' * 16385, '{"evidence":["SECRET"]}'):
                fixture.write_text(data)
                run = subprocess.run([sys.executable, str(SCRIPT), str(fixture)], capture_output=True)
                self.assertEqual(run.returncode, 2)
                self.assertNotIn(b"SECRET", run.stderr + run.stdout)
