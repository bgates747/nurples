# Console8 Earth tests

The card overlay is private: it includes the six unchanged music-bearing game
binaries. Do not publish or commit the overlay. There is no firmware image,
async arm, boot-file replacement, or remote bench dependency in it.

## On the Console8

1. With the prepared card inserted, reset the whole Console8 normally (don't
   hold Shift, which bypasses startup). No keyboard selection or firing is needed.
2. Let the game finish Earth. **Wait for the launcher's “Reset Console8 for
   the next run” message**, not the game outro. Then physically reset. Repeat.
   A MOS soft restart is not a substitute for a fresh VDP.
3. After the sixth attempt the launcher prints the number of saved reports and
   **“Disarmed”**. No seventh reset is needed after a normal completion. Return
   the card. The startup line is inert until it is removed off-card.

| Boot | Directory in `/NURPTEST` | SD refill | Earth DATA | Pose send |
|---|---|---|---|---|
| 1 | U1024 | 1,024 B / 4 rows | unaligned | direct |
| 2 | U256 | 256 B / row | unaligned | direct |
| 3 | U512 | 512 B / 2 rows | unaligned | direct |
| 4 | A512 | 512 B / 2 rows | aligned | direct |
| 5 | A256 | 256 B / row | aligned | direct |
| 6 | SYNC | 512 B / 2 rows | aligned | synchronous batch |

All six upload 256 bytes at a time. Each writes `DEADLINE.BIN` in its own
working directory. A closed, create-new `ATTEMPT.TAG` precedes entry into the
game. If a game hangs, note which run it was and reset: the launcher checks the
existing report, records a missing or partial report on screen as INCOMPLETE,
and moves on. After a crash in run six, one more boot **reconciles only**.
An unexpected filesystem error stops the queue with a diagnostic. Do not delete
markers, rearm the queue, or rerun a game to fix it; preserve the originals.

## Off-card handoff

- Pi5: assemble `nurptest.asm` with the project's `src/asm/mos_api.inc` in
  the assembly working directory, output `.build/console8-earth-r01/asm/NURPTEST.bin`.
  From the repository root, `.venv/bin/python tools/console8/package.py`
  creates a **fresh** `.build/console8-earth-r01/sd/` plus its off-card
  manifest. Each game and shared asset is checked against its frozen hash.
- At handoff, identify the actual card/mount, confirm Arthur and stock VDP and
  Smith's boot backup. Check Arthur really reaches root `autoexec.txt`:
  `!boot.obey` and `autoexec.obey` take precedence. Check boot script content
  incl. MOSlet search path and firmware/VDP setup. Stop on an unknown chain.
- Require unused `NURPTEST/` and `mos/NURPTEST.bin`. Other existing files
  named in the manifest can be reused only if their hashes match. Never
  replace shared assets or another project's startup. Stage, sync, and verify
  the named files; append the one guarded caller **last**, saving the small
  before/after receipt off-card (`package.install_line`). No card writes are
  needed to prepare or qualify the overlay.
- On collection, archive every attempt marker and raw report (including partial
  ones), then run `.venv/bin/python -m tools.console8.score path/to/NURPTEST`
  on the archive. It calls the existing full deadline decoder with the correct
  cadence, alignment and pose flags and reports missing/invalid arms. Check the
  armed/done token and receipt; restore only the exact appended caller
  (`package.remove_line`). If the script changed in the meantime, leave it
  intact for reconciliation. The guest never opens or edits the startup file.
