# EARTH-001 — Stock Console8 cold-boot comparison

Prepare a private SD package that runs the six stock-compatible Earth deadline fixtures on Arthur/Bistromathics, one per physical reset. Only the launcher is new. No new benchmark runs, firmware changes or real card access during preparation.

- C8-EDL-01 [x] Assemble a MOSlet at B0000h to run the six pinned programs at 040000h in the R32 order, omitting async. Mark each attempt durably before entering the game. Distinguish incomplete reports from unattempted runs; never overwrite evidence or replay a crashed arm. Check the report on return and after an interrupted boot. Report the six outcomes and disarm after the last attempt.

- C8-EDL-02 [x] Prepare and verify one private package with the exact six binaries, shared assets, both Earth files and a short SD runbook. Check the linked MOSlet under normal and interrupted file handling with host-side tests; no emulator deployment or hardware run in this tranche.

- C8-EDL-03 [x] After Smith hands over the card, verify the active boot chain and collisions before staging. Smith owns the backup. Append only the launcher call; do not edit an executing FAT boot script. Disarm automatically; remove only that appended line on collection. Verify and compare the six EDL1 files separately from launcher qualification.

Recovery: the old bench manifests, private BINs, assets and timing evidence remain untouched. Build outputs belong only in ignored local storage. Do not change production, existing review profiles or another project's files.

## Preparation evidence — 2026-11-28

Contract freeze: `96bb8e853772d6d274f82fbcdd058b3da16e363f` on dev.
Smith chose deferred boot-line removal. [Runbook and arm order](../../../tools/console8/README.md).
Private overlay `.build/console8-earth-r01/sd/`: 14 files verified, including the
six original executables from R32 manifest `b4209645…`, six assets, the 1,409-byte
launcher `71ee565052e5fa04de0238ed94f3c3c954d17f07832e19d9851007b0d24c43ac`
and an empty arming token. Off-card manifest SHA-256:
`7fd2543a37a908a184ffe4170ec9844227835d1f14717b1cef0b92e5a235088c`.

The linked-instruction harness replayed the six authentic archived reports into
an in-memory filesystem, not a machine emulator or game run. Its first pass
caught left-to-right assembler evaluation in the EDL1 length; the corrected
listing loads 45,473. Final pass covered six resets, same-boot duplicate
suppression, interruption before/after save, final-boot reconciliation, absent,
short, wrong-offset and inconsistent reports, pre-existing report refusal and
short program read. The four Python tests also passed (exact boot-line undo,
collision/changed-file refusal and scoring/attribution of the saved reports).
Hardware startup, FAT durability and C8 performance remain unqualified pending
C8-EDL-03. No real card access, game recompilation or firmware work.

## Card handoff — 2026-11-28

Staged the six frozen fixtures to AGONC8 (FAT UUID `8658-1C23`) on Oryx.
Both higher-priority startup scripts were absent. The 14 manifest files and
the on-card runbook passed readback before the guarded caller was appended.
The original 41 bytes of `autoexec.txt` and Smith's `autoexec.bak` were
preserved. The final startup file and backup were checked after filesystem
sync; the card was left mounted. The off-card
[stage receipt](../../../.build/console8-earth-r01/card-stage-r01.json)
includes the before/armed hashes needed for removal on collection. No firmware
was installed or identified by this transfer. Still pending: physical runs,
archive/score the raw files and remove only the appended caller.

## Returned card — six runs completed

U256 (unaligned Earth, 256-byte SD read every frame, direct poses) had the
fewest dense skips on Console8, one fewer than A512. The same binary landed
between the two Olimex firmware results. One run per fixture per configuration;
the EDL1 format does not identify the Console8 firmware.

| Fixture | Console8 dense skips / VBlanks | Olimex production VDPlet | Olimex R32 | Console8 whole-level skips / VBlanks |
|---|---:|---:|---:|---:|
| U1024 direct | 105 / 741 | 122 / 758 | 92 / 728 | 453 / 4,997 |
| U256 direct | 101 / 737 | 120 / 756 | 91 / 727 | 433 / 4,977 |
| U512 direct | 103 / 739 | 123 / 759 | 89 / 725 | 434 / 4,978 |
| A512 direct | 102 / 738 | 122 / 758 | 89 / 725 | 433 / 4,977 |
| A256 direct | 105 / 741 | 121 / 757 | 88 / 724 | 435 / 4,979 |
| A512 sync | 104 / 740 | 122 / 758 | 89 / 725 | 432 / 4,976 |

Each report passed full EDL1 validation. All 4,544 per-update refill flags,
eligible pose counts and send counts matched the corresponding archived R32
workload (previously matched against production), including the same 636
dense updates with eight or more eligible poses. All six raw files (45,473
bytes each), six attempt markers and the disarmed token were archived with
matching [card hashes](../../../.build/console8-earth-r01/collected/card.sha256).
[Decoded scores](../../../.build/console8-earth-r01/collected/score.json).
Restored `autoexec.txt` from Smith's `autoexec.bak`, synced the card, and
verified both match the pre-stage SHA-256; the card remains mounted and
the reports were left in place. [Restore receipt](../../../.build/console8-earth-r01/collected/card-restore.json).

## Same-boot restart comparison — approved November 28

Run those same six binaries in the same order on the Console8, first on the
published VDPlet v0.1.4-alpha, then on stock Bistromathics 2.16.0. Each
firmware starts freshly booted; no reset or warm boot between its games.
This tests the VDPL-059 mode-switch repair under repeated real game exits.
Six clean returns are evidence for this workload, not proof of no memory leak.

- C8-EDL-04 [ ] Prepare a manual-start, self-advancing MOSlet for each named
  cohort. Share unchanged original guests/assets. Separate writable report
  directories; preserve the cold reports, original launcher, boot file and
  backup. Stop at the first missing/invalid report or interrupted attempt;
  never silently resume, rerun or count a saved report alone as a clean return.
  Check both linked runners under the MOS-call harness. Stage and verify on
  AGONC8, including the release app at card root and the existing stock image.
  No automatic flash; Smith verifies the boot banner and selects the matching run.

- C8-EDL-05 [ ] Collect returned EDL1s, attempt/return witnesses and final
  suite markers separately. Match workload counters, compare cold stock and
  both no-reset cohorts by fixture (dense and whole-level skips/VBlanks, wait
  and SD times). Flag hangs, reboots, mode or scanout problems separately from
  timing. Run order changes the fixture as well as elapsed session time; a
  late-arm slowdown isn't proof of degradation without a matched repeat.
