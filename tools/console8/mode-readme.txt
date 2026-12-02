Console8 / VDPlet v0.1.4-alpha / second-launch mode check

From one fresh boot, confirm v0.1.4-alpha on the banner and enter NURPMODE
at MOS. Do not flash or reset between games. The runner uses the original
U1024 and U256 programs and assets; only U256's loading-check failure path
is redirected in RAM. Allow about 83 s of play per completed game plus loads.
Nothing edits startup, and a stopped or completed attempt cannot resume.

On a mismatch it sends one fenced mode query (no new mode SET) before
cleanup. "Mode snapshots saved" followed by "Suite stopped" is the expected
diagnostic stop. "2/2 returned" means the mismatch did not reproduce.
If it hangs, shows a boot banner or cannot save, note the last line. Do
not invoke the runner again. Return the card for collection in all cases.

Results: /NURPTEST/MODE014/{U1024,U256}. U256/MODEPAIR.BIN is 21 bytes:
MDP1, first snapshot (8), query status (1), second snapshot (8).
Snapshot: mode, colours, width LE24, height LE24. Status 0 = reply;
1 = cursor fence timeout; 3 = mode query timeout. Ignore snapshot 2 on
timeout. ATTEMPT/RETURN, validated EDL1 and final DONE retain their usual
meanings. No mode-pair file is expected when both games run normally.
