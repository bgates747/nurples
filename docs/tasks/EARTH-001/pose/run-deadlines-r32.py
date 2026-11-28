"""Run the frozen seven-game Earth matrix on branded R32, using compact FLASH proofs."""
import fcntl
import importlib.util
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("edl_reference", HERE / "run-deadlines-r30.py")
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
r, need, read, record = old.r, old.need, old.read, old.record
from olimex_vdp_ota import FLASH_DIGEST_METHOD, installed

REV = "660d73903d6b332f9c6ea8d8fe5857938b68d49f"
JOB = HERE / "olimex-deadlines-r32-r01.json"
PIN = "b4209645ee8dad793dfc02367412a65cc8841d21ee778bcb103ada03cb237207"
OUT = r.ROOT / ".build/earth-deadlines-r32-r01/bench-01"
OFFBOARD = ["--offboard-stage", str(OUT.parent / "offboard"),
            "d6f7511aa93e8c09ad5ad984f4df7c4042e6a26fad6654858083c7137ce32859",
            "a4f69a64ed96a2f47d60bf70b96c6cd6f0107d33a5726b593d4d8cf57e203dde"]


def image(cfg, kit, selection, receipt=None):
    inv = read(cfg["inventory"])
    pins = read(r.ROOT / ".build/earth-pose-r03/bench-uart-01/r03-production.json")
    need(all(inv["components"][k] == v for k, v in pins.items() if k != "native_vdp_sha256"),
         "Companion or SD pins changed")
    proof = installed(inv, kit["firmware"]["mainboard"], selection, receipt_path=receipt)
    need(proof.get("verification_method") == FLASH_DIGEST_METHOD, "Missing target digest proof")


def reset(cfg, kit, arm):
    with Path(cfg["operation_lock"]).open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        r.custody()
        image(cfg, kit, "candidate", OUT / "install-mainboard/independent-verification.json")
        folder = OUT / ("reset-" + arm)
        folder.mkdir()
        bench = r.bench.Bench(cfg, kit, folder)
        bench.lock = lock
        bench.validate_ports()
        bench.idle()
        before = bench.keyboard()["boot"]
        record(folder / "before.json", {"boot": before})
        r.pulse(bench.reset_config)
        record(folder / "after.json", r.bench.wait_boot(bench.url, before, 60))


def score(arm, folder, raw):
    serial = (folder / "results/vdp-usb.bin").read_bytes()
    need(len(raw) == 45473, "Wrong EDL1 length")
    result = old.compare(arm, raw, old.history(arm))
    result["r32"] = result.pop("r30")  # historical comparator labels its first input
    summary = result["r32"]["all"]
    for pattern, keys in [(rb"Skipped / VBlanks:\s*(\d+)\s*/\s*(\d+)", ("skipped", "vblanks")),
                          (rb"Updates / zero-tick waits:\s*(\d+)\s*/\s*(\d+)", ("updates", "zero_tick"))]:
        need(re.findall(pattern, serial) == [tuple(str(summary[k]).encode() for k in keys)],
             "Serial/report mismatch: " + arm)
    comparison = folder / "comparison.json"
    if comparison.exists():
        need(read(comparison) == result, "Previously scored report differs")
    else:
        record(comparison, result)
    dense = result["r32"]["dense"]
    print(arm, "dense", dense["skipped"], "/", dense["vblanks"],
          "different dense workload rows", len(result["different_dense_updates"]), flush=True)


def witness(fixture, folder):
    receipt = read(folder / "offboard-results.json")
    need(receipt["reports"] == fixture["results"] and receipt["success_line"] == fixture["success"]
         and receipt["post_run_prompt"].lower() == fixture["cwd"].lower() + " *"
         and receipt["collection"] == "pending-physical-collection", "Invalid offboard run witness")


def main():
    collect = len(sys.argv) == 3 and sys.argv[1] == "collect-offboard"
    need(collect or sys.argv[1:] in (["preflight"], ["run"]), "Choose preflight, run or collect-offboard DIR")
    need(Path.cwd().resolve() == r.BENCH.resolve() and
         subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip() == REV, "Unexpected checkout")
    argv = [sys.executable, str(r.RUNNER), "--job", str(JOB), "--sha256", PIN, "--config", str(r.CONFIG), *OFFBOARD]
    subprocess.run([*argv, "preflight"], check=True)
    kit, cfg = read(JOB), read(r.CONFIG)
    need([f["id"] for f in kit["fixtures"]] == list(old.refs), "Fixture order changed")
    for arm in old.refs:
        ref = old.history(arm)
        need(not old.compare(arm, ref, ref)["different_updates"], "Historical self-comparison failed")
    if sys.argv[1] == "preflight":
        return
    if collect:
        # Input is the off-card copy of /test/<namespace> after the seven runs.
        root = Path(sys.argv[2]).resolve(strict=True)
        need(root.name == kit["namespace"], "Wrong report namespace")
        for fixture in kit["fixtures"]:
            arm = fixture["id"]
            folder = OUT / ("run-" + arm)
            old.success(folder)
            witness(fixture, folder)
            source = root / arm / "DEADLINE.BIN"
            need(source.resolve(strict=True) == source, "Unexpected report link")
            raw = source.read_bytes()
            retained = folder / "results/DEADLINE.BIN"
            if retained.exists():
                need(retained.read_bytes() == raw, "Previously collected report differs")
            else:
                with retained.open("xb") as dst:
                    dst.write(raw)
            score(arm, folder, raw)
        return
    r.custody()
    ready = read(OUT / "operator-ready.json")
    need(ready["ready"] and ready["operator_thread"] == r.OWNER and ready["revision"] == REV, "Not ready")
    image(cfg, kit, "restore")
    for phase in r.bench.phases(kit):
        r.custody()
        folder = OUT / phase
        need(not folder.exists(), "Refusing phase replay: " + phase)
        if phase.startswith("run-"):
            reset(cfg, kit, phase[4:])
        subprocess.run([*argv, "--operator", r.OWNER, "--out", str(OUT), phase], check=True)
        old.success(folder)
        if phase in ("install-mainboard", "restore-mainboard"):
            image(cfg, kit, "candidate" if phase.startswith("install") else "restore",
                  folder / "independent-verification.json")
        elif phase.startswith("run-"):
            witness(next(f for f in kit["fixtures"] if f["id"] == phase[4:]), folder)
        elif phase == "handback":
            h = read(folder / "handback.json")
            need(all(h[k] for k in ("working_legacy_cli", "staged_transfer_idle", "serial_handles_free")),
                 "Incomplete handback")
            r.custody()  # Retain the scheduler reservation.


if __name__ == "__main__":
    main()
