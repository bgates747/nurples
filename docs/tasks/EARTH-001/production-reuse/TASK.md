# EARTH-001 — Earth timing on the installed Olimex production baseline

Run the retained unaligned Earth timing control once with the maintained
runner and the verified installed production firmware. It must complete
the first level, return to MOS, and yield a valid timing report, without
installing, backing up, re-verifying over USB, or restoring firmware.

- EARTH-001-REUSE-001 [x] Packed the exact retained guest and assets.
  Commissioned readiness and configured preflight passed with only
  `stage`, `run-control` and `handback`.

- EARTH-001-REUSE-002 [x] Disposed without running. The production-only
  packet cannot exercise the redundant explicit install regression. The
  retained fixture and offline packet remain available.

- EARTH-001-REUSE-003 [x] Checked in the unused slot after a joined
  `verify-mos` witness; the scheduler confirmed release. There are no new
  timing results and no firmware operation was issued.

- EARTH-001-REUSE-004 [ ] Revisit the regression only after Extender finishes
  deploying and testing the new runner and procedures. Confirm the test
  actually exercises receipt reuse and cannot fall back to a write.

Smith selected the current production stack (Extender EMOS and P4 v0.4.0,
VDPlet v0.1.4-alpha), not upstream MOS/Bistromathics. The production-only
manifest uses `"firmware": {}`, the ordinary no-firmware-phase path. It
does not exercise an explicit install/restore phase's receipt-reuse branch.
The retained guest and asset pins come from the November 26 Earth control.
No game change or compilation is necessary.

Use the shared runner at `a71fbe7fafb4e6a2a27253e6f59357be86e88b31` and its
current bench guides. The first-use Nurples incremental receipt is not
provisioned; stage this one run under a fresh `/test/nurples/earth-reuse-r01`
namespace, without inventing a receipt or migrating historical evidence.
The 300-second arm bound is inherited from the retained job. Use the usual
unattended completion supervisor for the run. Do not run the aligned arm
or reuse its prior reports. No previous fixture is modified.

## Pinned packet and custody

Packet: `/Agon/mystuff/nurples/.build/olimex/deployments/earth-reuse-r01/job.json`
(SHA-256 `1f0ca7da636486ae4e3288ffb4861c9592a04455835eb4db4f2a8a11ba3785bd`).
Use `/Agon/mystuff/agon-extender/agents/bench-025/nurples-pilot-r01/bench.local.json`
(SHA-256 `f43add80d6d5650cc73b20651d65fb1a78604bd6a00d11fe635ed501bacc6e77`).
Evidence root: use `evidence-r01` next to the packet. Operator chat
`019fc0a7-f33a-7160-a663-427af9394e01`. From the shared checkout run its
`.venv/bin/python scripts/olimex_bench.py` with those job, hash, config,
evidence and operator arguments and the individual phase. Use the shared
completion wrapper for long phases. Record the inventory's four image
identities, original proof paths and active slot after checkout and again
after joined handback. Reject an unproved or different baseline without
installing anything.

The scheduler granted the slot. Smith then requested check-in without the
run. The [joined MOS witness](/Agon/mystuff/nurples/.build/olimex/deployments/earth-reuse-r01/unused-checkin-r01/verify-mos/complete.json)
confirmed a responsive prompt using the standard runner. No fixture
staging, listener, reset, launch, or firmware action occurred. The
[check-in](/Agon/mystuff/nurples/.build/olimex/deployments/earth-reuse-r01/unused-checkin-r01/checkin-delivery.json)
was delivered and the scheduler confirmed the bench free.
