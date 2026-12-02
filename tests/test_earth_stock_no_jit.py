from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from nurples_tools.earth_stock_no_jit import configure_no_jit, score_no_jit
from tests.test_earth_deadlines import report


class NoJITScoreTest(unittest.TestCase):
    def samples(self):
        raw, _ = report()
        base, off = bytearray(raw), bytearray(raw)
        off[4:7] = bytes(3)
        for n, i in enumerate(range(33, len(raw), 10)):
            # Fixed replay, including the frame delta omission on every row.
            poses = 8 if n < 636 else 7
            for arm in (base, off):
                arm[i+4:i+6] = bytes((poses, poses*3-1))
                arm[i+9] |= 1 << 2
            off[i:i+2] = bytes(2)
            off[i+3] = 0
        off[33+6] = 4
        return off, base

    def test_same_workload_and_no_reads(self):
        off, base = self.samples()
        score = score_no_jit(off, base)
        self.assertEqual(score["dense"]["updates"], 636)
        self.assertEqual(score["dense"]["skipped"], 4)
        self.assertEqual(score["frame_selects_omitted"], 4544)
        self.assertEqual(score["streamed_reads"], 0)

    def test_unexpected_activity_and_workload(self):
        for index, value in ((33, 1), (33+3, 1), (33+6, 6), (33+5, 24)):
            with self.subTest(index=index):
                off, base = self.samples()
                off[index] = value
                with self.assertRaises(ValueError):
                    score_no_jit(off, base)

    def test_staggered_report_allows_different_workload(self):
        off, base = self.samples()
        off[33+4:33+6] = bytes((7, 20))
        score = score_no_jit(off)
        self.assertEqual(score["dense"]["updates"], 635)
        self.assertEqual(score["dense"]["skipped"], 0)
        self.assertEqual(score["all"]["skipped"], 4)
        with self.assertRaisesRegex(ValueError, "changed formation"):
            score_no_jit(off, base)

    def test_stars_replace_stream_and_closing_strips(self):
        with TemporaryDirectory() as name:
            src = Path(name)
            jit = src / "earth_jit.inc"
            batch = src / "earth_batch.inc"
            jit.write_text("jit_open:\n    call agnb_open\njit_close:\n")
            batch.write_text("jit_plot:\n    call jit_upload\n")
            configure_no_jit(src, starfield=True)
            plot = batch.read_text()
            self.assertNotIn("agnb_open", jit.read_text())
            self.assertNotIn("jit_upload", plot)
            self.assertNotIn("earth_first_terrain_line", plot)
            self.assertIn("    call bg_plot\n", plot)
            self.assertIn("    ld hl,bg_plot\n    ld (terrain_bg_call_operand),hl\n", plot)
