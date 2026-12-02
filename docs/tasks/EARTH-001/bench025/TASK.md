# BENCH-025-005 — Nurples offline pilot fixture

This small executable traverses eight rows of the real Earth tile map and
saves a token-bound report with independently checked row totals. It exercises
the report lifecycle without loading the full game or its private soundtrack.
It is not a performance benchmark. Live execution is a separate approval.

- BENCH-025-005-A [x] Build and pin the bounded Nurples guest and standalone
  validator. Target build and host report, witness, and negative tests passed.

- BENCH-025-005-B [x] Extender bound production firmware and passed configured
  offline preflight. The exact packet and receipts are below. No bench, SD,
  bench reservation, or historical `POSE.BIN` work.

Inputs: Earth City `level-design/levels/01/level.tmx` at SHA-256
`2166883259c73098f2bf4e0aa5c0b954d64343d05e2c47f9179d60ab4f3d75e9`;
the report writer, ADL write wrapper, and makefile from the offline runner
candidate `2cc394ab0b425fe46adef2b8ee608ea7a335e03e`; the retained AgonDev
15.0.7 eZ80 toolchain.

The guest walks zero-based Tiled rows 207 through 200 (bottom first), left
to right, on each launch. It computes the number of occupied cells, the GID
sum, and the position-weighted GID sum for each row. It then writes the
report outside the traversal. No rendering, UART transfers beyond console
output, gameplay, or firmware changes. No external guest asset files.

The 73-byte `TILERPT.BIN` contains the 23-byte OLXR1 envelope and the 50-byte
NTL1 payload: magic, first row/row count/column count as bytes, then for
each row an occupied-cell byte, a little-endian 16-bit sum, and a
little-endian 16-bit weighted sum (column weights 1 through 16). The final
three bytes contain aggregate occupied cells and little-endian GID sum.
The pinned validator checks the whole payload and the command-correlated
totals. It performs no writes and needs only Python's standard library.

Guest entry: `040000h`. Stable cwd: `/test/nurples/bench025/direct`.
Guest file: `NTILE.BIN`; output: `TILERPT.BIN` in that cwd. Configure
`NURPLES TILE PASS` and failure prefix `NURPLES TILE FAIL:`. The 128-cell
traversal is fixed; the 15-second runner budget allows mirrored output and
the one exclusive create/two writes/close. It is a budget, not a measured
duration. This is an offline artifact under the approved BENCH-025 plan;
it confers no authority to invoke the guest on hardware.

## Offline handoff

Use [arm.json](arm.json) for the pinned fixture entry. Set lifecycle
`project=nurples`, `fixture=bench025`, `mode=token-v1`, and keep the normal
serial verdict and mirrored MOS output. Extender supplies the production
firmware and preserve pins. The disposable sample with token
`0123456789abcdef` is at
`/home/smith/Agon/mystuff/nurples/.build/olimex/deployments/bench025-offline-r01/host-check/valid/`.
Its report SHA-256 is
`4a73a9e96f0a52a7b11bb49fa59b2026efa87ede70ca92be6929c75395140f47`.

Expected command-correlated output (token varies):

```text
NURPLES TILE ROWS 8 CELLS 128 OCCUPIED 79 GID-SUM 5238
OLXR1 0123456789abcdef TILERPT.BIN 73 73 saved 0 0
NURPLES TILE PASS
```

The AgonDev build completed at `040000h`. The host harness ran the real
payload and report-writer C against a FatFS double and passed the runner's
command witness and report validation. It additionally rejected wrong
paths, stale tokens, clipped payloads, incorrect row/aggregate data and
incorrect serial evidence, and checked short writes, failed closes and
exclusive-open collisions. Neither MOS argument delivery nor physical
save/close has been demonstrated by these host checks.

## Configured preflight

Extender’s [review packet](/Agon/mystuff/nurples/.build/olimex/deployments/bench025-offline-r01/extender-pilot/job.json)
has SHA-256 `e2c55dbea8eda9649285021341216e319c498f2676219259789d6e9f5bc9d81b`.
Nurples verified the digest and the exact arm, executable and validator pins.
The [configured preflight](/Agon/mystuff/agon-extender/agents/bench-025/nurples-pilot-r01/preflight.json)
passed on `2cc394ab` and emitted `stage`, `run-direct`, `handback`.
The [host checks](/Agon/mystuff/agon-extender/agents/bench-025/nurples-pilot-r01/host-checks.json)
bind the production v0.4.0 / VDPlet v0.1.4-alpha baseline and verify that
wrong row/aggregate data are rejected even with a confirmed save, while
stale-token and truncated specimens cannot be attributed to the attempt.

This is an offline review packet, not authorization to stage or run. It
has no `incremental_stage` binding, and Nurples’ live receipt is still
unprovisioned. Before a separately approved Olimex run, apply the
[managed input profile](../../../../tools/olimex/README.md) if compatible,
provision only under the approved procedure, and preflight the final packet
again against then-current production receipts. Do not edit the review packet.

## Approved two-run pilot

Smith subsequently authorized the exact pinned review packet, twice under
one reservation, and requested results before any shared runner promotion.
Verified original human message `01a22d94-0e42-7663-90bc-8008b714e686` in
Extender chat `01a13443-f921-72d1-9d3e-d05652c7a750`. This tests reuse of
the already joined stage within this job, not the REMOTE-011 card inventory;
the packet and configuration are unchanged and no live receipt is provisioned.

- BENCH-025-005-C [x] Staged once and ran `run-direct`. Recorded its
  validated report, token, digest, cleanup and publication before the repeat.

- BENCH-025-005-D [x] Ran `attempt-run-direct-01` against the same joined
  stage. Verified the fresh token, matching Earth totals, replacement of
  the stable publication, zero repeated fixture payload, and exact cleanup.

- BENCH-025-005-E [x] Verified joined handback and scheduler-confirmed
  release. Results below for Smith and Extender. No runner promotion.

Operator readiness and configured preflight passed. The FIFO request was
accepted for delivery; no physical operation is allowed before the slot
opens. Use one fresh evidence root,
`/Agon/mystuff/nurples/.build/olimex/deployments/bench025-offline-r01/extender-pilot/evidence-r01`.

### November 30 hardware result

Both attempts passed on unchanged production Extender v0.4.0 and VDPlet
v0.1.4-alpha on app1. The second published to the same `current` path,
replacing the first payload. The first digest and verdict remain in the
evidence even though the overwrite policy retired its payload. Both
attempts independently confirmed 73 bytes saved and closed with no error,
128 cells / 79 occupied / GID sum 5,238, and exact SD report removal.

| Run | Token | `current` target | Fixture upload |
| --- | --- | --- | ---: |
| First | `ea8401fc8d83bd14` | `set-ea8401fc8d83bd14` | 8,949 bytes staged once |
| Repeat | `0bbc7c267c3ef9c5` | `set-0bbc7c267c3ef9c5` | 0 bytes |

The repeat validated against the same stage binding, scheduler lease,
firmware receipts and both boot IDs. There was one joined stage and one
upload receipt. Both 73-byte report downloads used UART; observed host
transfer times were 0.324 s and 0.322 s. Phase wall times (supervisor start
to worker exit) were 4.28 s for stage, 17.05 s and 16.98 s for the two
run/collection phases, and 3.32 s for handback. No separate target workload
clock was sampled.

[First snapshot](/Agon/mystuff/nurples/.build/olimex/deployments/bench025-offline-r01/extender-pilot/evidence-r01/first-publication.json),
[repeat snapshot](/Agon/mystuff/nurples/.build/olimex/deployments/bench025-offline-r01/extender-pilot/evidence-r01/repeat-publication.json),
[handback](/Agon/mystuff/nurples/.build/olimex/deployments/bench025-offline-r01/extender-pilot/evidence-r01/handback/handback.json),
and [check-in delivery](/Agon/mystuff/nurples/.build/olimex/deployments/bench025-offline-r01/extender-pilot/evidence-r01/checkin-delivery.json)
record the evidence. Handback proved MOS and keyboard responsive, listener
offline, staged transfers idle and serial handles free. The scheduler
confirmed release with an empty FIFO. The fixture input remains staged in
the pilot directory; no report remains there. The candidate fallback report
base is `build/olimex/reports/`, which is untracked rather than ignored in
Nurples. Leave that live publication out of Git; review the fallback
location before rollout.
