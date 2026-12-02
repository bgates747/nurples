# MUS-002 — Play one PT3 from AgonDev C

Give a C programmer one small example they can build, hear and understand on
stock Agon firmware: play one Pro Tracker 3 (`.pt3`) module using Pollito’s
agonAMP routines, paced by programmable reload timer 1 (PRT1) at 50 Hz.
It should answer two questions separately: “is my timer firing?” and “am I
calling the player correctly?” It is not a port of Nurples or the standalone
agonAMP player. Owner: Nurples. Approved for implementation and private C8
staging: Smith will run it on stock firmware. Use the actual splash track
as the separate test input on his card only. Leave autoexec and C8 diagnostics
alone; sharing and emulator qualification remain separate gates.

## Proposed package

One `main.c`, one Makefile, a short README, the necessary player sources
and their licence, and only as much assembly glue as the actual C ABI
requires. Target one MOS executable and one very short original or explicitly
redistributable `demo.pt3`. Keep the tune separate: read it once into stable
RAM before enabling the timer. Default to the adjacent demo in the working
directory; no browser, playlist, GUI, game assets or private build dependencies.
If no cleared tune is available, accept a user-supplied known-good PT3 for
private qualification; don't call the package ready to share until there is
a cleared, audible demo. Never distribute the private Nurples tunes.

Use the [agonAMP subset already in Nurples](../../../src/asm/audio/agonAMP)
at `91ef401bcb7f636e7593ad1ba176508344deebb9` as the behavioral reference.
It includes the PT3 decoder, AY-to-VDP output, tables and output helpers.
Use [the Nurples timer](../../../src/asm/prt-loader.inc) and
[foreground service](../../../src/asm/music_clock.inc) as references, not
dependencies. Richard’s report is motivation, not evidence of a regression
in AgonDev, MOS or his emulator.

## Review and acceptance

- MUS-002-01 [ ] Pin one AgonDev toolchain, stock MOS/VDP pair and FAE
  version. Check the upstream library example and AgonDev’s C/link/interrupt
  conventions before choosing glue. Record register preservation, 24-bit
  pointer passing, writable player state and the actual assembler/linker
  route. Prefer an existing supported C binding if one exists. A C program
  that merely shells out to the standalone player does not meet the goal.

- MUS-002-02 [ ] Make the timer independently observable in the **same**
  executable: a timer-only switch bypasses all song loading, decoding and VDP
  audio. C starts PRT1, observes ticks in the foreground and reports ticks
  against elapsed MOS time (about 250 in five seconds, allowing boundary
  quantization). ISR only acknowledges the timer and publishes ticks; no
  printf, filesystem, decoder or VDU calls in interrupt context. Document
  the idle-timer precondition; don't steal another owner's timer.

- MUS-002-03 [ ] Make the normal path visible in a screenful of C: load
  and bound-check the known PT3, initialize agonAMP, then service one player
  tick per elapsed 20 ms in the foreground. Keep tracker advancement and
  the AY update/VDP flush together in the order verified against the library.
  No frame/VBlank coupling, async MOS or VDPlet. Escape silences the voices,
  disables/acknowledges the owned timer, restores the displaced vector and
  returns to MOS. Missing/short input must fail without leaving sound or a
  live ISR; document that the example accepts trusted modules, not arbitrary
  corrupt files.

- MUS-002-04 [ ] Build from a clean directory with a single documented
  command and no Nurples checkout on the recipient’s machine. Record the
  toolchain identity, output size and exact MOS commands. On a pinned stock
  FAE profile run timer-only, play the demo, Escape, and run it again without
  resetting. Check tick progress, an audible recognizable phrase at the
  intended tempo, silence after exit and a working MOS prompt. If the timer
  works but playback doesn't, compare with the known assembly example on the
  same tune and firmware before changing versions. Mark hardware untested
  unless separately approved and observed.

- MUS-002-05 [ ] Prepare the minimal shareable source directory and a
  runbook short enough to paste into a Discord reply. Include attribution,
  tune provenance, expected output and the tested versions. Smith reviews
  before any publication or contact with Richard. No bench reservation or
  modification of the pending display diagnostic.

## C8 build and handoff, 2026-11-28

Freeze: `e9a93003dfb0e532fceb8567c9ef3579eef7c1dd`.
[Example and runbook](../../../examples/pt3demo/README.txt).
Built in a standalone copy with the four unmodified agonAMP inputs and their
license. AgonDev config 1.0, Agon clang 15.0.7 (c76386c0), ez80asm 2.1.
The MOS ADL header and six entry addresses were checked. The C stack grows
down from 0xA0000; the separate writable engine occupies 6,474 bytes above
that boundary. The program does not embed the PT3.

Oryx card AGONC8, UUID 8658-1C23: added only `/mystuff/pt3demo/`.
Executable 16,931 bytes, SHA-256
`67b1171dce417d7548fe15c296e25bb09d9335784d37407085d4a766a4e09b9f`.
`demo.pt3` is the private mus_loadtune file from MUS-001, SHA-256
`0675a93c1964d1801c582ef6ff6b615a6e1b202ee7adf2881e02491074c5d4f2`.
Executable, tune, README and tune-free source.zip synced and verified from
the card. Compiler checkout released. No autoexec or firmware change.
Smith confirmed playback on the stock C8. Copied the four verified handoff
files to Oryx at `/home/smith/Desktop/PT3-demo` and unpacked the source there
for review. No separate result was reported for Escape, timer-only or repeat
launch. FAE qualification and clearance of a redistributable tune remain open.
