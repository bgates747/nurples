# EARTH-001 — U256 changed-frame A/B on the shared VDPL target

Run the original U256 direct fixture and its changed-frame twin once each
on the same Olimex firmware, with a fresh mainboard reset before each.
Measure the sprite frame-select traffic saved and whether that improves
dense-frame pacing. No gameplay, timing, asset, or production changes.

- EARTH-001-U256-VDPL-01 [x] Pinned the retained guests, shared assets,
  current bench packet and reviewed manifest. Configured offline preflight,
  operator readiness, scorer tests and historical U256 replay passed.

- EARTH-001-U256-VDPL-02 [x] Verified checkout, retained assets and staged
  the two fixtures and candidate using the refreshed startup pin. The
  shared-target checker passed before staging and candidate dispatch.

- EARTH-001-U256-VDPL-03 [x] Installed and verified the exact shared image.
  Reset once before each arm, proved distinct boot IDs and collected both
  validated EDL1 reports via UART, direct first.

- EARTH-001-U256-VDPL-04 [x] Verified matching per-update workload,
  reported traffic and skips, restored verified production and checked
  in. The scheduler confirmed release. No replay.

## Execution contract

- User approved this pair on December 2. Operator: Nurples. Use the
  [commissioned Olimex procedure](/Agon/mystuff/agon-extender/docs/operations/olimex-bench/README.md)
  and standard runner `7ae804f40becc2160416ba7d3f2361bfdcb92269`. No other
  projects' firmware, card files, historical reports, or boot scripts are
  inputs to change. Authorize only the normal candidate and production
  FLASH phases, exact selected-image verification, and handback.
- Shared target: `/Agon/mystuff/agon-vdplet/build/dev-target/firmware.bin`,
  SHA-256 `19074207c7d416899a7c4260bcd0b966214de4d9a84885ad918370030e501284`.
  Save the live reviewed manifest in the packet. The fixtures use ordinary
  VDU/sprite commands, not a VDPlet module or typed ABI. No changes to the
  shared provider. Use ordinary FLASH with automatic slot discovery and the
  board's commissioned partition table. Do not assume the shared image has
  the optional scripted slot-switch receiver.
- Preserve exact binaries `c1180afc…` and `5732bc76…`. Both read the same
  absolute `/test/earth-ab-vl1/control/` assets, retained from the earlier
  qualified runs and protected during maintenance. Check their metadata
  under custody before staging; if missing or inconsistent, stop without
  adding, overwriting, or rereading payloads. Use fresh arm directories
  under `/test/nurples/u256-vdpl-ab-r01` for executables and outputs. The
  project incremental receipt is not provisioned, and the historical
  source asset paths are outside its root. No card marker work.
- Confirm the checksummed startup during normal stage before either reset.
  Use the commissioned USB RTS reset and require the fresh neutral input
  witness before each RUN; the standard runner also challenges the MOS
  prompt. Keep the same approved firmware, 256-byte SD reads and uploads,
  pose workload, 4,544 updates, and dense threshold (eight eligible poses).
  Mirror policy remains on, as for the retained Olimex EDL1 comparison.
- Each run has a 300-second application budget. Original results remain
  in their existing workspaces; this packet and physical evidence stay
  under `.build/olimex/deployments/u256-vdpl-ab-r01/`. From prior matched
  U256 reports, allow roughly 1½ minutes of game time per arm, separate
  from the common stage, FLASH, reset and report work. The detached service
  uses the configured runner bounds and wakes Nurples when joined.

## Frozen input record

- Packet SHA-256: `f7d3c6844adedd0cfa86307327b9fae3b75ddd41f834e13c4c9e4d669ca01612`;
  reviewed VDPL manifest SHA-256:
  `3d7987ccf75aa22f4dd5ed9ed050133360f10c79ab084708416a09b1003d2bbe`.
  See `.build/olimex/deployments/u256-vdpl-ab-r01/packet.json`.
- [prepare.py](prepare.py) derives the packet from the already retained
  controls; it refuses changed hashes and existing deployment paths.
  [run.py](run.py) pins the unchanged project-local scoring modules, uses
  the standard stage/install/run/restore/handback phases, and records the
  reset and shared-asset witnesses in the same evidence root.
- Offline replay reproduced the original production control's 515 whole-level
  skips, 120 dense skips and 22,754 eligible frame selects. A deliberately
  inconsistent serial total was rejected. These are decoder checks, not new
  performance results.

Scheduler confirmed Nurples first in the FIFO behind Rally. Wait for the
slot-open message, recheck the runner and shared pin, then launch the
standard detached bench completion service with
`/Agon/mystuff/olimex-bench/.venv/bin/python` and this silo's `run.py run`.
Put the service log beside the packet (the launcher owns creation of the
fresh `evidence/` root). Allow 3,600 seconds for the bounded batch and
completion notification. Check in only after the joined handback.

## December 2 — stopped before staging

The slot opened. Offline preflight and the shared app guard passed again.
Checkout verified production v0.1.4-alpha on app0, with no pending firmware
operation. The detached worker started the foreground UART listener for the
read-only retained-asset check. The runner's bounded startup-file check
rejected `/autoexec.txt` against the packet's frozen identity before any
asset metadata verification or standard stage phase.

The [service log](/home/smith/Agon/mystuff/nurples/.build/olimex/deployments/u256-vdpl-ab-r01/u256-vdpl-ab-r01.log)
and adjacent terminal receipt record exit 1. No fixture or firmware was
uploaded, no reset or RUN occurred, and there are no A/B results. The
listener's EXIT was not witnessed; no handback was attempted. The scheduler
still shows this operator as active. Preserve the original evidence and
wait for Smith's disposition before diagnosis, retry, or check-in.

Smith confirmed the installed startup file is correct (Extender chat,
message `01a2387e-ec18-7c80-8d13-fdf9d85756a9`). Under the unchanged grant,
Nurples made one read-only bounded capture on the original listener.
[Capture receipt](/home/smith/Agon/mystuff/nurples/.build/olimex/deployments/u256-vdpl-ab-r01/startup-capture-r01/capture.json):
40 bytes, SHA-256
`91428508c4a8192afb4706057bec28f071b45488294752c70b753bfb73b9f542`.
Extender received the file path and digest. No card write, EXIT, reset or
stage. Awaiting the refreshed packet and listener disposition.

Extender refreshed the contract-1 job in
`.build/olimex/deployments/u256-vdpl-ab-r01-startup-rebind-r01/`:
SHA-256 `9f382f5496cc329cc7368badc424ff8dbb17e36ce8ab723176d42834071028d8`.
Verified only the startup identity changed. The captured startup contains
keyboard setup, not a fixture invocation. Under the same grant, the
commissioned EXIT succeeded and a fresh MOS witness confirmed idle state.
Launched `nurples-u256-vdpl-ab-startup-r01.service` with the refreshed
packet and a new evidence root. Await the joined notification before
check-in or any continuation.

## December 2 — matched Olimex result

Both arms ran on the verified `19074207…` app on slot 1, with distinct
boot witnesses (208443671 and 208443673) and no mid-arm reboot. Both
completed 4,544 updates, including the same 636 dense updates. The
per-update refill flags and eligible pose counts match. The two 45,473-byte
EDL1 reports passed UART digest reconciliation, structure and serial-counter
checks.

| Measure | U256 direct | Changed-frame |
| --- | ---: | ---: |
| Eligible formation frame selects | 22,754 | 2,827 |
| Frame selects / update | 5.01 | 0.62 |
| Frame selects / elapsed second (nominal 60 Hz) | 266.65 | 34.14 |
| Eligible frame selects during dense updates | 5,526 | 678 |
| Peak frame selects on a dense update | 10 | 9 |
| Dense updates with no frame select | 0 | 510 |
| Eligible pose command bytes | 341,310 | 261,602 |
| Dense skipped / VBlanks | 137 / 773 | 102 / 738 |
| Whole-level skipped / VBlanks | 576 / 5,120 | 424 / 4,968 |

The candidate omitted 19,927 frame selects (87.6%) and saved 79,708
eligible pose bytes (23.4%). It missed 35 fewer dense VBlanks and 152
fewer over the whole level. Dense-frame select bursts still reached nine,
despite 510 dense updates with none. SD p95 was 2.861 vs 2.847 ms over
3,583 reads each. These are one matched pair, not a repeatability or
visual-quality verdict. The wire totals are derived from eligible
formation commands, not a full UART capture.

### Decision — keep changed-frame sends

Smith accepted the optimization on December 2. Keep it when layering
later pose optimizations; use the changed-frame U256 arm as the baseline
for those comparisons. Preserve the original always-send build as a
historical control. Keep movement and animation timing unchanged, and
send the frame when the slot's current frame is unknown (including first
use, reuse or invalidation).

- EARTH-001-U256-VDPL-05 [ ] Carry the accepted optimization into the
  normal game path and qualify that integration separately. This A/B
  changed only the private test fixture, not the production game.

[Decoded results](/home/smith/Agon/mystuff/nurples/.build/olimex/deployments/u256-vdpl-ab-r01-startup-rebind-r01/evidence/comparison.json)
and adjacent raw reports remain in the refreshed evidence root. Stage
took 46.60 s, install 81.38 s, the run-and-collection phases 122.68 s
and 120.02 s, restore 78.81 s, and handback 3.51 s (supervisor wall time).
Production `1698d5ce…` was verified back on app0 by the compact target
digest, and joined handback confirmed working MOS, listener offline,
transfers idle and serial handles free. The scheduler confirmed release.
