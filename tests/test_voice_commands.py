"""Unit tests for the allow-listed Windows application launcher."""
import unittest
from unittest.mock import patch

import voice_commands


class AppLaunchTests(unittest.TestCase):
    @patch.object(voice_commands.os, "name", "nt")
    @patch.object(voice_commands.os, "startfile", create=True)
    def test_calculator_uses_windows_uri_activation(self, startfile):
        voice_commands.VoiceCommandExecutor._launch_app(
            "hesap makinesi", ["calc.exe"]
        )
        startfile.assert_called_once_with("calculator:")

    @patch.object(voice_commands.os, "name", "nt")
    @patch.object(voice_commands.subprocess, "Popen")
    def test_notepad_starts_without_shell(self, popen):
        voice_commands.VoiceCommandExecutor._launch_app(
            "not defteri", ["notepad.exe"]
        )
        popen.assert_called_once_with(
            ["notepad.exe"], shell=False, close_fds=True
        )

    @patch.object(voice_commands.os, "name", "posix")
    def test_windows_apps_are_rejected_off_windows(self):
        with self.assertRaises(OSError):
            voice_commands.VoiceCommandExecutor._launch_app(
                "hesap makinesi", ["calc.exe"]
            )


if __name__ == "__main__":
    unittest.main()
