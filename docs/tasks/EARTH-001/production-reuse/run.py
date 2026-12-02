"""Run the pinned production-only Earth arm via standard Olimex phases."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess

from nurples_tools.earth_frame_trace import summarize

from prepare import BENCH, DEPLOY, REVISION, load

OWNER = "019fc0a7-f33a-7160-a663-427af9394e01"
JOB = DEPLOY / "job.json"
JOB_HASH = "1f0ca7da636486ae4e3288ffb4861c9592a04455835eb4db4f2a8a11ba3785bd"
CONFIG = Path("/Agon/mystuff/agon-extender/agents/bench-025/nurples-pilot-r01/bench.local.json")
CONFIG_HASH = "f43add80d6d5650cc73b20651d65fb1a78604bd6a00d11fe635ed501bacc6e77"
OUT = DEPLOY / "evidence-r01"
PHASES = ("stage", "run-control", "handback")


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def require(condition, detail):
    if not condition:
        raise RuntimeError(detail)


def save(name, data):
    with (OUT / name).open("x") as stream:
        json.dump(data, stream, indent=2)
        stream.write("\n")


def args_for(phase):
    return [
        str(BENCH / ".venv/bin/python"), str(BENCH / "scripts/olimex_bench.py"),
        "--job", str(JOB), "--sha256", JOB_HASH, "--config", str(CONFIG),
        "--out", str(OUT), "--operator", OWNER, phase,
    ]


def preflight():
    require(digest(JOB) == JOB_HASH and digest(CONFIG) == CONFIG_HASH, "job/config pin changed")
    require(subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=BENCH, text=True).strip()
            == REVISION, "commissioned runner changed")
    require(load(JOB)["firmware"] == {}, "production packet must not change firmware")
    require(subprocess.check_output(args_for("preflight"), cwd=BENCH, text=True).splitlines()
            == list(PHASES), "unexpected phase list")


def firmware():
    config = load(CONFIG)
    require(load(Path(config["report_lease_state"]))["active"] == OWNER, "Olimex slot not held")
    inv = load(Path(config["inventory"]))
    require(inv["ready_claim"] is True and not inv.get("pending_operation"), "unproved baseline")
    standard = load(BENCH / "docs/olimex-firmware-standard.json")
    snapshot = {}
    for role, target in (("native_vdp", standard["vdp"]), ("p4", standard["p4"]["application_pin"]),
                         ("emos", standard["emos"]), ("listener", standard["listener"])):
        item = inv[role]
        receipt = Path(item["verification_receipt"])
        proof = load(receipt)
        require(item["sha256"] == proof["sha256"] == target["sha256"], f"{role} identity differs")
        require(item["bytes"] == proof["bytes"] == target["bytes"], f"{role} extent differs")
        if role != "listener":
            require(item["status"] == "verified-standard" and proof["boot_cli_ready"] is True,
                    f"{role} proof not production ready")
        if role == "native_vdp":
            require(item["slot"] == proof["slot"] and item["slot"] in (0, 1), "VDP slot proof differs")
        snapshot[role] = dict(sha256=item["sha256"], bytes=item["bytes"], slot=item.get("slot"),
                              receipt=str(receipt), receipt_sha256=digest(receipt))
    return snapshot


def run(phase):
    subprocess.run(args_for(phase), cwd=BENCH, check=True)
    proof = load(OUT / phase / "complete.json")["proof"]
    require(proof["actual_returncode"] == 0 and proof["all_joined"], f"{phase} did not join")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=["stage-and-run", "handback"])
    step = parser.parse_args().step
    preflight()
    if step == "stage-and-run":
        OUT.mkdir(exist_ok=False)
        before = firmware()
        save("production-before.json", before)
        run("stage")
        require(firmware() == before, "production receipts changed during stage")
        run("run-control")
        report = OUT / "run-control/results/EARTHFR.BIN"
        transfer = load(OUT / "run-control/sd-collect-01.receipt.json")
        require(transfer["payload_carrier"] == "uart" and transfer["sha256"] == digest(report)
                and transfer["bytes"] == report.stat().st_size, "report transfer proof differs")
        score = summarize(report.read_bytes(), 72)
        require(score["updates"] == 4544 and score["refill"]["updates"] == 895
                and score["refill"]["invalid_or_clipped"] == 0, "Earth workload differs")
        require(firmware() == before, "production receipts changed during fixture")
        save("trace-summary.json", score)
        print(json.dumps(score, indent=2))
    else:
        require((OUT / "trace-summary.json").is_file(), "fixture report not yet validated")
        before = load(OUT / "production-before.json")
        require(firmware() == before, "production identity changed before handback")
        run("handback")
        returned = load(OUT / "handback/handback.json")
        require(returned["working_legacy_cli"] and returned["listener_offline"]
                and returned["staged_transfer_idle"] and returned["serial_handles_free"]
                and returned["production_restores"] == [], "handback witness differs")
        after = firmware()
        require(after == before, "production identity changed during handback")
        save("production-after.json", after)


if __name__ == "__main__":
    main()
