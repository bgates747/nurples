# Nurples frame timing and completion-fence inventory

Nurples can already measure how often the game updates and which foreground
operation crosses a MOS-observed VBlank. It cannot measure how many distinct
whole frames the display showed or how much time the renderer had to spare.
The stock game renders into one live surface; an update may be visible in
parts, rather than latch as a unit. Keep guest pacing, transport completion,
render completion and scanout as separate measurements.

Source and retained evidence only, for
[VDPL-026 FRAME-TIME-002](/Agon/mystuff/agon-vdplet/docs/tasks/VDPL-026/FRAME-TIMING-PROTOCOL.md).
Smith's directive: VDPlet chat `01a2249e-7897-73a1-846a-6aa8d5afaef4`,
turn `01a23e26-dd20-7130-9684-b3d067b423f5`, message
`01a23e26-dd59-7953-9e70-214bcca17bd0`. No new builds, runs or firmware changes.

## Pins and terms

- Nurples source paths below refer to dev `6336bdf0731e65b34813cb8c662dfe4840faa12a`.
  Benchmark code is often applied to a disposable assembly tree by the
  fixture builder. The linked binaries and firmware IDs in the result
  records, not current branch names, identify measured runs.
- MOS references: Arthur v3.0.2 `8336409351ee5314e02801a7b72a4f1bb5282519`,
  Eirene async RC3 `97311c437093e416342a6c836cf9914f2ced027d`, and Olimex
  Extender v0.4.0 EMOS `3ab6d7fb37bccbe4efe966b10312e7bc4b1ca08f`.
  The Olimex stock **VDP** test still used EMOS; the cold Console 8 stock
  comparison is a separate configuration.
- A **refresh** is a display period. A **delivered edge** is a MOS VBlank
  ISR event. An **update** is a foreground pass. None of those alone
  establishes a distinct displayed image. Evidence labels below are
  **physical** (real hardware), **host** (linked CPU or emulator), and
  **source** (no measurement claimed).

## eZ80, MOS and timer paths

| Method and source | Start → end; clock and mechanism | What it proves and what it misses |
| --- | --- | --- |
| MOS VBlank publication: Arthur and EMOS `src/interrupts.asm:_vblank_handler`, `src/init.asm`, `src/mos_api.inc:sysvar_time` at the above pins | VDP VBlank signal → eZ80 PB1 IRQ/vector 0x32 → acknowledge GPIO and add 2 to the 32-bit counter; EMOS also services input there. Foreground reads this through MOS sysvars. | One serviced edge per +2, **not** two clock samples. At nominal 60 Hz this is one ~16.67 ms step, or 120 counter units/s; the old “centiseconds” label is not a calibrated time base. Interrupt masking, an already-pending IRQ and delay/coalescing can separate MOS observations from physical edges. No frame or page identity. **Source; physical** guest counters in reports below. |
| Shipping foreground wait and game clock: [nurples.asm](../../../../src/asm/nurples.asm), [vdu.inc](../../../../src/asm/vdu.inc), [timer.inc](../../../../src/asm/timer.inc), [PNST](../../../runtime-telemetry.md) | Poll the low byte from wait entry until it changes; fails open after 65,536 polls, setting a fault bit. `timestamp_tick` samples low-24 MOS time before state dispatch, uses modular deltas; pause rebases raw time. PNST publishes a completed scheduler iteration after the wait. The game stopwatch and bit-transition delay use the same clock. | Wait entered after an edge usually consumes the **next** one; first-generation excess waits can look like work overruns. Low-byte equality repeats every 128 edges, the low-24 full epoch repeats after 2²³ edges; use modular arithmetic within bounds. CPU poll timeout is not a calibrated deadline. PNST's 8-bit even/odd sequence guards a read, not frame identity; terminal/pre-wait publications and pauses are not extra gameplay frames. **Source/host**; no PNST physical latch trace. |
| Foreground pending-edge claim and `EAB1`/pace totals: [vblank_wait_clock.inc](../../../../src/asm/vblank_wait_clock.inc), [frame_pace_fixture.inc](../../../../src/asm/frame_pace_fixture.inc), [dispatch review](../vblank-dispatch-review.md) | Previous consumed 24-bit MOS epoch → exact epoch admitted at the end of play/warp. Take a pending edge immediately, or use a bounded poll servicing music at safe boundaries. Setup, pause, and nonplay require a fresh wait. Immediate starts counted only if the next update actually starts. | Per counted update, `delta/2` gives delivered edges; zero-tick separate, `max(edges−1,0)` is the fixture's excess-update-opportunity count. Never replays a series of old physics steps. Pending claim alone isn't a miss. Cannot distinguish a display repeat from a partial update or from a missing IRQ. **Physical** screen totals and records; **host** synthetic pending/fresh/timeout/wrap coverage. |
| PRT2 outer-wait time: [vblank_wait_clock.inc](../../../../src/asm/vblank_wait_clock.inc) | Arm free system-clock PRT2 at 65,535 just before the real wait call, latch low/high on return; no timer IRQ, nominal 18.432 MHz /256 = 72 counts/ms (~13.89 µs/count). Accumulate fractional counts and output whole ms. | Wait-call wall time including poll, music service, preemption and probe overhead. Immediate claims bypass sampling. Refuse busy/wrong-clock timer; a terminal count (about 0.91 s) invalidates the total. Only a total, no calibrated per-frame end-to-edge interval and no VDP-complete start. **Physical** available e.g. no-art run 41,905 ms total; nominal prescaler calculation, not a fresh oscillator calibration. |
| PRT1 50 Hz music and foreground lateness: [prt-loader.inc](../../../../src/asm/prt-loader.inc), [music_clock.inc](../../../../src/asm/music_clock.inc), [MUS-001](../../MUS-001/TASK.md) | Nominal /256 count, 1,440 reload counts = 20 ms. ISR acknowledges expiry and increments 24-bit `lp_irqs`; foreground at a safe VDU boundary takes a stable IRQ-epoch/counter snapshot, counts elapsed periods and sends at most one prepared packet. Pause/warp can be silent; music-off stops the counter. `LPR1` has serviced, missed and worst lateness data. | Producer timer and packet service, not when sound samples were played or when a frame appeared. Late service includes earlier periods, IRQ mask/delivery effects and foreground delay. Snapshot retries an observed IRQ race, not an unsupervised timer expiry. **Physical** counters/listening and **host** playback qualification; independent of nominal 60 Hz video. |
| PRT1 reuse for SD and batch wall time: [earth_jit.inc](../../../../src/asm/earth_jit.inc), [earth_batch.inc](../../../../src/asm/earth_batch.inc), [earth_frame_trace.inc](../../../../src/asm/earth_frame_trace.inc), [fixture builder](../../../../nurples_tools/earth_jit.py) | Start/end latched /256 downcounter plus stable `lp_irqs`, convert reload difference ×1,440 plus count difference, nominal 72 counts/ms. Exact measured endpoints are the instrumented blocking file read and the enclosing upload/service path; variants overlap a refill and UART work. | Elapsed guest wall time (possibly preempted), not card-bus latency or pure UART/render service. Discard negative pending-reload samples and require active timer; per-row SD fields clip at 65,535 counts and mark invalid/multiple reads. SD/update flags allow no-refill comparison. `EFT1` stores 4 bytes/update, `EPS1` 6 incl. eligible pose/send counts. **Physical** raw and summarized SD comparisons. |
| Exclusive VBlank phase observer `EDL1`: [earth_deadlines.inc](../../../../src/asm/earth_deadlines.inc), [instrumenter and decoder](../../../../nurples_tools/earth_deadlines.py), [direct deadlines](direct-deadlines.md) | Observe low-24 MOS epoch at the frame boundary and around scroll, SD, row send, bitmap select/plot, tile pass, actor work, pose MOS sends, other and outer wait. Close against the exact claimed epoch, not another live read. | Ordered first and up to two additional edges assigned to the bracket covering the *serviced* IRQ; more/unresolved edges reconcile at aggregate level. One edge is not zero slack, nor does a send straddling an edge establish why it was late. Adds register saves, clock reads and tags; no new IRQ or in-play SD writes. Cap 5,000 ×10-byte updates plus 33-byte header. **Physical** matched control and observed overhead; **host** linked code with synthetic epochs. |
| Sparse PRT1 pose-cost observer `EPT1`: [earth_pose_cost.inc](../../../../src/asm/earth_pose_cost.inc), [record and decoder](RESULTS.md#sparse-attribution-observer-separate-from-the-scored-games) | Every 61st counted update from 17, rotate publish, nonempty submit, or actual MOS send entry → return, with matched empty-call calibration; PRT1 epoch/counter and post-run RAM export. | Separates guest preparation/submission and send wall time, not parser/render/scanout. Includes IRQ/probe costs. Different scopes see different updates; don't subtract unmatched percentiles. **Host** linked workload replay and synthetic PRT; not a scored physical duration. |
| Historical timing code, not a current measurement: [timer.inc](../../../../src/asm/timer.inc), [two-VBlank review](../../../../devlog/2026-09-16-two-vblank-review.md) | Old /16 PRT1 IRQ counter and hardware/emulator reload choice against a nominal one-second MOS poll; no current game callers for that calibration. A private 30 Hz candidate called the fresh VBlank wait twice per update. | An old nominal calibration/reference, not a substitute for an independent PRT clock qualification. Two fresh waits are not an absolute every-second-edge deadline: an overrun can shift phase. No retained per-refresh latch/headroom proof for Nurples at 30 Hz. **Source/build** only for this inventory. |

## Transport, VDP and module completion paths

| Method and source | Actual start → end; mechanism | Fence, evidence and limitations |
| --- | --- | --- |
| Ordinary VDU writes and sync pose batch: [vdu_sprites.inc](../../../../src/asm/vdu_sprites.inc), [earth_pose.inc](../../../../src/asm/earth_pose.inc), [earth_batch.inc](../../../../src/asm/earth_batch.inc); MOS `src/serial.asm` | Prepare state/row/VDU bytes → synchronous RST 18 (or RST 10 for a byte) → VDU send routine return. UART0 pacing uses transmitter readiness/CTS on the checked MOS path. | Guest submission boundary; time can include serial pacing and queue backpressure, not necessarily the final byte leaving the pin. No proof the VDP parsed it, drew it, or accepted a frame. In-play `POSE.BIN`/EDL1 counts and sparse PRT stamps are guest-side unless explicitly marked otherwise. A smaller packet or fewer calls is not a scanout fence. **Physical, host, source.** |
| Async UART0 source and TX drain: same pose/batch code; RC3 `3.1.0_uart0_rc_3`; EMOS `3ab6d7fb:src/emos_uart0_rfc25_io.asm` | MOS `0x25` admits one immutable buffer; TX ISR callback after the source's final bytes are copied into UART FIFO; foreground polls release, then LSR bit 6/TEMT at port `0xC5` before interleaving commands/drawing. | Callback frees **source storage**; TEMT proves **eZ80 transmitter empty**, not VDP RX consumption. Some RC3/EMOS CTS waits mask IRQs; pending VBlank/PRT observations can be delayed. EDL1 async tags submission, not the later join as a separate scope. **Physical** async arms and **host** delayed-callback/drain oracle. |
| Stock query/ordering fences and display setup: [vdu.inc](../../../../src/asm/vdu.inc), [playfield_display.inc](../../../../src/asm/playfield_display.inc), [full-frame UART fixture](../../../../tests/asm/uart001_full_frame.inc) | Clear MOS flag → send cursor query `23,0,&82` → poll UART-RX-ISR-set flag; then clear mode flag → MODE or explicit `&86` → poll fresh flag and validate geometry. Text-colour query `&94` is the UART fixture's distinct receiver marker *after* source release and TEMT. Counts from `sysvar_time` measure whole fixture/quit latency there; mode waits are bounded CPU polls, not PRT timestamps. | Ordered interpreter/reply observation and actual mode/surface, not pixels done, vblank phase, or page ownership. UART and host interrupt delays are included in any round trip; ordinary replies are not sequence-tagged. Repeated mode query is not proof of how a failed SET fell back. **Physical** MODE 20 checks and C8 failure diagnosis; **source/host** UART fixture boundary. |
| Stock VDU C3/flush and buffered execution: [vdu_flip](../../../../src/asm/vdu.inc), [call sites](../../../../src/asm/state_game_init.inc), VDP `video/vdu_sys.h`, `video/agon_screen.h`, `video/context.h` (stock review pins below; retained R32 export inspected) | C3 is sent with RST 18. On the VDP, double buffer `swapBuffers()`; single buffer no-op + Canvas completion with VSYNC. CA drains pending draw work without itself proving display. Interpreter VSYNC-buffer callbacks poll a VDP frame counter and may wait for the command stream; Nurples Earth does not use them for pacing. Golem calls stock buffered scripts synchronously in command order on the receiver, with no per-update host reply. | MOS C3 return is not a swap ack. Receiver wait for a primitive/queued swap is a render/order boundary, not a witnessed DMA page latch; C3 also inserts a VSYNC wait, altering the slack being measured. Single-buffer Earth doesn't use C3 in its hot loop. Golem event order and EPS1 timing don't establish a frame fence. **Physical** Golem skip results, **host** direct/sync/Golem command-order equality, **source** VDP wait semantics. |
| R30/R32 custom graphics: [stock provenance and source review](/Agon/mystuff/agon-vdplet/.worktrees/sprite-scanout/docs/tasks/VDPL-061/STOCK-REVIEW.md), [branded R32](/Agon/mystuff/agon-vdplet/.worktrees/sprite-scanout/docs/tasks/VDPL-062/direct-set/README.md), [SET02 timing](/Agon/mystuff/agon-vdplet/.worktrees/sprite-scanout/docs/tasks/VDPL-062/direct-set/timing/README.md) | Stock review: VDP `1056ee38ec1cc68ed327bd32ee47d04b1c30597c`, vdp-gl `ac2dd5986daf496c43ae8e7fe41836274aec54a0`; stock artifact `02c59b88…` and branded R32 `85a8f7ff…`. Earth uses the same MOS pacing and VDU stream under R32. Sprite's separate SET02 instrumented images use ESP32 CPU cycles around one synchronous Canvas primitive, nominal 240 MHz. | The instrumented primitive interval includes plot work and ISR stalls; excludes UART, game, swap, latch and setup. Physical median saving ~57.5 µs per clipped Earth row there, not whole-frame slack. Earth EDL1 improvements are guest outcomes on a different firmware, not instrumented scanout timing. Scanline diagnostics are separate from frame presentation. **Physical + source**, no new measurement here. |
| Earth foreground VDPlet: [earth_pose_native.inc](../../../../src/asm/earth_pose_native.inc), [native.c](native.c), [typed follow-up](typed-follow-up.md) | Guest adjust + silent RUN consumes state; module takes and releases the input lease then runs `vdu_submit` or typed pose calls. The final acknowledged totals query checks for silently rejected batches before unload. Reply uses UART RX and a tagged keyboard callback; timeout uses low-24 MOS counter + finite instruction budget. Historical corrected scored app `d5caf877…`, untimed witness `e514dfef…`, production R03 `1698d5ce…`. | Released input is source lifetime; VDU/typed success shows ordered command/service completion, not when all poses were scanned. End-of-run reply reconciles submitted/accepted routine counts, not per-frame completion time. Separate witness has post-refresh scanline fingerprints during two stable smokes and ordered Earth trace parity. It is not a dense timing capture, no frame-ID latch stream. **Physical**, plus linked C/guest **host** controls. |
| Shared display scheduler / D8 comparator: [VDPL frame boundaries](/Agon/mystuff/agon-vdplet/docs/tasks/VDPL-063/frame-diagnostic/DRAW-BOUNDARIES.md) and [shared target](/Agon/mystuff/agon-vdplet/docs/DEV-TARGET.md) | Other clients' calibrated path has VDP-clock native draw return and display page submission, then row-zero DMA witness/latch and prior-page retirement, then tagged guest reply. The blocking diagnostic credits after retirement; shared pipelined paths separate admission and completion. ESP32 timestamp in µs, including ISR-entry delay for observed events. | **Not used by Nurples** as a presenter. Earth MODE 20 with registered sprites cannot simply adopt the mode-136 empty-sprite-list diagnostic unchanged. The provisional shared target does not turn Earth pose traffic into a page swap. Borrow event vocabulary and decoder/observer design, not a claim of stock visual timing. |

## Retained measurement examples

- **Physical, stock Bistromathics + unchanged EMOS:** [original and
  staggered](stock-no-jit.md). Original, no streamed art throughout the
  streamed interval: **0 / 4,544** excess MOS VBlanks despite visible top
  scanline errors. Staggered, resident starfield: **0 / 4,544**, including
  **0 / 430** dense; 37 pending-at-claim updates, no lost opportunities by
  this observer, and Smith reported smooth output. Neither is a counted
  60 distinct displayed images/s. Raw staggered report and decoded score:
  `.build/olimex/deployments/earth-stock-staggered-r01/evidence/attempt-run-no-jit-04/`.
- **Physical, shared VDPL `19074207…`:** [U256 pair](../u256-vdpl-ab/TASK.md):
  576/5,120 → 424/4,968 excess edges overall, 137/773 → 102/738 dense.
  Same per-update traced workload aside from frame-select sends; this is
  not a display rate instrument. Raw and score under
  `.build/olimex/deployments/u256-vdpl-ab-r01-startup-rebind-r01/evidence/`.
- **Physical, production/R32 and Console 8:** [EDL1 A/Bs and
  repeatability](direct-deadlines.md) and [C8 cold matrix](../console8.md).
  The saved EDL1 rows can identify clustering, interval distributions and
  extra-edge phases, not new versus repeated scanout. [R32 retained SD and
  report pins](olimex-deadlines-r32-r01.json) identify each measured arm.
- **Physical, private corrected typed provider:** [two timed orders and
  witness receipts](typed-follow-up.md); equal 4,544 updates and 22,754
  poses, with full game trace parity in the *untimed* witness. Separate
  `witness/evidence/{smoke-parity,earth-parity}.json` and
  `scored/evidence/scores.json` under the documented deployment root.
- **Host:** [FAE functional comparison and linked CPU tests](RESULTS.md)
  recorded 45,652 ordered matching VDP pose events (direct/sync/Golem),
  not refresh-latched frames. The CPU tests also synthesize epoch wrap,
  phase attribution, delayed TX callback/TEMT and access to PNST. No
  additional target measurement was made for this inventory.

## What to add for a common protocol (proposal only)

| Target | What Nurples can return now | Minimum addition |
| --- | --- | --- |
| Nominal 60 Hz (every refresh) | One EDL1 row per counted 60-Hz-target update, delivered-edge counts/phase bins, whole-run aggregate, guest-side wait-time total; individual visual observations only. | Record intended refresh **before** completion. For a guest proxy join completion of command emission and an IRQ-entry stamp on one independent monotonic PRT timebase, not two MOS counter reads; extend the timer or bound rollover and preserve the original ISR. Label result **guest submission → delivered edge**, not renderer slack. For actual render slack add a VDP renderer-drain stamp and the relevant refresh/cutoff on the **same VDP clock** (or qualify a shared external clock). |
| Nominal 30 Hz (every 2 refreshes) | Two-VBlank historical review, but no phase-locked goal and no per-refresh display IDs. Existing EDL1/PNST layout can take new sequence fields. | Keep one absolute refresh anchor, schedule every second edge; log intended hold vs missed scheduled update. Use the same renderer/scanout observers. Compare phase-locked cadence, not calling an entry-sampled wait twice. |
| Nominal 15 / 12 Hz (every 4 / 5 refreshes) | No Nurples physical cadence evidence; existing loops can count MOS edges only. | Same anchor and measured period, with divisor 4 or 5. No rate-specific new clock. Count intentionally held refreshes separately from misses and classify skips/coalesced epochs explicitly. |

For **realized display cadence**, every refresh needs a refresh ID and
observed content/pose ID. On single-buffer stock Earth, use an external
VSYNC-synchronized capture with distinguishable test markers at more than
one vertical position (or a qualified VDP-side scanout fingerprint) and
report new, repeat and mixed/partial updates. A marker at row zero alone
cannot certify the rest of the screen. Do not add a present or retirement
credit to the stock path on paper: it has no exclusive page to retire.
The stronger atomic definition needs an owned back page, drained producer,
driver cutoff/admission, first displayed-page witness and previous-page
retirement; preserve those distinctions when qualifying a new combination
of mode and sprite handling. The corrected MODE 20 smoke fingerprint is
a possible oracle starting point, not a measured 60-Hz stream.

For each update use `next_observed_vblank_us − render_done_us` for the
nonnegative next-edge interval, `intended_vblank_us − render_done_us` for
**signed** deadline margin, and `driver_cutoff_us − render_done_us` only
where the driver has an earlier qualified cutoff. The next-edge interval
can look good after a deadline miss. Derive intended time from the measured
refresh phase, not nominal rate or the reply time. Pair overlapping events
by run/session + generation + update/pose/ticket, and retain separate
enqueue, source-release, RX reply, render, admit, latch and retire stamps
where they exist. No subtracting ESP32 microseconds from raw eZ80 counts
without calibrated offset, drift and uncertainty.

Reuse EDL1's bounded RAM-only capture, cohort checks and post-run export.
Add matching raw and aggregate modes: counts, intent/repeat/miss categories,
gap histogram, mean/min/low-tail signed slack, missing/overwritten records
and wrap/counter checks. First compare observers off/on under one held
workload (stock resident-starfield staggered Earth as the known smooth
case, and a separate pinned JIT/pose-heavy workload with misses). Measure
the stamp and logging overhead before interpreting sub-frame headroom.
