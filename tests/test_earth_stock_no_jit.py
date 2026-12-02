import unittest

from nurples_tools.earth_stock_no_jit import score_no_jit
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
