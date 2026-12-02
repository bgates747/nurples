"""Build and validate the private stock-VDP run without streamed Earth artwork."""
from struct import iter_unpack

from nurples_tools.earth_deadlines import cohort
from nurples_tools.earth_frame_trace import summarize
from nurples_tools.loading_music import edit
from nurples_tools.maps import compile_map_manifest

CHANGED_HASH = "5732bc76f0f15be7c56b9228382acb580222886af1651801e094bf04f615d76d"


def configure_staggered_map(src, manifest, map_path):
    """Reuse the original staggered audition's map, admission timings and stride."""
    maps = compile_map_manifest(manifest, earth_source=map_path)
    base = compile_map_manifest(manifest)
    if maps.levels[0].runtime_rows != base.levels[0].runtime_rows or maps.levels[1:] != base.levels[1:]:
        raise ValueError("Staggered audition expects unchanged city art and subsequent levels")
    (src / maps.output_path.name).write_text(maps.text)
    edit(src, "earth_march.inc", "equ 5*16", "equ 6*16")
    source = (src / "enemy_side_air.inc").read_text()
    start = source.index("    ; Admission sees tiles_row")
    end = source.index("@wait:\n", start)
    edit(src, "enemy_side_air.inc", source[start:end], """    ld a,(tiles_row)
@wave_row:
    cp 48
    jr c,@rank
    sub 48
    jr @wave_row
@rank:
    sub 38 ; rear rank (Tiled Y+1 modulo 48)
    cp 6
    jr c,@valid
    xor a
@valid:
    or a
    jr z,@wait
    rlca
    rlca
    rlca
    rlca
    ld hl,256
""")


def configure_no_jit(src, *, starfield=False):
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
    plot = """jit_plot:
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
"""
    if starfield:
        plot = plot.replace("    ld hl,(jit_rows_left)", "    call bg_plot\n    ld hl,(jit_rows_left)")
        plot = plot.replace("    ; Same seam, resident closing strips and starfield as the streamed run.\n"
                            "    ld hl,earth_first_terrain_line",
                            "    ; End the extra polling at the usual seam; keep drawing stars.\n"
                            "    ld hl,bg_plot")
    edit(src, "earth_batch.inc", batch[batch.index("jit_plot:\n"):], plot)


def score_no_jit(data, control=None):
    """Validate EDL1 and, for the original formation only, the exact pose replay."""
    reports = (data,) if control is None else (data, control)
    if any(len(raw) != 33 + 4544*10 or raw[:4] != b"EDL1" for raw in reports):
        raise ValueError("not a full U256 EDL1 report")
    flight = b"EFT1" + data[4:33] + b"".join(
        data[i:i+4] for i in range(33, len(data), 10))
    timing = summarize(flight, offset=0)
    reference_rows = iter_unpack("<H8B", control[33:]) if control is not None else None
    rows = []
    selects = omitted = sends = 0
    for sd, ticks, flags, n, s, a, b, c, tagged in iter_unpack("<H8B", data[33:]):
        k = tagged >> 2
        if sd or flags & 3 or 5 in (a, b, c) or 6 in (a, b, c):
            raise ValueError("unexpected streamed SD or upload activity")
        if n > 32 or k > n or s != 3*n-k:
            raise ValueError("invalid formation pose/send workload")
        if reference_rows is not None:
            ref = next(reference_rows)
            if (n, s, k) != (ref[3], ref[4], ref[8] >> 2):
                raise ValueError("changed formation pose/send workload")
        rows.append((sd, ticks, flags, n, s, a, b, c, tagged & 3))
        selects += n-k
        omitted += k
        sends += s
    full = cohort(rows)
    if full["skipped"] != timing["skipped"] or full["vblanks"] != timing["vblanks"]:
        raise ValueError("deadline and pace totals differ")
    dense = cohort([r for r in rows if r[3] >= 8])
    if control is not None and dense["updates"] != 636:
        raise ValueError("dense replay did not match")
    if not selects or not omitted:
        raise ValueError("missing changed-frame formation activity")
    return dict(all=full, dense=dense, missed=full["frames_with_skips"], streamed_reads=0,
                eligible_poses=selects+omitted, peak_eligible_poses=max(r[3] for r in rows),
                frame_selects_sent=selects, frame_selects_omitted=omitted, eligible_pose_sends=sends)
