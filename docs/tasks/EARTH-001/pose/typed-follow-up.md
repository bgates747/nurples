# EARTH-001 — Finish the typed sprite-pose A/B

Smith asked to finish the typed-pose test before returning to stock VDP.
Compare a VDPlet that expands the Earth pose records into ordinary VDU
commands with one that applies those same records through the typed
sprite service. Report a candidate for the base VDPlet firmware only
after visible correctness and a measured benefit. Do not promote it as
part of this test.

- EARTH-001-TYPED-01 [x] Verified that the retained R03 smoke and Earth
  pairs match their recorded hashes; each pair differs only in its
  embedded 1,340-byte module. Confirmed both corrected provider hashes.

- EARTH-001-TYPED-02 [x] Smith clarified that qualifying new VDPL code
  is exempt from the routine shared-image rule. Use the existing corrected
  witness and scored images under this test only. The historical packets
  remain retired. The shared `19074207…` pin is unchanged.

- EARTH-001-TYPED-03 [x] The joined smoke arms matched both post-refresh
  frame hashes and the ordered semantic trace. The untimed Earth runs
  matched the complete pose and lifecycle trace before timing. Retain the
  [prior failed smoke and correction](/Agon/mystuff/agon-vdplet/docs/tasks/VDPL-063/OLIMEX.md#offline-registry-results).

- EARTH-001-TYPED-04 [x] Both orders matched the archived R03 work and
  passed the scored run checks after fresh boots. The typed arm missed
  fewer VBlanks in both orders. This does not establish its incremental
  benefit after changed-frame sends; preserve that accepted optimization.

Smith's December 2 approval is message
`01a23893-6dfa-7502-8e5f-8813c8e883f1` in Nurples chat
`019fc0a7-f33a-7160-a663-427af9394e01`.
The [VDPL-063 Earth comparison](/Agon/mystuff/agon-vdplet/docs/tasks/VDPL-063/CONTRACTS.md#earth-comparison)
holds the exact workload and acceptance contract. The archived corrected
scored image is `d5caf87731cb950ed0b8c45a87bd1409849e6db38931503b0dd51963d25c673e`;
its witness sibling is `e514dfef66a997d1b093c91526b619d39c7d14c46ad67f32d1acadf46bbfa7e5`.
Keep both as evidence. Prepare fresh versioned packets and save the
reviewed manifest once the test target is agreed. Run the shared-target
guard for shared-target jobs, not for the approved private experiment.
For this exception pin the exact two private images and verify those pins
before stage and dispatch.

## VDPlet owner confirmation — December 2

VDPlet checked the exact shared BIN and ELF. They include the profile-8
`vdu_submit` control path, but not the typed ABI 1.9 table or the
VDPL-054 sprite-registry lock and retire-before-clear ordering. No
qualified successor with the Earth combination is available. A shared
successor must retain the other consumers' ABI views and services and
recheck F060 placement after relinking.

The shorter alternative is a Smith-approved Earth-only exception using
the pinned corrected witness image for untimed correctness, then the
pinned corrected scored image for both timing arms. It needs a fresh
commissioned binding and preflight, not a replay of the old packet. In
either route, keep tracing off for scored runs and verify actual
post-refresh output and matching lifecycle state before scoring.
Smith selected this exception on December 2. Keep the witnessed and timed
reports distinct. Use both timing orders from the earlier qualification
contract so an order effect cannot masquerade as a speedup, with a fresh
boot before each arm. Restore verified production once after each image's
job and retain one reservation through final handback. No new build,
firmware publication, or promotion.

## Commissioned packets

Fresh contract-1 packets passed configured preflight and operator
readiness on `7ae804f40becc2160416ba7d3f2361bfdcb92269`:

- Witness packet: `149a621993cc3082966e50ac173b90937b802ea93ec971026b3979ae6c927aac`.
- Scored packet: `e3354072d89d88c809d5b402ba2f63aa5aea00bd7e7a756eb603ba34f5387f04`.

Use [typed-olimex.py](typed-olimex.py) and
`.build/olimex/deployments/typed-pose-registry-r03/`. The launcher first
checks inherited asset metadata without changing it, and witnesses the
protected startup before resetting. It runs the two one-ship smokes and
compares post-refresh frame hashes before untimed Earth trace parity.
Only those gates can admit the two timed orders. Reports reconcile to the
serial markers; each full run uses the exact archived per-update workload
fingerprint. The archived successful smoke and Earth report passed local
replay; the control transcript was rejected under the typed module ID.

The standard phase runner handles UART, FLASH, compact independent
verification and handback. The project runner witnesses each reset and
refuses to replay any phase directory. Use a detached completion service
with a 10,800-second outer ceiling, preserving individual runner bounds
and the 300-second maximum application wait per arm. Based on the recent
U256 timings, expect roughly 20 minutes total excluding queue time; the
diagnostic image is not scored and may run slower.

Frozen on dev at `076e4f3080246ead6d2bff72d0d8e99ccd50c126`. The FIFO
request was accepted for delivery. Wait for the slot-open and verified
production handback before any device access.

The scheduler opened the slot. Fresh configured preflight passed and the
installed inventory proved production `1698d5ce…` on app0. Started
`nurples-typed-pose-r03.service` under the held grant. The
[supervisor log](/home/smith/Agon/mystuff/nurples/.build/olimex/deployments/typed-pose-registry-r03/typed-pose-r03.log)
and adjacent joined receipt are the next evidence. Do not replay.

## Hardware result — December 2

Both smokes returned successfully, reported one submission and one pose,
and matched two distinct post-refresh MODE 20 frame fingerprints as well
as the ordered backend trace. Both untimed Earth runs matched all
151,744 trace records by digest. No panic or rejected invocation occurred.

On the uninstrumented `d5caf877…` image both timed orders matched all
4,544 updates, including 636 dense, 3,769 native submissions and
22,754 eligible poses. All eight game invocations had distinct,
witnessed post-reset boot IDs. Guest traffic was the same across methods.

| Timing order | VDU whole skips / VBlanks | Typed whole | VDU dense | Typed dense |
| --- | ---: | ---: | ---: | ---: |
| VDU then typed | 285 / 4,829 | 233 / 4,777 | 62 / 698 | 48 / 684 |
| Typed then VDU | 290 / 4,834 | 236 / 4,780 | 63 / 699 | 51 / 687 |

Mean missed VBlanks fell from 287.5 to 234.5 whole-level (**18.4% fewer**)
and 62.5 to 49.5 dense (**20.8% fewer**). This supports keeping the typed
service as a candidate for base VDPL. It does not validate every app
or establish a gain over a changed-frame baseline, and is not a
promotion. Whole-level observed run-and-collect wall times were
116.36–116.61 s for VDU and 115.86–116.01 s for typed; they include
host work and are not the game cadence metric.

[Smoke parity](/home/smith/Agon/mystuff/nurples/.build/olimex/deployments/typed-pose-registry-r03/witness/evidence/smoke-parity.json)
· [Earth trace parity](/home/smith/Agon/mystuff/nurples/.build/olimex/deployments/typed-pose-registry-r03/witness/evidence/earth-parity.json)
· [Scored timings](/home/smith/Agon/mystuff/nurples/.build/olimex/deployments/typed-pose-registry-r03/scored/evidence/scores.json)
· [Joined production handback](/home/smith/Agon/mystuff/nurples/.build/olimex/deployments/typed-pose-registry-r03/scored/evidence/handback/handback.json).
Both images were returned to verified production `1698d5ce…` app0;
the final handback proved MOS and idle transfers. The scheduler
confirmed release and opened Rally's slot. The shared app was not changed.
