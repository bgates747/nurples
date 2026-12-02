"""R03: stage; witnessed smoke; then matched pair. Never replay a phase."""
import argparse
import importlib.util
import subprocess
import sys
from hashlib import sha256
from pathlib import Path

here = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("r02", here / "run-suite-r02.py")
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)
r.OUT = r.ROOT / ".build/earth-pose-r03/bench-uart-01"
r.REV = "4fc1ac7c91379f975b170d6b713c64bc3673e902"
job = here / "olimex-suite-r03.json"
pin = "c86c78c4abc9d65f61cdbca719067cf34348dad87eca93c408e1710027bcd31f"
read, record, need = r.bench_process.read, r.bench_process.record, r.require


def joined(phase):
    proof = read(r.OUT / phase / "complete.json")["proof"]
    need(proof["all_joined"] and proof["actual_returncode"] == 0, "Phase not joined: " + phase)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["preflight", "stage", "smoke", "pair"])
    parser.add_argument("--visual-verdict", help="Smith's observed move and frame change, for pair only")
    args = parser.parse_args()
    need(Path.cwd().resolve() == r.BENCH.resolve() and sha256(job.read_bytes()).hexdigest() == pin
         and subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip() == r.REV,
         "Unexpected packet or checkout")
    argv = [sys.executable, str(r.RUNNER), "--job", str(job), "--sha256", pin, "--config", str(r.CONFIG)]
    subprocess.run([*argv, "preflight"], check=True)
    if args.action == "preflight":
        return
    ready = read(r.OUT / "operator-ready-4fc1ac7c.json")
    need(ready["ready"] and ready["operator_thread"] == r.OWNER and ready["revision"] == r.REV,
         "No operator readiness")
    kit, config = read(job), read(r.CONFIG)
    if args.action == "pair":
        joined("run-smoke")
        need(read(r.OUT / "run-smoke/validated.json")["poses"] == 1 and args.visual_verdict,
             "Both machine proof and Smith's visual confirmation required")
    phases = {"stage": ["stage"], "smoke": ["run-smoke"],
              "pair": ["run-native-direct", "run-native", "handback"]}[args.action]
    for phase in phases:
        folder = r.OUT / phase
        r.custody()
        prod = r.production(config, kit)
        need(not folder.exists(), "Refusing repeat: " + phase)
        if phase == "stage":
            record(r.OUT / "r03-production.json", prod)
        else:
            need(read(r.OUT / "r03-production.json") == prod, "Firmware differs from staging")
        if phase.startswith("run-"):
            joined("stage")
            r.reset(phase[4:], config, kit)
        subprocess.run([*argv, "--out", str(r.OUT), "--operator", r.OWNER, phase], check=True)
        joined(phase)
        if phase == "run-smoke" or phase == "run-native":
            serial = (folder / "results/vdp-usb.bin").read_bytes()
            need(b"build=4e505332" in serial and b"VDPL ERROR" not in serial
                 and b"Native pose token/kind/value" not in serial, "Module identity or dispatch failure")
        if phase == "run-smoke":
            raw = (folder / "results/SMOKE.BIN").read_bytes()
            receipt = read(folder / "sd-collect-01.receipt.json")
            need(raw == bytes([1, 0, 0, 1, 0, 0]) and receipt["bytes"] == 6
                 and receipt["payload_carrier"] == "uart" and b"POSE SMOKE OK" in serial,
                 "Smoke check did not prove one batch and one pose")
            record(folder / "validated.json", {"poses": 1, "batches": 1})
        elif phase.startswith("run-"):
            result = r.validate(folder, phase[4:])
            record(folder / "validated.json", result)
            if phase == "run-native":
                control = read(r.OUT / "run-native-direct/validated.json")["stats"]
                need(control["workload"] == result["stats"]["workload"], "Workload mismatch")
                record(r.OUT / "visual-gate.json", {"smith_observed": args.visual_verdict})
        elif phase == "handback":
            need(read(folder / "handback.json")["working_legacy_cli"], "Handback failed")


if __name__ == "__main__":
    main()
