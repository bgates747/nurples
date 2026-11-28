"""One R03-matched direct deadline run. Invoke from the commissioned bench checkout."""
import importlib.util
from pathlib import Path
import re
import subprocess
import sys

here = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("r03", here / "run-r03.py")
suite = importlib.util.module_from_spec(spec)
spec.loader.exec_module(suite)
r = suite.r
from nurples_tools.earth_deadlines import summarize_deadlines

r.OUT = r.ROOT / ".build/earth-deadlines-r01/bench-01"
job = here / "olimex-deadlines-r01.json"
pin = "902794dae2cded398af630020f847ad676d34ea0724b435d73c6f60464b8cfc8"
sd256 = sys.argv[1:] == ["--sd256"]
sd512 = sys.argv[1:] == ["--sd512"]
aligned = sys.argv[1:] == ["--aligned-pair"]
if aligned:
    r.OUT = r.ROOT / ".build/earth-deadlines-aligned-r01/bench-01"
    job = here / "olimex-deadlines-aligned-r01.json"
    pin = "c3895291ff149395e43dab3ef79c19be8acc5c0d533b935553b3e2fd4effad66"
if sd512:
    r.OUT = r.ROOT / ".build/earth-deadlines-sd512-r01/bench-01"
    job = here / "olimex-deadlines-sd512-r01.json"
    pin = "c07d6fb3e8cc64646702070169c086c66cf1df549a168430c45929e565d717a6"
if sd256:
    r.OUT = r.ROOT / ".build/earth-deadlines-sd256-r01/bench-01"
    job = here / "olimex-deadlines-sd256-r01.json"
    pin = "ec44e38d6779a0dba960227ebdfc0e8a20d77565bc269332a1c3f1237493411c"
reference = r.ROOT / ".build/earth-pose-r03/bench-uart-01"
sync = sys.argv[1:] == ["--aligned-sync"]
async_batch = sys.argv[1:] == ["--aligned-async"]
if async_batch:
    sd512 = True
    r.OUT = r.ROOT / ".build/earth-deadlines-async-aligned-r01/bench-01"
    job = here / "olimex-deadlines-async-aligned-r01.json"
    pin = "1ea6407c77bdeac371c087dadc3a492316af3659fe4cf996eb8502ca6f17daf0"
if sync:
    sd512 = True
    r.OUT = r.ROOT / ".build/earth-deadlines-sync-aligned-r01/bench-01"
    job = here / "olimex-deadlines-sync-aligned-r01.json"
    pin = "00f276a22588a698cb4bcc4048779c853b3826c8d00466c22088907c12090ddc"
read, record, need = suite.read, suite.record, suite.need
need(Path.cwd().resolve() == r.BENCH.resolve() and
     subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip() == r.REV, "Checkout changed")
ready = read(r.OUT / "operator-ready.json")
need(ready["ready"] and ready["operator_thread"] == r.OWNER and ready["revision"] == r.REV, "Not ready")
resume = sys.argv[1:] == ["--after-smith-reset"]
need(resume or aligned or sd256 or sd512 or len(sys.argv) == 1, "Unknown argument")
if resume:
    suite.joined("stage")
    need(read(r.OUT / "suite.log.terminal.json")["returncode"] == 1
         and (r.OUT / "reset-direct/before.json").is_file()
         and not (r.OUT / "reset-direct/after.json").exists()
         and not (r.OUT / "run-direct").exists(), "Not the recorded pre-launch reset failure")
phases = ("stage", "run-sd512", "run-sd256", "handback") if aligned else (
    ("run-direct", "handback") if resume else ("stage", "run-direct", "handback"))
for phase in phases:
    if sync and phase == "run-direct":
        phase = "run-sync"
    if async_batch and phase == "run-direct":
        phase = "run-async"
    if aligned:
        sd512, sd256 = phase == "run-sd512", phase == "run-sd256"
    r.custody()
    kit, config = read(job), read(r.CONFIG)
    need(r.production(config, kit) == read(reference / "r03-production.json"), "Control firmware mismatch")
    dest = r.OUT / phase
    need(not dest.exists(), "Refusing replay: " + phase)
    if phase.startswith("run-") and not resume:
        if sd256 or sd512:
            # Use the original verified pulse and readiness predicate. The reset
            # adapter is also the serial port, so capture from pulse release,
            # not by opening a competing handle before reset.
            from unittest.mock import patch
            from time import monotonic
            import json
            import reset_agon
            wait, status = r.bench.wait_boot, reset_agon.status

            def observed_wait(url, boot, timeout):
                port = read(config["reset_config"])["stable_port"]
                folder = r.OUT / ("reset-" + phase[4:])
                with r.bench.open_passive_serial(port, timeout=0) as rx, (folder / "boot.bin").open("xb") as raw, (
                        folder / "boot.jsonl").open("x", buffering=1) as log:
                    def sample(address):
                        try:
                            value = status(address)
                            return value
                        finally:
                            raw.write(rx.read(min(rx.in_waiting, 65536)))
                            print(json.dumps([monotonic(), raw.tell(), locals().get("value")]), file=log)
                    with patch.object(reset_agon, "status", sample):
                        return wait(url, boot, timeout)

            with patch.object(r.bench, "wait_boot", observed_wait):
                r.reset(phase[4:], config, kit)
        else:
            r.reset("direct", config, kit)
    subprocess.run([sys.executable, str(r.RUNNER), "--job", str(job), "--sha256", pin,
                    "--config", str(r.CONFIG), "--out", str(r.OUT), "--operator", r.OWNER, phase], check=True)
    suite.joined(phase)
    if phase.startswith("run-"):
        raw = (dest / "results/DEADLINE.BIN").read_bytes()
        receipt = read(dest / "sd-collect-01.receipt.json")
        need(receipt["bytes"] == len(raw) and receipt["payload_carrier"] == "uart", "Collection mismatch")
        ref_report = (r.ROOT / ".build/earth-deadlines-r01/bench-01/run-direct/results/DEADLINE.BIN"
                      if sd256 or sd512 else reference / "run-native-direct/results/POSE.BIN")
        if aligned:
            ref_report = r.ROOT / f".build/earth-deadlines-{phase[4:]}-r01/bench-01/run-direct/results/DEADLINE.BIN"
        if sync or async_batch:
            ref_report = r.ROOT / ".build/earth-deadlines-aligned-r01/bench-01/run-sd512/results/DEADLINE.BIN"
        sync_report = r.ROOT / ".build/earth-deadlines-sync-aligned-r01/bench-01/run-sync/results/DEADLINE.BIN"
        stats = summarize_deadlines(raw, ref_report.read_bytes(), list_dense_misses=True, sd256=sd256,
                                    sd512=sd512, aligned=aligned or sync or async_batch, sync=sync,
                                    sync_control=sync_report.read_bytes() if async_batch else None)
        serial = (dest / "results/vdp-usb.bin").read_bytes()
        need(re.findall(rb"Skipped / VBlanks:\s*(\d+)\s*/\s*(\d+)", serial) ==
             [tuple(str(stats["all"][k]).encode() for k in ("skipped", "vblanks"))], "Serial mismatch")
        record(dest / "validated.json", stats)
    elif phase == "handback":
        need(read(dest / "handback.json")["working_legacy_cli"], "Handback failed")
