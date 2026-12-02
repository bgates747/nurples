NURPTEST - six Console8 Earth timing runs

Boot or reset normally; do not hold Shift. The game selects keyboard and
fires automatically. No commands or playing are needed. Allow about 1.5
minutes of play per arm, plus startup, asset loading and report checks.
No firmware installation is requested. For a stock comparison, note the
actual MOS and VDP boot versions when you start.

Wait for "Reset Console8 for the next run", then reset the whole machine.
Do not reset at the game's outro before the launcher checks the report.
After run six, expect "6/6 reports saved" and "Disarmed". Return the card.
Each arm has its own DEADLINE.BIN. If the game hangs, note the arm and reset;
an incomplete attempt is not replayed. Preserve all files on an SD error.

Order: U1024, U256, U512, A512, A256, SYNC.
U = unaligned Earth, A = aligned Earth; numbers are SD read sizes in bytes.
SYNC uses aligned 512-byte reads and synchronous pose batches. All six
send 256-byte background rows. No async MOS extension is needed.
