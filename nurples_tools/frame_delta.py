"""Build and score the fixture-only changed-frame comparison."""
from pathlib import Path
from struct import iter_unpack

from nurples_tools.earth_deadlines import summarize_deadlines
from nurples_tools.loading_music import edit


ARMS = ("u1024", "u256", "u512", "a512", "a256", "sync", "async")


def configure(src: Path):
    """Called only after the staged arm assembles to the measured control hash."""
    pose = "earth_pose.inc"
    code = (src / pose).read_text()
    start, end = code.index("pose_publish:\n"), code.index("pose_submit:\n")
    edit(src, pose, code[start:end], '    include "earth_pose_delta.inc"\npose_publish: equ df_publish\n\n')
    name = "vdu_sprites.inc"
    edit(src, name, "@end:\n\n; VDU 23, 27, 5:", "@end:\ndf_selected: equ $-1\n\n; VDU 23, 27, 5:")
    edit(src, name, "vdu_sprite_select_frame:\n", "vdu_sprite_select_frame:\n"
         "    call df_remember_selected\ndf_send_absolute:\n")
    for target in ("clear_frames", "next_frame", "prev_frame", "reset", "bmp_reset"):
        old = f"vdu_sprite_{target}:\n"
        action = "df_forget_all" if "reset" in target else "df_forget_selected"
        edit(src, name, old, old + f"    push af\n    call {action}\n    pop af\n")
    # Frame before show is always sent, including hidden reentry and equal-frame slot reuse.
    old = "    ld a,(iy+sprite_frame)\n    call vdu_sprite_select_frame\n"
    prefix = "@direct_pose:\n    ld a,(iy+sprite_id) ; get spriteId\n    call vdu_sprite_select ; select sprite \n"
    edit(src, "sprites.inc", prefix + old, prefix + "    call df_publish_ordinary\n")
    anchor = "@found:\n; return sprite id\n    ld a,(ix+sprite_id)\n"
    edit(src, "sprites.inc", anchor, anchor + "    push hl\n    push bc\n    call df_forget_id\n"
         "    pop bc\n    pop hl\n")
    name = "earth_frame_trace.inc"
    edit(src, name, "    ld (pose_frame_n),a", "    ld (df_omitted),a\n    ld (pose_frame_n),a")
    edit(src, name, "    ld a,(dl_flags)\n    ld (hl),a", "    ld a,(df_omitted)\n    add a,a\n    add a,a\n"
         "    ld b,a\n    ld a,(dl_flags)\n    or b\n    ld (hl),a")


def score_delta(data, arm, baseline=None):
    """EDL1 row size stays compatible with the stock runner. Bits 2..7 count omitted eligible selects."""
    if arm not in ARMS or len(data) != 33 + 4544 * 10 or data[:4] != b"EDL1":
        raise ValueError("invalid changed-frame arm or report")
    kw = dict(sd256=arm in ("u256", "a256"), sd512=arm in ("u512", "a512", "sync", "async"),
              aligned=arm in ("a512", "a256", "sync", "async"), sync=arm in ("sync", "async"))
    # Feed original scoring the original EDL1 fields after checking actual send counts.
    plain = bytearray(data)
    poses = omitted = sends = 0
    dense_selects = []
    for i in range(33, len(plain), 10):
        n, s = data[i+4:i+6]
        k = data[i+9] >> 2
        if k > n or (not kw["sync"] and s != 3*n-k):
            raise ValueError("impossible changed-frame/send counts")
        plain[i+9] &= 3
        if not kw["sync"]:
            plain[i+5] = 3*n
        poses += n
        sends += s
        omitted += k
        if n >= 8:
            dense_selects.append(n-k)
    result = summarize_deadlines(plain, **kw)
    result.update(eligible_pose_sends=sends, frame_selects_sent=poses-omitted,
                  frame_selects_omitted=omitted, eligible_pose_wire_bytes=15*poses-4*omitted,
                  dense_frame_selects=dict(total=sum(dense_selects), peak_per_update=max(dense_selects),
                                           updates_without_select=dense_selects.count(0)))
    if baseline is not None:
        original = summarize_deadlines(baseline, **kw)
        def workload(raw):
            return [(r[2] & 1, r[3], r[4] if kw["sync"] else None)
                    for r in iter_unpack("<H8B", raw[33:])]
        if workload(baseline) != workload(data):
            raise ValueError("per-update refill, pose or batch workload differs")
        result["control_dense"] = original["dense"]
    return result


if __name__ == "__main__":
    import argparse
    import json

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arm", choices=ARMS)
    parser.add_argument("report", type=Path)
    parser.add_argument("--baseline", type=Path, help="same arm's original EDL1 control")
    args = parser.parse_args()
    print(json.dumps(score_delta(args.report.read_bytes(), args.arm,
                                args.baseline.read_bytes() if args.baseline else None), indent=2))
