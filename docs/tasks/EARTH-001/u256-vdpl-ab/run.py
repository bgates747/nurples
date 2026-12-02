"""Run the frozen two-arm U256 job with shared-target and reset witnesses."""

import argparse
import fcntl
from pathlib import Path
import re
from shlex import join
import subprocess
import sys

from prepare import (
    BENCH, CONFIG, DEPLOY, JOB, OWNER, OUT, PHASES, PROJECT, REV,
    digest, guard_command, need, preflight, read, write,
)

sys.path[:0] = [str(BENCH / "scripts"), str(PROJECT)]
from olimex_bench import Bench, check_inventory_board  # noqa: E402
from olimex_scheduler_state import lease  # noqa: E402
from olimex_vdp_ota import installed  # noqa: E402
from reset_agon import wait_boot  # noqa: E402
from reset_agon_usb import pulse  # noqa: E402

from nurples_tools.frame_delta import score_delta  # noqa: E402

PACKET = "f7d3c6844adedd0cfa86307327b9fae3b75ddd41f834e13c4c9e4d669ca01612"
CONFIG_HASH = "f43add80d6d5650cc73b20651d65fb1a78604bd6a00d11fe635ed501bacc6e77"


def verify_pin_set():
    pins = read(DEPLOY / "packet.json")
    need(pins == {
        "job_sha256": PACKET, "config_sha256": CONFIG_HASH, "runner": REV,
        "manifest_sha256": "3d7987ccf75aa22f4dd5ed9ed050133360f10c79ab084708416a09b1003d2bbe",
        "asset_manifest_sha256": "68a859cafa3e24e995ed2f6b1df825073c4cb1795c546d3ba38d54c1aa7fc8b5",
    }, "Frozen pin set differs")
    for path, key in [(CONFIG, "config_sha256"),
                      (DEPLOY / "fixture-vdpl-manifest.json", "manifest_sha256"),
                      (DEPLOY / "retained-assets.json", "asset_manifest_sha256")]:
        need(digest(path) == pins[key], f"Frozen input changed: {path}")
    for name, expected in [
        ("frame_delta.py", "66e2a2c18ef999860c5884fa02b1b5c0b29edd46225af2d6058acb835bc6d00e"),
        ("earth_deadlines.py", "1d8d65fb8603bf181ba457351c4f310604b972d91fb06c3c815e25d7e1c8a2c8"),
    ]:
        need(digest(PROJECT / "nurples_tools" / name) == expected, f"Scorer changed: {name}")


def score(raw, serial, baseline=None):
    result = score_delta(raw, "u256", baseline)
    totals = result["all"]
    patterns = [(rb"Skipped / VBlanks:\s*(\d+)\s*/\s*(\d+)", ("skipped", "vblanks")),
                (rb"Updates / zero-tick waits:\s*(\d+)\s*/\s*(\d+)", ("updates", "zero_tick"))]
    for pattern, keys in patterns:
        need(re.findall(pattern, serial) == [tuple(str(totals[k]).encode() for k in keys)],
             "Serial and EDL1 pace totals disagree")
    if baseline is None:
        need(result["frame_selects_omitted"] == 0, "Direct control omitted frame selects")
    return result


def execute(argv, job, config):
    gate = guard_command(job)
    state = Path(config["report_lease_state"])
    grant = lease(state, OWNER, require_grant=True)
    spec = dict(job["firmware"]["mainboard"], candidate_slot=None, restore_slot=None)
    def custody():
        need(lease(state, OWNER, require_grant=True) == grant, "Bench grant changed")

    def inventory():
        inv = read(Path(config["inventory"]))
        need(check_inventory_board(inv, config), "Inventory board binding differs")
        return inv

    def image(selection, phase=None):
        receipt = None
        if phase:
            folder = OUT / phase
            reuse = folder / "reused-install.json"
            receipt = Path(read(reuse)["verification_receipt"]) if reuse.is_file() else (
                folder / "independent-verification.json")
        return installed(inventory(), spec, selection, receipt_path=receipt)

    def phase(name, *, candidate=False):
        custody()
        need(not (OUT / name).exists(), f"Refusing to replay {name}")
        cmd = [*argv, "--out", str(OUT), "--operator", OWNER, name]
        if candidate:
            subprocess.run(["bash", "-c", join(gate) + " && exec " + join(cmd)], cwd=BENCH, check=True)
        else:
            subprocess.run(cmd, cwd=BENCH, check=True)
        proof = read(OUT / name / "complete.json")["proof"]
        need(proof["all_joined"] and proof["actual_returncode"] == 0, f"{name} not joined")

    def with_bench(label, action):
        with Path(config["operation_lock"]).open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            custody()
            folder = OUT / label
            folder.mkdir()
            bench = Bench(config, job, folder)
            bench.lock = lock
            bench.validate_ports()
            bench.idle()
            return action(bench, folder)

    def retained_assets(bench, folder):
        with bench.uart_listener("assets") as client:
            entries = {}
            for path, expected in read(DEPLOY / "retained-assets.json").items():
                size, attributes = client.stat_entry(path)
                need(size == expected["bytes"] and not (attributes & 16), f"Asset changed: {path}")
                entries[path] = {"bytes": size, "historical_sha256": expected["sha256"]}
        write(folder / "assets.json", entries)

    def reset(bench, folder):
        before = bench.keyboard()
        need(type(before["boot"]) is int, "Missing pre-reset boot")
        write(folder / "before.json", before)
        pulse(bench.reset_config)
        after = wait_boot(bench.url, before["boot"], 60)
        need(type(after["boot"]) is int and after["boot"] != before["boot"], "No fresh boot after reset")
        write(folder / "after.json", after)
        return after["boot"]

    def ready_boot(bench, folder):
        state = bench.keyboard()
        write(folder / "keyboard.json", state)
        return state["boot"]

    need(inventory().get("ready_claim") is True, "No verified ready handback before the job")
    production = image("restore")
    OUT.mkdir(exist_ok=False)
    write(OUT / "grant.json", grant)
    write(OUT / "entry-vdp.json", production)
    subprocess.run(gate, check=True)
    with_bench("retained-assets", retained_assets)
    phase(PHASES[0], candidate=True)
    need(read(OUT / "stage/startup-stage.json")["sha256"] == job["preserve"]["/autoexec.txt"],
         "Startup witness missing before reset")
    phase(PHASES[1], candidate=True)
    selection = image("candidate", PHASES[1])
    results = {}
    boot_ids = {}
    raws = {}
    for arm in ("direct", "changed"):
        image("candidate", PHASES[1])
        subprocess.run(gate, check=True)
        boot_ids[arm] = with_bench("reset-" + arm, reset)
        need(len(set(boot_ids.values())) == len(boot_ids), "Measured arms share a boot")
        name = "run-" + arm
        phase(name, candidate=True)
        need(with_bench("post-" + arm, ready_boot) == boot_ids[arm], "Mainboard rebooted during arm")
        folder = OUT / name / "results"
        raw = folder / "DEADLINE.BIN"
        receipt = read(folder.parent / "sd-collect-01.receipt.json")
        need(receipt["payload_carrier"] == "uart" and receipt["sha256"] == digest(raw)
             and receipt["bytes"] == 45_473, "Report transfer receipt differs")
        raws[arm] = raw.read_bytes()
        results[arm] = score(raws[arm], (folder / "vdp-usb.bin").read_bytes(),
                             raws["direct"] if arm == "changed" else None)
        write(folder.parent / "edl1-score.json", results[arm])
    write(OUT / "comparison.json", {"firmware": selection["sha256"], "boot_ids": boot_ids, **results})
    phase("restore-mainboard")
    image("restore", "restore-mainboard")
    phase("handback")
    returned = read(OUT / "handback/handback.json")
    need(all(returned[k] for k in ("working_legacy_cli", "listener_offline",
                                   "staged_transfer_idle", "serial_handles_free")), "Incomplete handback")
    custody()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("preflight", "run"))
    action = parser.parse_args().action
    verify_pin_set()
    argv = preflight(PACKET)
    if action == "run":
        ready = read(DEPLOY / "operator-ready.json")
        need(ready["ready"] and ready["revision"] == REV and ready["operator_thread"] == OWNER,
             "Missing operator readiness")
        execute(argv, read(JOB), read(CONFIG))


if __name__ == "__main__":
    main()
