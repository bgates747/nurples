# Earth deadline fixtures: send only changed sprite frames

Prepare private candidates for the six Console8 fixtures and their Olimex
async sibling. Keep selecting and moving sprites in order on every update;
omit a shared pose's absolute frame command only if the selected slot is
already known to show that frame. This tests traffic, not animation phasing.

- EARTH-001-POSE-35 [ ] Preserve the original runs and executables. Build
  each candidate against its pinned control, into a separate directory.
  Force initial frame before show on assignment/reuse, handle frame-list
  reset and other frame writers, keep current timing, poses, uploads, reads,
  visibility/order and async lifetime barriers. Do not change production.

- EARTH-001-POSE-36 [ ] Verify linked command streams (same moves and frames
  at movement, independent slots, change, reset and reuse). Keep per-update
  send counts and dense scores usable. Prepare private build outputs without
  deploying or running a new hardware suite. No speedup is assumed.

Possible follow-up only: initialize each formation ship's existing eight-tick
animation countdown to a deterministic slot-dependent phase, then keep its
usual period. Measure changed-frame bursts separately; don't change the look
or random stream of the current comparison.
