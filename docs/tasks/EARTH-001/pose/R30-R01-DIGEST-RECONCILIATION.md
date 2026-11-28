# R30 R01 pending install reconciliation

The completed FLASH dialogue recorded a write intent for app1. The USB
verification worker then stopped at ROM sync and joined with exit 1. That
leaves the selected slot and its application unverified. Runner
660d73903d6b332f9c6ea8d8fe5857938b68d49f has an exact-range target MD5
primitive, but no maintained pending-install reconciliation phase. This
record binds a proposed continuation for review. It is not a runner or a
commissioned command.

## Bindings

Use the exact retained R01 manifest
`olimex-deadlines-r30set-r01.json` SHA-256
`b9bd3321e09893dfeaaba0397ede56ab8449bf1a2d3ca871f772c172ecd92ccc`
and its partition table and source image pins. Match the current pending
record to the original `bench-01/install-mainboard` directory, component
`native_vdp`, method `agon-flash-v1.9`, selection candidate, and slot 1.

| Existing R01 evidence | SHA-256 |
| --- | --- |
| write-intent.json | 5ed8e0aeff2790db58a8e3a1e74842d458d77facb039feda11d8fd7257772fd2 |
| ota-reboot-announced.json | cebe61cc01ec88c9da0682b5d3064c974d8c1f1b6f54e2c1bea086c18fc77d8c |
| child-terminal.json | c94f1ccff30211bc668efb1d4ee43f890076becb3604a852d6da2dac641db84b |
| blocked.json | 4c264499ac667617fbb09a71d5ed75ab31ffcd5ccfd87f19c5cbe6c9a67dbf2a |
| operation-binding.json | 63c3fe1a0a91a38032aca7201c3a5587e9026696a0d074c97950f2aaeba06a5f |

## Required continuation behavior

1. Under the active Nurples lease and standard operation lock, verify the
   original worker joined, the pending and companion records still match
   and MOS/transfer state admits verification. Use a fresh evidence directory.
2. In one read-only USB programmer session, verify board identity and
   partition table, read and parse the selector, then request the ESP32's
   MD5 for the exact pinned application range on the selected slot. app0
   expects the 1,117,392-byte production restore pin. app1 expects the
   1,080,336-byte R30 candidate pin. Select the expected extent from the
   selector inside that session. Stop on sync, selector or digest failure.
   Preserve the pending inventory and evidence on any failure.
3. Close USB, restore normal boot, and witness fresh MOS. If app0 matched,
   establish a new verified production receipt and reconcile the exact
   pending intent. No FLASH write is necessary in that case. If app1
   matched, establish a verified candidate recovery receipt, then use
   Agon FLASH for one production restore from the pinned SD copy. Verify
   its on-card CRC before confirmation, then prove app0 by compact digest
   and fresh MOS. Publish ready production only after those receipts agree.
4. Preserve the original failed phase. Never fabricate its success receipt,
   clear pending by hand, replay the install or download the application.
   Start fresh staging only from the independently verified production state.

The maintained `app_digest` helper verifies a slot supplied by the caller.
The needed selector-driven two-pin entry and inventory reconciliation are
not exposed by the current CLI. `verify-mos` verifies only the CLI, while
`recover-after-*` stops on firmware write evidence or pending inventory.
