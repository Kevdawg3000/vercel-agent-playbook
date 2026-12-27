import json
import subprocess
import sys
import unittest
from pathlib import Path
from evidence import LIMIT_BYTES, print_json, reduce_log, demo

HERE = Path(__file__).resolve().parent

class EvidenceTests(unittest.TestCase):
    def test_demo_triage_and_reduction(self):
        report = reduce_log(demo())
        self.assertEqual(report["input_lines"], 302)
        self.assertEqual(report["signals"][0]["id"], "lockfile-drift")
        self.assertEqual(report["signals"][0]["line"], 301)
        self.assertEqual(report["generic_exit_first_line"], 302)
        self.assertLess(len(print_json(report).encode()), len(demo()) / 10)

    def test_raw_material_never_echoed(self):
        log = b"CANARY_TOKEN=super-secret\nModule not found: Can't resolve /private/path\nhttps://example.invalid/private\n"
        rendered = print_json(reduce_log(log))
        for value in ("CANARY_TOKEN", "super-secret", "/private/path", "example.invalid"):
            self.assertNotIn(value, rendered)
        self.assertIn("module-not-found", rendered)

    def test_color_and_dedup(self):
        report = reduce_log(b"\x1b[31mFUNCTION_INVOCATION_TIMEOUT\x1b[0m\nFUNCTION_INVOCATION_TIMEOUT\n")
        self.assertEqual(len(report["signals"]), 1)
        self.assertEqual(report["signals"][0]["line"], 1)

    def test_wrapper_not_a_diagnosis(self):
        report = reduce_log(b"error: Command npm run build exited with 1\n")
        self.assertEqual(report["signals"], [])
        self.assertEqual(report["generic_exit_first_line"], 1)

    def test_chronological_and_bounded(self):
        log = b"FUNCTION_THROTTLED\nFUNCTION_INVOCATION_TIMEOUT\nType error: example\nEBADENGINE\nERR_PNPM_OUTDATED_LOCKFILE\n"
        report = reduce_log(log)
        self.assertEqual([x["line"] for x in report["signals"]], [1, 2, 3, 4])
        self.assertEqual(report["additional_signal_types_omitted"], 1)

    def test_no_hidden_tail_or_binary(self):
        for data in (b"x" * (LIMIT_BYTES + 1), b"\x00payload", b"\xff"):
            with self.assertRaises(ValueError):
                reduce_log(data)

    def test_cli_stdout_json_and_stderr_measurement(self):
        result = subprocess.run([sys.executable, str(HERE / "evidence.py"), "--demo", "--stats"],
                                check=True, capture_output=True, text=True)
        self.assertEqual(json.loads(result.stdout)["schema"], 1)
        self.assertIn("not a token count", result.stderr)

    def test_no_filename_on_error(self):
        result = subprocess.run([sys.executable, str(HERE / "evidence.py"), "DO_NOT_ECHO.example"],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertNotIn("DO_NOT_ECHO", result.stderr)
