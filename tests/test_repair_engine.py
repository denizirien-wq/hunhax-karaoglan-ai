import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import repair_engine


class RepairEngineTests(unittest.TestCase):
    @patch("repair_engine.platform.system", return_value="Windows")
    def test_requires_admin(self, _system):
        with self.assertRaises(PermissionError):
            repair_engine.run_automatic_repairs(admin_check=lambda: False)

    @patch("repair_engine.platform.system", return_value="Linux")
    def test_rejects_non_windows(self, _system):
        with self.assertRaises(RuntimeError):
            repair_engine.run_automatic_repairs(admin_check=lambda: True)

    @patch("repair_engine.platform.system", return_value="Windows")
    def test_runs_only_fixed_safe_commands(self, _system):
        calls = []

        def fake_runner(args, **kwargs):
            calls.append((args, kwargs))
            return subprocess.CompletedProcess(args, 0, "OK", "")

        report = repair_engine.run_automatic_repairs(
            runner=fake_runner, admin_check=lambda: True
        )
        self.assertTrue(report["success"])
        self.assertEqual(len(calls), 3)
        self.assertEqual(calls[0][0], [
            "DISM.exe", "/Online", "/Cleanup-Image", "/RestoreHealth"
        ])
        self.assertEqual(calls[1][0], ["sfc.exe", "/scannow"])
        self.assertEqual(calls[2][0], ["chkdsk.exe", "C:", "/scan"])
        for _, kwargs in calls:
            self.assertFalse(kwargs["shell"])

    @patch("repair_engine.platform.system", return_value="Windows")
    def test_stops_if_dism_fails(self, _system):
        calls = []

        def fake_runner(args, **kwargs):
            calls.append(args)
            return subprocess.CompletedProcess(args, 1, "", "failure")

        report = repair_engine.run_automatic_repairs(
            runner=fake_runner, admin_check=lambda: True
        )
        self.assertFalse(report["success"])
        self.assertEqual(len(calls), 1)
        self.assertIn("stopped_after_failure", report)

    def test_saves_json_report(self):
        with tempfile.TemporaryDirectory() as folder:
            path = repair_engine.save_repair_report(
                {"success": True, "steps": []}, folder
            )
            self.assertTrue(Path(path).exists())
            self.assertIn('"success": true', Path(path).read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
