"""Build and validate the private stock-VDP run without streamed Earth artwork."""
from struct import iter_unpack

from nurples_tools.earth_deadlines import cohort
from nurples_tools.earth_frame_trace import summarize
from nurples_tools.loading_music import edit

CHANGED_HASH = "5732bc76f0f15be7c56b9228382acb580222886af1651801e094bf04f615d76d"


def configure_no_jit(src):
    """Change only the Earth streamer entries after checking the exact U256 executable."""
    jit = (src / "earth_jit.inc").read_text()
    open_begin = jit.index("jit_open:\n")
    open_end = jit.index("jit_close:\n", open_begin)
    edit(src, "earth_jit.inc", jit[open_begin:open_end], """jit_open:
    ld hl,14*256
    ld (jit_rows_left),hl
    xor a ; do not open or prefetch Earth artwork
    ret

""")
    batch = (src / "earth_batch.inc").read_text()
    edit(src, "earth_batch.inc", batch[batch.index("jit_plot:\n"):], """jit_plot:
    ; U256 polled once before and once after servicing every streamed row.
    ; Keep both service opportunities and the unchanged music timer/commands.
    call lp_poll
    call lp_poll
    ld hl,(jit_rows_left)
    dec hl
    ld (jit_rows_left),hl
    ld a,h
    or l
    ret nz
    ; Same seam, resident closing strips and starfield as the streamed run.
    ld hl,earth_first_terrain_line
    ld (terrain_bg_call_operand),hl
    ret
""")


def score_no_jit(data, control):
    """Validate the no-read shape and exact replay against the textured U256 delta."""
    if any(len(raw) != 33 + 4544*10 or raw[:4] != b"EDL1" for raw in (data, control)):
        raise ValueError("not a full U256 EDL1 report")
    flight = b"EFT1" + data[4:33] + b"".join(
        data[i:i+4] for i in range(33, len(data), 10))
    timing = summarize(flight, offset=0)
    untouched = list(iter_unpack("<H8B", control[33:]))
    rows = []
    selects = omitted = sends = 0
    for row, reference in zip(iter_unpack("<H8B", data[33:]), untouched, strict=True):
        sd, ticks, flags, n, s, a, b, c, tagged = row
        k = tagged >> 2
        if sd or flags & 3 or 5 in (a, b, c) or 6 in (a, b, c):
            raise ValueError("unexpected streamed SD or upload activity")
        if n > 32 or k > n or s != 3*n-k or (n, s, k) != (reference[3], reference[4], reference[8] >> 2):
            raise ValueError("changed formation pose/send workload")
        rows.append((sd, ticks, flags, n, s, a, b, c, tagged & 3))
        selects += n-k
        omitted += k
        sends += s
    full = cohort(rows)
    if full["skipped"] != timing["skipped"] or full["vblanks"] != timing["vblanks"]:
        raise ValueError("deadline and pace totals differ")
    dense = cohort([r for r in rows if r[3] >= 8])
    if dense["updates"] != 636:
        raise ValueError("dense replay did not match")
    return dict(all=full, dense=dense, missed=full["frames_with_skips"], streamed_reads=0,
                frame_selects_sent=selects, frame_selects_omitted=omitted, eligible_pose_sends=sends)
