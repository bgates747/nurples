# Earth deadline fixtures: send only changed sprite frames

Prepare private candidates for the six Console8 fixtures and their Olimex
async sibling. Keep selecting and moving sprites in order on every update;
omit a shared pose's absolute frame command only if the selected slot is
already known to show that frame. This tests traffic, not animation phasing.

- EARTH-001-POSE-35 [x] Preserve the original runs and executables. Build
  each candidate against its pinned control, into a separate directory.
  Force initial frame before show on assignment/reuse, handle frame-list
  reset and other frame writers, keep current timing, poses, uploads, reads,
  visibility/order and async lifetime barriers. Do not change production.

- EARTH-001-POSE-36 [x] Verify linked command streams (same moves and frames
  at movement, independent slots, change, reset and reuse). Keep per-update
  send counts and dense scores usable. Prepare private build outputs without
  deploying or running a new hardware suite. No speedup is assumed.

Possible follow-up only: initialize each formation ship's existing eight-tick
animation countdown to a deterministic slot-dependent phase, then keep its
usual period. Measure changed-frame bursts separately; don't change the look
or random stream of the current comparison.

## Preparation result — November 28

Frozen scope: `8fcb974f3573763b7c7fa8d5b5d07a8269a45b32`. The builder
reproduced all seven measured control hashes before applying the change.
[Candidate binary hashes](frame-delta-pins.json). Use
`--earth-frame-delta {u1024,u256,u512,a512,a256,sync,async}` with the ordinary
build script. Outputs: `.build/earth-frame-delta-r01/<arm>/nurples.bin`.
Use the six-arm stock overlay in `.build/earth-frame-delta-r01/c8-package-r02/sd/`.
The previous `earth-frame-delta-r01/sd/` verified file hashes but incorrectly
reused the control launcher's expected executable sizes. Do not stage it.
The packager now binds the exact six sizes from the pinned games to the
verified launcher table. The corrected MOSlet (`35eee56d…`) passed the linked
six-boot queue, report, interrupted-boot and error checks with the actual
packaged game binaries and simulated game returns. No card access or new
hardware run. This is still the physical-reset package: Arthur's soft boot
re-enters the startup script but does not reboot Bistromathics, so do not
score a MOS-only restart as a cold comparison.

The linked eZ80 checks covered all seven candidates: 32 slots, initially
unknown and unchanged frames, mixed command lengths, relative/external
frame writes, reset, slot reuse, first frame/move/show and exact on-wire
positions. The tests caught an uninitialized table fill; validity bytes now
start explicitly at zero. The existing async barrier still drains before
reuse. All 14 focused Python tests and lint passed.

The report remains 45,473 bytes, readable by the existing Console8 MOSlet.
Bits 2–7 of the last byte of each candidate row now count **eligible formation**
frame selects omitted on that update; the low two deadline flags are unchanged.
Use `python -m nurples_tools.frame_delta ARM DEADLINE.BIN --baseline ORIGINAL`
in the project venv to compare matched per-update workloads, dense skips,
actual sends/bytes, peak dense frame selects and dense updates with none.
Use `tools.console8.score --frame-delta` for a whole returned card.
These figures do not include incidental commands from other actors.
