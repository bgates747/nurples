# EARTH-001 — Stock VDP without streamed Earth artwork

Smith directed this follow-up after accepting changed-frame sends. Run the
existing unattended U256 direct changed-frame workload on upstream stock
Bistromathics. Leave the commissioned EMOS, P4 and startup files unchanged.

- [ ] Reproduce the accepted changed-frame guest before applying the fixture-only
  change. Skip opening/prefetching the Earth texture, its per-row reads, uploads
  and plots. Keep the streamed section's logical row count and handoff to the
  resident closing strips. Keep viewport scrolling, tiles, actor updates and
  spawns, changed-frame pose sends, music polling and VBlank instrumentation.
- [ ] Pin the guest, stock VDP and production return image with the current
  commissioned runner. Use a fresh report destination, reset the mainboard
  before the timed run, collect and validate EDL1, then restore and check in.
- [ ] Report all and dense (eight or more eligible poses) missed VBlanks and
  their denominators from EDL1. Require zero streamed read/upload events and
  compare the per-update pose workload to the accepted changed-frame replay.
  Record visible sprite/top-line/incoming-row scanout defects on the physical
  display separately, or mark them unobserved. No inference from frame skips.

This is a private measurement fixture, not a change to the shipping game.
The existing textured replay used different VDP firmware; its measured results
are context, not a stock-VDP A/B control.
