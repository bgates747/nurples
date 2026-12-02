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

- EARTH-001-TYPED-03 [ ] Compare the visible sprite frame/position and
  backend selection, lifecycle and refresh on the approved target before
  timing. Stop on panic, rejection, or output mismatch. Retain the
  [prior failed smoke and correction](/Agon/mystuff/agon-vdplet/docs/tasks/VDPL-063/OLIMEX.md#offline-registry-results).

- EARTH-001-TYPED-04 [ ] On the same approved timed image, compare the
  R03 VDU and typed arms with identical guest traffic, assets, pose table,
  fences and fresh mainboard boots. Require the saved R03 per-update
  workload and report dense and whole-level misses. A successful R03
  comparison does not establish the incremental benefit in a
  changed-frame game; leave the accepted changed-frame optimization intact.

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
