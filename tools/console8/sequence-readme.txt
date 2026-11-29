Console8: six original Earth runs, one boot per firmware. MOS unchanged.
Start each suite manually from the MOS prompt. Do not reset between games.

1. FLASH VDP /VDPL014.BIN    (confirm Y and let FLASH reboot)
   Verify the VDPlet v0.1.4-alpha identity. Then type: MOSLET:NURPV
2. After "6/6 returned; reports saved. Suite complete.", note any anomalies.
   FLASH VDP /VDP_2.16.0_Bistromathics.bin    (confirm Y; let FLASH reboot)
   Verify stock Bistromathics 2.16.0. Then type: MOSLET:NURPB

Each suite runs U1024, U256, U512, A512, A256, SYNC in that order.
Allow at least 8.3 minutes of gameplay per suite, plus six asset loads/exits.
On a crash, unexpected boot banner, hang or "Suite stopped", note the last
Running line and what was on screen; do not rerun the affected suite. A
mandatory reset to recover ends that cohort's uninterrupted sequence.
The two firmware selections are manual; these game reports cannot identify
the firmware. Keep all files for collection, including partial results.

Reports under /NURPTEST/VDPL014 and /NURPTEST/STOCK. ATTEMPT.TAG before
game entry; RETURN.TAG only after returning and validating DEADLINE.BIN.
The cohort goes from ARMED.TAG to BUSY.TAG at entry, to DONE.TAG only after
all six. Nothing is added to autoexec.txt. No reset, warm boot, automatic
flash, retry or resume. The old cold-start results are left in place.
