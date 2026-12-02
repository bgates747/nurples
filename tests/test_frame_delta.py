import unittest

from nurples_tools.frame_delta import score_delta
from tests.test_earth_deadlines import report


class FrameDeltaScoreTest(unittest.TestCase):
    def test_omissions_not_lost_updates(self):
        base, _ = report()
        candidate = bytearray(base)
        for i in range(33, len(base), 10):
            candidate[i+5] -= 2
            candidate[i+9] |= 2 << 2
        score = score_delta(candidate, "u1024", base)
        self.assertEqual(score["dense"], score["control_dense"])
        self.assertEqual(score["frame_selects_omitted"], 2*4544)
        self.assertEqual(score["eligible_pose_wire_bytes"],
                         score["eligible_poses"]*15 - 2*4544*4)
        candidate[33+5] -= 1
        with self.assertRaisesRegex(ValueError, "send counts"):
            score_delta(candidate, "u1024")

    def test_invalid_omission_count_and_changed_workload(self):
        base, _ = report()
        bad = bytearray(base)
        bad[33+9] |= 33 << 2
        with self.assertRaisesRegex(ValueError, "send counts"):
            score_delta(bad, "u1024")
        bad = bytearray(base)
        bad[33+4:33+6] = bytes([9, 27])
        with self.assertRaisesRegex(ValueError, "workload differs"):
            score_delta(bad, "u1024", base)
