"""Replay the seven archived EDL1 games, varying only the mainboard firmware."""
import fcntl
from hashlib import sha256
import importlib.util
from pathlib import Path
import re
from struct import iter_unpack
import subprocess
import sys

here = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("r02", here / "run-suite-r02.py")
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)
from nurples_tools.earth_deadlines import summarize_deadlines
from olimex_vdp_ota import installed

read, record, need = r.bench_process.read, r.bench_process.record, r.require
rev = "4fc1ac7c91379f975b170d6b713c64bc3673e902"
job = here / "olimex-deadlines-r30set-r01.json"
pin = "b9bd3321e09893dfeaaba0397ede56ab8449bf1a2d3ca871f772c172ecd92ccc"
out = r.ROOT / ".build/earth-deadlines-r30set-r01/bench-01"
refs = {
    "u1024": ("r01", "direct", "ea23dfbf7ee2eacd044e608c2e1b5b0eb889be2265b5420e4e813bff5e798418"),
    "u256": ("sd256-r01", "direct", "ef9f7976420d690b091cc3726ada7af2f539e98c04e4a6abbdef98d1e7b254f8"),
    "u512": ("sd512-r01", "direct", "1d0275b1c0c6d0ac9dee13036f1c0b7614f799bfd4e8ac11367f169ced0e4ac2"),
    "a512": ("aligned-r01", "sd512", "f41d125aa192996808a346d21043ec23c2feb0a15f6ae4bf79287a4e27db3b6c"),
    "a256": ("aligned-r01", "sd256", "6eb74a1edcca1d6559bf6a9ab1b433b22dee18b4b3b67627289b0c9b16d3d66d"),
    "sync": ("sync-aligned-r01", "sync", "dc344ac0f1014bb493e6306ad4b2c0b4c914ef9d9fafeeb44b42ce1d6d0e8d97"),
    "async": ("async-aligned-r01", "async", "c4f1b06168fad8de313825d5b5243f6a84f55e3ce36e050433a0a7ee2cde2de4"),
}


def history(arm):
    build, phase, digest = refs[arm]
    raw = (r.ROOT / f".build/earth-deadlines-{build}/bench-01/run-{phase}/results/DEADLINE.BIN").read_bytes()
    need(sha256(raw).hexdigest() == digest, "Changed historical report: " + arm)
    return raw


def compare(arm, raw, control):
    # The structural checks for async and sync are identical (positive batched send counts).
    opts = dict(sd512=arm in ("u512", "a512", "sync", "async"), sd256=arm in ("u256", "a256"),
                aligned=arm in ("a512", "a256", "sync", "async"), sync=arm in ("sync", "async"))
    now, old = (summarize_deadlines(b, **opts) for b in (raw, control))
    rows = list(zip(iter_unpack("<H8B", raw[33:]), iter_unpack("<H8B", control[33:]), strict=True))
    need(all((x[2] & 1) == (y[2] & 1) for x, y in rows), "Refill cadence changed: " + arm)
    changed = [i for i, (x, y) in enumerate(rows, 1) if x[3:5] != y[3:5]]
    dense = [i for i, (x, y) in enumerate(rows, 1) if max(x[3], y[3]) >= 8 and x[3:5] != y[3:5]]
    return dict(r30=now, production=old, different_updates=changed, different_dense_updates=dense,
                report_sha256=sha256(raw).hexdigest())


def success(folder):
    p = read(folder / "complete.json")["proof"]
    need(p["all_joined"] and p["actual_returncode"] == 0, "Phase did not join: " + str(folder))


def check_image(cfg, kit, selected, receipt=None):
    inv = read(cfg["inventory"])
    pins = read(r.ROOT / ".build/earth-pose-r03/bench-uart-01/r03-production.json")
    need(all(inv["components"][k] == v for k, v in pins.items() if k != "native_vdp_sha256"),
         "Companion or SD pins changed")
    installed(inv, kit["firmware"]["mainboard"], selected, receipt_path=receipt)


def reset(arm, cfg, kit):
    with Path(cfg["operation_lock"]).open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        r.custody()
        check_image(cfg, kit, "candidate", out / "install-mainboard/independent-verification.json")
        folder = out / ("reset-" + arm)
        folder.mkdir()
        target = r.bench.Bench(cfg, kit, folder)
        target.lock = lock
        target.validate_ports()
        target.idle()
        before = target.keyboard()["boot"]
        record(folder / "before.json", {"boot": before})
        r.pulse(target.reset_config)
        record(folder / "after.json", r.bench.wait_boot(target.url, before, 60))


def main():
    need(sys.argv[1:] in (["preflight"], ["run"]), "Choose preflight or run")
    need(Path.cwd().resolve() == r.BENCH.resolve() and
         subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip() == rev, "Unexpected checkout")
    argv = [sys.executable, str(r.RUNNER), "--job", str(job), "--sha256", pin, "--config", str(r.CONFIG)]
    subprocess.run([*argv, "preflight"], check=True)
    kit, cfg = read(job), read(r.CONFIG)
    need([j["id"] for j in kit["fixtures"]] == list(refs), "Fixture list changed")
    check_image(cfg, kit, "restore")
    old_handback = r.ROOT / ".build/earth-deadlines-async-aligned-r01/bench-01/handback"
    success(old_handback)
    need(read(old_handback / "handback.json")["working_legacy_cli"], "Previous slot not at MOS")
    for arm in refs:
        ref = history(arm)
        need(not compare(arm, ref, ref)["different_updates"], "Historical self-comparison failed")
    if sys.argv[1] == "preflight":
        return
    ready = read(out / "operator-ready.json")
    need(ready["ready"] and ready["operator_thread"] == r.OWNER and ready["revision"] == rev, "Not ready")
    for phase in r.bench.phases(kit):
        r.custody()
        folder = out / phase
        need(not folder.exists(), "Refusing phase replay: " + phase)
        if phase.startswith("run-"):
            reset(phase[4:], cfg, kit)
        subprocess.run([*argv, "--operator", r.OWNER, "--out", str(out), phase], check=True)
        success(folder)
        if phase in ("install-mainboard", "restore-mainboard"):
            check_image(cfg, kit, "candidate" if phase.startswith("install") else "restore",
                        folder / "independent-verification.json")
        elif phase.startswith("run-"):
            arm = phase[4:]
            raw = (folder / "results/DEADLINE.BIN").read_bytes()
            serial = (folder / "results/vdp-usb.bin").read_bytes()
            receipt = read(folder / "sd-collect-01.receipt.json")
            need(receipt["payload_carrier"] == "uart" and receipt["bytes"] == len(raw) == 45473, "Report transfer")
            result = compare(arm, raw, history(arm))
            all_rows = result["r30"]["all"]
            for pattern, fields in [(rb"Skipped / VBlanks:\s*(\d+)\s*/\s*(\d+)", ("skipped", "vblanks")),
                                    (rb"Updates / zero-tick waits:\s*(\d+)\s*/\s*(\d+)", ("updates", "zero_tick"))]:
                need(re.findall(pattern, serial) == [tuple(str(all_rows[k]).encode() for k in fields)],
                     "Serial/report mismatch: " + arm)
            record(folder / "comparison.json", result)
            print(arm, "dense", result["r30"]["dense"]["skipped"], "/", result["r30"]["dense"]["vblanks"],
                  "mismatched dense/all workload rows", len(result["different_dense_updates"]),
                  len(result["different_updates"]), flush=True)
        elif phase == "handback":
            h = read(folder / "handback.json")
            need(all(h[k] for k in ("working_legacy_cli", "staged_transfer_idle", "serial_handles_free")),
                 "Handback incomplete")
            r.custody()  # no scheduler check-in


if __name__ == "__main__":
    main()
