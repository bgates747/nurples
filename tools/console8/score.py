"""Score collected Console8 files on the host, never edit the input."""
import argparse
import json
from pathlib import Path

from nurples_tools.earth_deadlines import summarize_deadlines
from nurples_tools.frame_delta import score_delta


def score(folder, *, frame_delta=False):
    result = {}
    for name in ("U1024", "U256", "U512", "A512", "A256", "SYNC"):
        arm = folder / name
        tag = arm / "ATTEMPT.TAG"
        report = arm / "DEADLINE.BIN"
        if not tag.exists() and not report.exists():
            result[name] = {"status": "not attempted"}
            continue
        if not tag.is_file() or tag.stat().st_size:
            result[name] = {"status": "unattributed report or invalid attempt marker"}
            continue
        try:
            stats = score_delta(report.read_bytes(), name.lower()) if frame_delta else summarize_deadlines(
                                        report.read_bytes(), sd256=name in ("U256", "A256"),
                                        sd512=name in ("U512", "A512", "SYNC"),
                                        aligned=name in ("A256", "A512", "SYNC"), sync=name == "SYNC")
        except (OSError, ValueError) as exc:
            result[name] = {"status": "incomplete", "reason": str(exc)}
            continue
        result[name] = {"status": "valid", **stats}
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="archived NURPTEST directory")
    parser.add_argument("--frame-delta", action="store_true", help="changed-frame candidates, not archived controls")
    args = parser.parse_args()
    rows = score(args.folder, frame_delta=args.frame_delta)
    print(json.dumps(rows, indent=2))
    raise SystemExit(0 if all(row["status"] == "valid" for row in rows.values()) else 1)
