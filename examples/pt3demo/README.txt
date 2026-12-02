AgonDev C / agonAMP: one PT3 on stock MOS and VDP

At the MOS prompt:
  CD /mystuff/pt3demo
  LOAD pt3demo.bin
  RUN

Escape stops playback, releases PRT1, and silences/resets the five audio
channels. To test just the interrupt, LOAD pt3demo.bin and RUN . timer.
It counts 250 PRT1 ticks (about five seconds), then prints elapsed MOS time
units; the latter depend on the display refresh. No tune or audio is needed.
RUN . filename.pt3 plays another trusted, single-chip PT3 (up to 16 KiB).
PRT1 must be idle; don't run alongside another music player.

Build: unpack source.zip, put AgonDev (agondev-config) and ez80asm on PATH,
then run make. Output: bin/pt3demo.bin. Built with AgonDev config 1.0,
Agon LLVM clang 15.0.7 c76386c0 and ez80asm 2.1. The unmodified assembly
player is Nick J. Date's agonAMP; see lib/LICENSE. The archive has no tune.
The demo.pt3 on Smith's C8 is a private test file; do not redistribute it.

src/main.c loads the file, starts the timer and advances the player in the
foreground. The interrupt only acknowledges PRT1 and increments a counter.
The linker caps the C heap/stack at &A0000. engine.asm is assembled for
&A0000 and copied there before use (the player has writable data). C passes
the song address in a 24-bit stack slot. The wrappers preserve IX and IY.
