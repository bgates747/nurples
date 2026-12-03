# EARTH-001 — Stock VDP without streamed Earth artwork

Disabling streamed Earth artwork eliminated missed VBlanks in this stock-VDP
run, but the usual top-of-screen scanline errors persisted during dense enemy
formations. A staggered layout will test whether reducing vertical sprite
overlap helps without changing the enemies' movement.

Smith directed this follow-up after accepting changed-frame sends. Run the
existing unattended U256 direct changed-frame workload on upstream stock
Bistromathics. Leave the commissioned EMOS, P4 and startup files unchanged.

- [x] Reproduce the accepted changed-frame guest before applying the fixture-only
  change. Skip opening/prefetching the Earth texture, its per-row reads, uploads
  and plots. Keep the streamed section's logical row count and handoff to the
  resident closing strips. Keep viewport scrolling, tiles, actor updates and
  spawns, changed-frame pose sends, music polling and VBlank instrumentation.
- [x] Pin the guest, stock VDP and production return image with the current
  commissioned runner. Use a fresh report destination, reset the mainboard
  before the timed run, collect and validate EDL1, then restore and check in.
- [x] Report all and dense (eight or more eligible poses) missed VBlanks and
  their denominators from EDL1. Require zero streamed read/upload events and
  compare the per-update pose workload to the accepted changed-frame replay.
- [x] Record visible sprite/top-line/incoming-row scanout defects on the
  physical display separately. No inference from frame skips.

This is a private measurement fixture, not a change to the shipping game.
The existing textured replay used different VDP firmware; its measured results
are context, not a stock-VDP A/B control.

## Olimex R01 — 2026-12-02

Stock Bistromathics app1 (`02c59b882d5d4289dd373e85020e6554dbe7193a222e60861338d8064a36910f`),
with production EMOS and P4 unchanged. The runner rebooted the mainboard
before the fixture and confirmed the same boot afterward.

- **Frame skips:** 0 / 4,544 VBlanks overall; 0 / 636 in dense updates
  (at least eight eligible poses). Every update reached its wait before its
  VBlank. Serial pace totals and the independent trace agreed.
- **Workload:** zero traced artwork reads and zero SD or upload deadline
  edges. Exact per-update formation pose/send counts matched the textured
  changed-frame replay: 22,754 eligible poses; 2,827 frame selects sent,
  19,927 omitted, and 48,335 total eligible pose sends. No gameplay
  or sprite-density change was needed to achieve the timing result.
- **Scanout:** Smith saw the usual top-of-screen scanline errors during
  dense sprite formations despite the zero-skip timing result. This is a
  visual observation, not a count or a measured per-line sprite limit.

Frozen contract-1 job SHA-256 `5f789b5b4e299bd4ebed47cdb7001aec069a1beb9068d99e2e1291d6219eb7ad`.
Private evidence: `.build/olimex/deployments/earth-stock-no-jit-r01/evidence/`;
`run-no-jit/results/DEADLINE.BIN` SHA-256
`a9155c377abdb8ce75c52762646d568c273357ea03d304710426d632cf8d5892`.
Production VDPlet v0.1.4-alpha was restored and verified on app0. The
scheduler confirmed release after joined handback.

## Follow-up — staggered enemy formations

Smith asked to run the existing `level-design/levels/01/staggered.tmx`
with the regular resident starfield on stock Bistromathics. Use its existing
six-rank admission timing and march length, not a new movement program. The
staggered map has five waves of twelve ships instead of six; all 943 terrain
cells and later maps match the original. Keep the R01 changed-frame sends,
bombing, music and timing fences. Scroll in the normal resident stars from
the first play row onward, with no streamed Earth artwork or closing strips.
No second terrain layer for this run; Smith is considering it for later.

- EARTH-001-POSE-38 [x] Build the private staggered/starfield variant from the
  pinned R01 fixture and run it once on the same stock VDP, with a fresh
  mainboard reset, spoken cue and report collection. Smith superseded
  production handback for this attempt: keep the bench on stock afterward.

- EARTH-001-POSE-39 [x] Record scroll shudder and top-line artifacts from the
  display separately from all/dense missed VBlanks. R01 is context, not a
  formation-only A/B: it had no incoming starfield rows, and wave counts
  differ. Validate the new report internally instead of requiring R01's
  per-update pose counts.

Staggered map SHA-256 `3c0a1bb154a4ad123d4914de8aa262a5518b3160447a500f08330f390d97ffa4`.
The build reproduced both U256 controls before applying the private
starfield and formation changes. Nine focused host tests passed.
Private guest SHA-256 `3a6a48619374b0bcab8d1e60ca76ad8769be2e7cbf97a0e01fa736d3763dd746`;
contract-1 job SHA-256 `7ed6fe2c9e064773f36829a8ab2ecf2c2c45e28d2454e9d694a29635a59f895e`.
Host preflight passed on runner `7ae804f4`. Evidence will be kept in
`.build/olimex/deployments/earth-stock-staggered-r01/`.

**First attempt, 2026-12-02:** Smith saw the display go black with a
non-flashing cursor as loading finished. Laser fire and enemy destruction
could still be heard. The passive serial capture shows stock Bistromathics
panicked and rebooted after image loading: Core 1 `LoadProhibited`, PC
`0x400831fb`, fault address `0x0000001c`; the backtrace was marked
corrupted. Capture: `evidence/run-no-jit/results/vdp-usb.bin` in the
staggered evidence directory. The fault cause is unproven. No valid
scanout or scroll-shudder observation was possible, and no accepted
timing report had been collected when the fault was confirmed. Retain
the reservation and first-attempt evidence; stop before reset or replay.

Smith reported that remote mainboard reset did not respond and that
resetting the P4 before trying the mainboard again did not recover it.
The runner later exited without a command-correlated completion marker;
its child joined and the capture is retained. No `DEADLINE.BIN` was
collected, and no restore or handback occurred. The same bench grant
remains active pending recovery.

Smith then authorized one USB reset. The commissioned mainboard USB RTS
pulse released cleanly. Input admission moved from boot `157192314`
(not ready) to `157192315` (ready). The command-correlated MOS prompt
witness passed and the transfer service was idle. Receipts are in
`usb-reset-r01/` beside the original evidence. No flash, replay, or
handback was performed.

Smith authorized one gameplay retry on the same staged guest and stock
image. The retry supervisor joined with exit 1 **before LOAD or RUN**.
Its exact-argv guard rejected the config spelling: the original used
`/home/smith/Agon/…/bench.local.json`, whereas the retry used
`/Agon/…/bench.local.json`. Both paths resolve to the same file and
the operation-binding digests match. This is a host admission failure,
not a reproduced VDP panic. Preserve `retry01.log` and
`evidence/attempt-run-no-jit-01/`; any authorized continuation must
use the original absolute config spelling and a fresh attempt suffix.

Smith directed another dispatch with the exact paths. Extender received the
path-alias error by direct chat (the mailbox helper still returned a JSON
parse error). The first pre-dispatch rejection was archived byte-for-byte in
`evidence/pre-dispatch-rejected-attempt-run-no-jit-01/` so it is not treated
as a physical invocation; `retry02-admission.json` records its original path
and every file digest. The original hardware crash receipts were untouched.

The exact-path `attempt-run-no-jit-02` passed the argv checks but found an
existing `/test/nurples/stock-staggered-r01/DEADLINE.BIN`. The runner stopped
before LOAD/RUN rather than overwrite output it could not attribute. The file
may be from the first run; its contents and completeness are unknown. The
second supervisor joined; no report bytes were retrieved, no game was
replayed, and no firmware or reservation changed. Preserve the file for
read-only collection and validation before any further gameplay attempt.

Smith directed that the runner honor explicit operator choices to overwrite
declared fixture outputs instead of requiring manual cleanup. Extender
received the second rejection and exact evidence paths in its chat
(`01a238f3-5585-7102-a446-3f47913e526a`); no on-card file was changed.

With the two fixes commissioned at `1bb46ec69cfcbd4123d946855c1d94b266c835d0`,
`attempt-run-no-jit-03 --overwrite-reports` passed the earlier argv gate
but stopped at the idle check, before reaching report replacement or
LOAD/RUN. Attempt 02 opened the report-path listener and has no EXIT
receipt; the runner deliberately leaves that listener up when the guarded
operation throws. This is consistent with the reported active listener or
transfer. The worker joined; no overwrite, game retry, restore, or
handback occurred. Keep the grant and both attempts. The next authorized
recovery would exit the retained listener and prove idle MOS before retry.

Smith authorized that recovery and one fixture retry with explicit overwrite,
an Oryx cue, and continued bench custody. The listener was online with no
pending transfer; one ordinary EXIT returned to idle MOS on boot
`157192315` with a command-correlated prompt and free serial handles
(`listener-exit-r01/ready.json`). The cue played before launching
`attempt-run-no-jit-04` on the same stock app and staged guest. Its overwrite
scope is the one declared `DEADLINE.BIN`; no reflash, restage, or handback.

**Successful staggered-starfield retry:** The updated runner confirmed
replacement of exactly one old report, completed the full 4,544-update
level, and collected and archived the new 45,473-byte report over UART.
SHA-256 `0c61fd44f7ed033bdb0761f3369f568c44af5e7494f90a653b9b0d618044c0dd`.
The loader and MOS returned normally; the captured serial stream has no
panic or reboot. The first attempt's VDP crash did not recur in this run.

- **Frame skips:** 0 / 4,544 VBlanks overall; 0 / 430 in dense updates.
  The trace reconciles with the serial totals. There were 37 updates with
  a VBlank already pending when claimed but no lost VBlanks. No JIT reads.
- **Workload:** 14,730 eligible poses, peak 10 in one update; 1,820 frame
  selects sent and 12,910 omitted. For context, the original formation
  without incoming stars also skipped zero VBlanks, with 636 dense updates.
  These runs do not isolate the effect of staggering from the other changes.
- **Visual result:** Smith reported the run was flawless, with no visible
  scroll shudder or top-of-screen scanline errors. This is independent of
  the zero-skip timing result.

**Level-design guidance:** Use the tested `staggered.tmx` formation as a
comfortable upper-end reference on stock VDP with the resident starfield:
12 ships per wave in six ranks of two, with a peak of 10 eligible formation
poses in an update. That peak is not a count of sprites on a scanline or a
hardware limit. Preserve vertical separation through the movement, not just
at spawn. Recheck on stock if larger sprites, tighter ranks or a second
terrain layer add load.

Evidence: `evidence/attempt-run-no-jit-04/`, including `replace-reports.json`,
`edl1-score.json`, `results/DEADLINE.BIN` and joined completion.
Smith kept stock Bistromathics installed and held the reservation after this run.

**Bench closeout, 2026-12-03:** After committing and pushing the test
results and level-design guidance (`162a211`), restored and verified
production VDPlet v0.1.4-alpha on app0. The joined handback confirmed
responsive MOS, idle transfers, listener offline, and free serial handles.
Receipts: `production-return-r01/return-production/` and
`checkin-delivery.json` in the same deployment directory. The scheduler
confirmed Nurples' reservation was released to Wolf3dOrig.
