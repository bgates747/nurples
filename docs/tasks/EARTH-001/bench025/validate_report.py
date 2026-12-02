"""Standalone Nurples BENCH-025 validator (runner invokes with Python)."""

import json
from pathlib import Path
import re
import struct
import sys

REMOTE = "/test/nurples/bench025/direct/TILERPT.BIN"
ROWS = (
    (6, 410, 3775), (12, 638, 5394), (12, 693, 5722), (12, 742, 7253),
    (11, 667, 5956), (9, 490, 3582), (8, 773, 5115), (9, 825, 6436),
)
TOTALS = "NURPLES TILE ROWS 8 CELLS 128 OCCUPIED 79 GID-SUM 5238"


def check(archive, witness, remote, token):
    if remote != REMOTE or not re.fullmatch("[0-9a-f]{16}", token):
        return "wrong report path or attempt-token syntax"
    if len(archive) != 73 or archive[:23] != f"OLXR1 {token}\n".encode("ascii"):
        return "wrong report length or envelope"
    if archive[23:30] != b"NTL1\xcf\x08\x10":
        return "wrong payload version or Earth tile window"
    for y, (actual, expected) in enumerate(
        zip(struct.iter_unpack("<BHH", archive[30:70]), ROWS, strict=True)
    ):
        if actual != expected:
            return f"Earth map row {207 - y}: got {actual}, expected {expected}"
    if struct.unpack("<BH", archive[70:]) != (79, 5238):
        return "wrong report aggregate"
    if witness.get("token") != token or witness.get("command") != f"RUN &040000 {token}":
        return "wrong command witness"
    if witness.get("outcome") != "passed" or witness.get("output") != [
        TOTALS, f"OLXR1 {token} TILERPT.BIN 73 73 saved 0 0", "NURPLES TILE PASS",
    ]:
        return "serial totals, save/close status, or success marker differ"
    return None


if __name__ == "__main__":
    archive, witness, remote, token = sys.argv[1:]
    reason = check(Path(archive).read_bytes(), json.loads(Path(witness).read_text()), remote, token)
    print(json.dumps({"accepted": reason is None, "reason": reason or "matched Earth rows and serial totals"}))
