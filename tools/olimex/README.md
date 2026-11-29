# Nurples managed Olimex inputs

All task silos use the same SD root, `/test/nurples`, and the same receipt
for the designated Olimex card. The bindings live in
[incremental-stage.json](incremental-stage.json), read by `prepare.py`; do not
assign a new card ID per task. For a replacement card, allocate a separate
ID and receipt. Never copy a reuse claim from one card to another.

Author the named schema-3 UART job with its actual programs and **all**
required managed assets under that root. Use stable fixture directories
and fresh report paths, or collect and clear prior reports under the bench
procedure before reusing their names. Keep reports out of the input list.
The shared runner is [/Agon/mystuff/olimex-bench/scripts/olimex_bench.py](/Agon/mystuff/olimex-bench/scripts/olimex_bench.py).
Do not blindly relocate a historical fixture that depends on its working
directory, or modify its frozen packet.

From the project root run
`/Agon/mystuff/olimex-bench/.venv/bin/python tools/olimex/prepare.py JOB DEPLOYMENT`.
This packages pinned inputs in a fresh ignored deployment directory, binds
the production listener and shared receipt, validates the packet offline and
prints its path and digest. It does not provision or stage anything.

For first use, initialize the identity marker and receipt together on the
authorized mounted **Olimex** card, using the generated job and the
[commissioned guide](/Agon/mystuff/olimex-bench/docs/operations/olimex-bench/AUTHORING.md#reuse-fixture-inputs-across-runs).
Never synthesize a receipt. Run ordinary preflight on the generated packet;
review uploads, reuses, renames and **deletions** against the entire root,
not just the current task. Preserve historical reports and evidence.
