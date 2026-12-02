# EARTH-001 — Stock VDP without streamed Earth artwork

Disabling streamed Earth artwork eliminated missed VBlanks in this stock-VDP
run, but the usual top-of-screen scanline errors persisted during dense enemy
formations. A staggered layout will test whether reducing vertical sprite
overlap helps without changing the enemies' movement.

Smith directed this follow-up after accepting changed-frame sends. Run the
existing unattended U256 direct changed-frame workload on upstream stock
Bistromathics. Leave the commissioned EMOS, P4 and startup files unchanged.

- [x] Reproduce the accepted changed-frame guest before applying the fixture-only
  change. Skip opening/prefetching the Earth texture, its per-row reads, uploads
  and plots. Keep the streamed section's logical row count and handoff to the
  resident closing strips. Keep viewport scrolling, tiles, actor updates and
  spawns, changed-frame pose sends, music polling and VBlank instrumentation.
- [x] Pin the guest, stock VDP and production return image with the current
  commissioned runner. Use a fresh report destination, reset the mainboard
  before the timed run, collect and validate EDL1, then restore and check in.
- [x] Report all and dense (eight or more eligible poses) missed VBlanks and
  their denominators from EDL1. Require zero streamed read/upload events and
  compare the per-update pose workload to the accepted changed-frame replay.
- [x] Record visible sprite/top-line/incoming-row scanout defects on the
  physical display separately. No inference from frame skips.

This is a private measurement fixture, not a change to the shipping game.
The existing textured replay used different VDP firmware; its measured results
are context, not a stock-VDP A/B control.

## Olimex R01 — 2026-12-02

Stock Bistromathics app1 (`02c59b882d5d4289dd373e85020e6554dbe7193a222e60861338d8064a36910f`),
with production EMOS and P4 unchanged. The runner rebooted the mainboard
before the fixture and confirmed the same boot afterward.

- **Frame skips:** 0 / 4,544 VBlanks overall; 0 / 636 in dense updates
  (at least eight eligible poses). Every update reached its wait before its
  VBlank. Serial pace totals and the independent trace agreed.
- **Workload:** zero traced artwork reads and zero SD or upload deadline
  edges. Exact per-update formation pose/send counts matched the textured
  changed-frame replay: 22,754 eligible poses; 2,827 frame selects sent,
  19,927 omitted, and 48,335 total eligible pose sends. No gameplay
  or sprite-density change was needed to achieve the timing result.
- **Scanout:** Smith saw the usual top-of-screen scanline errors during
  dense sprite formations despite the zero-skip timing result. This is a
  visual observation, not a count or a measured per-line sprite limit.

Frozen contract-1 job SHA-256 `5f789b5b4e299bd4ebed47cdb7001aec069a1beb9068d99e2e1291d6219eb7ad`.
Private evidence: `.build/olimex/deployments/earth-stock-no-jit-r01/evidence/`;
`run-no-jit/results/DEADLINE.BIN` SHA-256
`a9155c377abdb8ce75c52762646d568c273357ea03d304710426d632cf8d5892`.
Production VDPlet v0.1.4-alpha was restored and verified on app0. The
scheduler confirmed release after joined handback.

## Follow-up — staggered enemy formations

Smith asked to run the existing `level-design/levels/01/staggered.tmx`
with the regular resident starfield on stock Bistromathics. Use its existing
six-rank admission timing and march length, not a new movement program. The
staggered map has five waves of twelve ships instead of six; all 943 terrain
cells and later maps match the original. Keep the R01 changed-frame sends,
bombing, music and timing fences. Scroll in the normal resident stars from
the first play row onward, with no streamed Earth artwork or closing strips.
No second terrain layer for this run; Smith is considering it for later.

- EARTH-001-POSE-38 [ ] Build the private staggered/starfield variant from the
  pinned R01 fixture and run it once on the same stock VDP, with a fresh
  mainboard reset, spoken cue, report collection and production handback.

- EARTH-001-POSE-39 [ ] Record scroll shudder and top-line artifacts from the
  display separately from all/dense missed VBlanks. R01 is context, not a
  formation-only A/B: it had no incoming starfield rows, and wave counts
  differ. Validate the new report internally instead of requiring R01's
  per-update pose counts.

Staggered map SHA-256 `3c0a1bb154a4ad123d4914de8aa262a5518b3160447a500f08330f390d97ffa4`.
The build reproduced both U256 controls before applying the private
starfield and formation changes. Nine focused host tests passed.
Private guest SHA-256 `3a6a48619374b0bcab8d1e60ca76ad8769be2e7cbf97a0e01fa736d3763dd746`;
contract-1 job SHA-256 `7ed6fe2c9e064773f36829a8ab2ecf2c2c45e28d2454e9d694a29635a59f895e`.
Host preflight passed on runner `7ae804f4`. Evidence will be kept in
`.build/olimex/deployments/earth-stock-staggered-r01/`.
