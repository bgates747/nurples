import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from tools.console8.package import ARMS, CALLER, ROOT, install_line, remove_line
from tools.console8.score import score


class BootHookTest(unittest.TestCase):
    def test_round_trip(self):
        for original in (b"", b"CD /", b"CD /\n", b"CD /\r\n", b"CD /\nECHO test"):
            with self.subTest(original=original):
                boot, receipt = install_line(original)
                self.assertTrue(boot.startswith(original))
                self.assertEqual(boot.splitlines()[-1], CALLER)
                self.assertEqual(remove_line(boot, receipt), original)
                with self.assertRaises(ValueError):
                    install_line(boot)
                with self.assertRaises(ValueError):
                    remove_line(boot + b"ECHO edited\n", receipt)

    def test_refuse_wrong_input(self):
        for old in (b"REM: nurptest", b"CD /\0"):
            with self.assertRaises(ValueError):
                install_line(old)

    def test_collection_status(self):
        with TemporaryDirectory() as tmp:
            top = Path(tmp)
            (top / "U256").mkdir()
            (top / "U256/ATTEMPT.TAG").touch()
            (top / "U512").mkdir()
            (top / "U512/DEADLINE.BIN").write_bytes(b"partial")
            rows = score(top)
            self.assertEqual(rows["U1024"]["status"], "not attempted")
            self.assertEqual(rows["U256"]["status"], "incomplete")
            self.assertIn("unattributed", rows["U512"]["status"])

    def test_archived_reports_when_available(self):
        archive = ROOT / ".build/earth-deadlines-r32-r01/collected/earth-edl-r32-r01"
        if not archive.is_dir():
            self.skipTest("private Olimex comparison data unavailable")
        with TemporaryDirectory() as tmp:
            top = Path(tmp)
            for arm in ARMS:
                folder = top / arm.upper()
                folder.mkdir()
                (folder / "ATTEMPT.TAG").touch()
                (folder / "DEADLINE.BIN").write_bytes((archive / arm / "DEADLINE.BIN").read_bytes())
            rows = score(top)
            for arm in rows.values():
                self.assertEqual(arm["status"], "valid")
                self.assertEqual(arm["all"]["updates"], 4544)
