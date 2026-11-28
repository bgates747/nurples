"""Run the frozen seven-game Earth matrix on branded R32, using compact FLASH proofs."""
import fcntl
import importlib.util
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BENCH = Path.cwd().resolve()
REV = "e3d76324048ad1c348b9c19dd19557e3004c95c3"
if subprocess.check_output(["git", "-C", str(BENCH), "rev-parse", "HEAD"], text=True).strip() != REV:
    raise RuntimeError("Start in the commissioned direct-install runner checkout")
sys.path.insert(0, str(BENCH / "scripts"))
import olimex_bench as current_bench
from olimex_vdp_ota import FLASH_DIGEST_METHOD, installed
from reset_agon import wait_boot
from reset_agon_usb import pulse

spec = importlib.util.spec_from_file_location("edl_reference", HERE / "run-deadlines-r30.py")
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
r, need, read, record = old.r, old.need, old.read, old.record
need(Path(current_bench.__file__).resolve() == BENCH / "scripts/olimex_bench.py", "Wrong bench module")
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
    spec = dict(kit["firmware"]["mainboard"], candidate_slot=None, restore_slot=None)
    if selection == "restore":
        candidate = read(OUT / "install-mainboard/independent-verification.json")
        need(type(candidate["slot"]) is int and candidate["slot"] in (0, 1), "Invalid candidate slot")
        spec["restore_slot"] = 1 - candidate["slot"]
    proof = installed(inv, spec, selection, receipt_path=receipt)
    need(proof.get("verification_method") == FLASH_DIGEST_METHOD, "Missing target digest proof")


def reset(cfg, kit, arm, *, witness_existing=False):
    with Path(cfg["operation_lock"]).open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        r.custody()
        image(cfg, kit, "candidate", OUT / "install-mainboard/independent-verification.json")
        folder = OUT / ("reset-" + arm)
        if witness_existing:
            need(arm == "u1024" and not any((OUT / ("run-" + a)).exists() for a in old.refs),
                 "Only the interrupted first reset may be witnessed")
            terminal = read(OUT / "games-r01.log.terminal.json")
            log = OUT / "games-r01.log"
            need(terminal["returncode"] == 1 and terminal["launch_error"] is None
                 and Path(terminal["log"]) == log and log.read_text().rstrip().endswith(
                     "AttributeError: module 'olimex_bench' has no attribute 'wait_boot'"),
                 "Not the recorded post-pulse failure")
            before = read(folder / "before.json")["boot"]
            installed_boot = read(OUT / "install-mainboard/independent-verification.json")["mos_boot"]
            need(type(before) is int and before == installed_boot and not (folder / "after.json").exists(),
                 "Unexpected first-reset evidence")
            folder = OUT / "witness-reset-u1024-r02"
        folder.mkdir()
        bench = current_bench.Bench(cfg, kit, folder)
        bench.lock = lock
        bench.validate_ports()
        bench.idle()
        if not witness_existing:
            before = bench.keyboard()["boot"]
            record(folder / "before.json", {"boot": before})
            pulse(bench.reset_config)
        after = wait_boot(bench.url, before, 60)
        need(type(after.get("boot")) is int and after["boot"] != before, "Fresh boot not established")
        record(folder / "after.json", after)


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
    need(collect or sys.argv[1:] in (["preflight"], ["install"], ["games"], ["resume-games"]),
         "Choose preflight, install, games, resume-games or collect-offboard DIR")
    argv = [sys.executable, str(BENCH / "scripts/olimex_bench.py"), "--job", str(JOB), "--sha256", PIN,
            "--config", str(r.CONFIG), *OFFBOARD, "--replace-unverified-mainboard"]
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
    ready = read(OUT / "operator-ready-replace-qualified.json")
    need(ready["ready"] and ready["operator_thread"] == r.OWNER and ready["revision"] == REV, "Not ready")
    phases = current_bench.phases(kit)
    need(phases[:2] == ["stage", "install-mainboard"], "Unexpected entry phases")
    if sys.argv[1] in ("games", "resume-games"):
        for phase in phases[:2]:
            old.success(OUT / phase)
        image(cfg, kit, "candidate", OUT / "install-mainboard/independent-verification.json")
    for phase in (phases[:2] if sys.argv[1] == "install" else phases[2:]):
        r.custody()
        folder = OUT / phase
        need(not folder.exists(), "Refusing phase replay: " + phase)
        if phase.startswith("run-"):
            reset(cfg, kit, phase[4:], witness_existing=sys.argv[1] == "resume-games" and phase == "run-u1024")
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
