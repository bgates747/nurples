# EARTH-001 — U256 changed-frame A/B on the shared VDPL target

Run the original U256 direct fixture and its changed-frame twin once each
on the same Olimex firmware, with a fresh mainboard reset before each.
Measure the sprite frame-select traffic saved and whether that improves
dense-frame pacing. No gameplay, timing, asset, or production changes.

- EARTH-001-U256-VDPL-01 [x] Pinned the retained guests, shared assets,
  current bench packet and reviewed manifest. Configured offline preflight,
  operator readiness, scorer tests and historical U256 replay passed.

- EARTH-001-U256-VDPL-02 [ ] Reserve the bench, verify checkout, and stage
  only the required files. Use the shared target checker before staging
  and immediately before dispatch of each candidate phase.

- EARTH-001-U256-VDPL-03 [ ] Install or reuse the exact shared VDP image and
  verify it. With the same P4 and EMOS throughout, reset the mainboard once
  before each arm, prove distinct admitted boot IDs, and collect both
  validated EDL1 reports over UART. Run direct first, changed-frame second.

- EARTH-001-U256-VDPL-04 [ ] Require matched per-update refill and eligible
  pose counts. Report eligible frame selects, pose bytes, dense and total
  skipped / VBlanks, and any invalid samples. Restore verified production
  and check in. Stop on the first unexpected fault; do not replay.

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
