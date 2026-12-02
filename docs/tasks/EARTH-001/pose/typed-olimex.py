"""Qualify corrected private VDPL-063 images using standard Olimex phases."""

import argparse
from contextlib import contextmanager
import fcntl
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys

PROJECT = Path("/home/smith/Agon/mystuff/nurples")
BENCH = Path("/Agon/mystuff/olimex-bench")
VDPL = Path("/Agon/mystuff/agon-vdplet")
DEPLOY = PROJECT / ".build/olimex/deployments/typed-pose-registry-r03"
CONFIG = Path("/Agon/mystuff/agon-extender/agents/upstream-002/operator-r01/bench.local.json")
CONFIG_SHA = "f43add80d6d5650cc73b20651d65fb1a78604bd6a00d11fe635ed501bacc6e77"
REV = "7ae804f40becc2160416ba7d3f2361bfdcb92269"
OWNER = "019fc0a7-f33a-7160-a663-427af9394e01"
ROOT = VDPL / "build/vdpl063"
STANDARD = BENCH / "docs/olimex-firmware-standard.json"
SCORERS = VDPL / "docs/tasks/VDPL-063"
RUNNER = (str(BENCH / ".venv/bin/python"), str(BENCH / "scripts/olimex_bench.py"))
STARTUP = "91428508c4a8192afb4706057bec28f071b45488294752c70b753bfb73b9f542"
IMAGES = {
    "witness": "e514dfef66a997d1b093c91526b619d39c7d14c46ad67f32d1acadf46bbfa7e5",
    "scored": "d5caf87731cb950ed0b8c45a87bd1409849e6db38931503b0dd51963d25c673e",
}
TOOLS = {
    "verify_witness.py": "9478abc0177e44dfe9dc01c6571391a9fb788384a376d665c3556fa42343c709",
    "score_earth.py": "618a309b34153c81ed45ca5f63cb583c5046eb9df9a6cd11825fe2d4e3304377",
}
GUESTS = {
    "smoke-typed": (ROOT/"pose-smoke/nurples.bin",
                    "53c1b03dfa89683806756eb107415f3d79244ecd5934ce39b1e3445d9acf161e"),
    "smoke-vdu": (PROJECT/".build/earth-pose-r03/smoke/nurples.bin",
                  "55470d250f5df2108306f2d06655333a5c24550ee9dd77d0d3f3fb625c95bb56"),
    "typed": (ROOT/"pose-ab/nurples.bin", "f42ecf733c1632f1452b91e15c28fb42cadf96744c4fe7139edc5084595085b5"),
    "vdu": (PROJECT/".build/earth-pose-r03/native/nurples.bin",
            "8498c7c247221df91df743e530c897845052b3533fcd60af63a1e02ba21a0d68"),
}
ARMS = {
    "witness": ("smoke-typed", "smoke-vdu", "trace-vdu", "trace-typed"),
    "scored": ("vdu-ab", "typed-ab", "typed-ba", "vdu-ba"),
}
PACKETS = {
    "witness": "149a621993cc3082966e50ac173b90937b802ea93ec971026b3979ae6c927aac",
    "scored": "e3354072d89d88c809d5b402ba2f63aa5aea00bd7e7a756eb603ba34f5387f04",
}
ASSET_PIN = "4625df158872c115b36afab7206906d5dee3341c0f44a0f2d1c8fb59c5f7cde7"
sys.path[:0] = [str(BENCH / "scripts"), str(PROJECT), str(SCORERS)]
from olimex_bench import Bench, check_inventory_board  # noqa: E402
from olimex_scheduler_state import lease  # noqa: E402
from olimex_vdp_ota import installed  # noqa: E402
from reset_agon import wait_boot  # noqa: E402
from reset_agon_usb import pulse  # noqa: E402
from score_earth import measure  # noqa: E402
from verify_witness import compare  # noqa: E402


def need(ok, detail):
    if not ok:
        raise RuntimeError(detail)


def read(path):
    return json.loads(path.read_text())


def save(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, indent=2)
        stream.write("\n")


def pin(path, expected=None):
    data = path.read_bytes()
    digest = sha256(data).hexdigest()
    need(expected is None or digest == expected, f"Pin differs: {path.name}")
    return {"path": str(path), "bytes": len(data), "sha256": digest}


def host_check():
    need(subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=BENCH, text=True).strip() == REV,
         "Commissioned runner changed")
    pin(CONFIG, CONFIG_SHA)
    for name, expected in TOOLS.items():
        pin(SCORERS / name, expected)


def firmware(kind):
    path = ROOT / f"registry-r03/{kind}/firmware-src/.pio/build/esp32dev/firmware.bin"
    return pin(path, IMAGES[kind])


def guest_key(arm):
    return arm if arm.startswith("smoke-") else ("typed" if "typed" in arm else "vdu")


def phases(kind):
    return ["stage", "install-mainboard", *(f"run-{arm}" for arm in ARMS[kind]),
            "restore-mainboard", "handback"]


def preflight(kind):
    folder = DEPLOY / kind
    job_path = folder / "job.json"
    job = read(job_path)
    checksum = read(folder / "pin.json")["job_sha256"]
    need(checksum == PACKETS[kind], "Frozen job checksum differs")
    pin(job_path, checksum)
    spec = job["firmware"]["mainboard"]
    need(spec["candidate_app"] == firmware(kind), "Wrong private image")
    need(list(f["id"] for f in job["fixtures"]) == list(ARMS[kind]), "Wrong arm order")
    for f in job["fixtures"]:
        pin(Path(f["agon"]["path"]), GUESTS[guest_key(f["id"])][1])
    need(job["preserve"]["/autoexec.txt"] == STARTUP, "Startup pin changed")
    argv = [*RUNNER, "--job", str(job_path), "--sha256", checksum, "--config", str(CONFIG)]
    output = subprocess.check_output([*argv, "preflight"], cwd=BENCH, text=True)
    need(output.splitlines() == phases(kind), f"Unexpected phases: {output}")
    print(kind, checksum, output.strip().replace("\n", " / "), flush=True)
    return job, argv


def prepare():
    standard = read(STANDARD)
    prod = standard["vdp"]
    dist = (STANDARD.parent / prod["retained_assets"]).resolve()
    restore = pin(dist / prod["asset"], prod["sha256"])
    table = pin(dist / "partitions.bin", "148b959cbff1c38aa8e1d5c0ba9d612c54997b945e56a63f41223eef650653a1")
    assets = {}
    for item in read(ROOT / "pose-shared-assets.json")["assets"]:
        pin(Path(item["source"]["path"]), item["source"]["sha256"])
        assets[item["sd_path"]] = item["source"]["bytes"]
    need(len(assets) == 5, "Missing shared assets")
    DEPLOY.mkdir(exist_ok=False)
    save(DEPLOY / "assets.json", assets)
    inputs = DEPLOY / "inputs"
    for key, (source, expected) in GUESTS.items():
        pin(source, expected)
        data = source.read_bytes()
        need(all(p.encode() + b"\x00" in data for p in assets), "Retained absolute assets differ")
        dst = inputs / key / "nurples.bin"
        dst.parent.mkdir(parents=True)
        dst.write_bytes(data)
        pin(dst, expected)

    for kind, arms in ARMS.items():
        folder = DEPLOY / kind
        folder.mkdir()
        name = f"nurples-typed-r03-{kind}"
        entries = []
        for arm in arms:
            cwd = f"/test/nurples/typed-r03/{kind}/{arm}"
            key = guest_key(arm)
            smoke = key.startswith("smoke")
            entries.append(dict(id=arm, cwd=cwd, address="040000", sd_program=cwd + "/nurples.bin",
                                agon=pin(inputs / key / "nurples.bin", GUESTS[key][1]),
                                seconds=300, success="POSE SMOKE OK" if smoke else "EARTH AB SAVED",
                                failure="POSE SMOKE FAILED" if smoke else "EARTH AB FAILED",
                                results=[cwd + ("/SMOKE.BIN" if smoke else "/POSE.BIN")]))
        job = dict(schema=3, transfer="uart", namespace=name, fixtures=entries,
                   preserve={"/autoexec.txt": STARTUP, "/emos/sdserve.bin": standard["listener"]["sha256"]},
                   firmware={"mainboard": dict(method="agon-flash", candidate_app=firmware(kind),
                                               restore_app=restore, partition_table=table)})
        src, dst = folder / "job.template.json", folder / "job.json"
        save(src, job)
        subprocess.run([*RUNNER, "--job", str(src), "--write-job", str(dst), "prepare-job"],
                       cwd=BENCH, check=True)
        save(folder / "pin.json", {"job_sha256": pin(dst)["sha256"]})
        preflight(kind)


def validate_report(folder, arm):
    smoke = arm.startswith("smoke-")
    results = folder / "results"
    path = results / ("SMOKE.BIN" if smoke else "POSE.BIN")
    receipt = read(folder / "sd-collect-01.receipt.json")
    need(receipt["payload_carrier"] == "uart" and receipt["sha256"] == pin(path)["sha256"]
         and receipt["bytes"] == (6 if smoke else 27_297), f"{arm}: report receipt differs")
    return validate_payload(path, results / "vdp-usb.bin", arm)


def validate_payload(path, serial, arm):
    smoke = arm.startswith("smoke-")
    capture = serial.read_bytes()
    build = b"4e505339" if "typed" in arm else b"4e505332"
    need(b"build=" + build in capture and b"VDPL ERROR" not in capture, f"{arm}: native invocation failed")
    if smoke:
        need(path.read_bytes() == b"\x01\0\0\x01\0\0", f"{arm}: smoke counts differ")
        return dict(poses=1, submissions=1)
    score = measure(path)
    totals = [(rb"Skipped / VBlanks:\s*(\d+)\s*/\s*(\d+)", score["whole"]["skipped"], score["whole"]["vblanks"]),
              (rb"Updates / zero-tick waits:\s*(\d+)\s*/\s*(\d+)", score["whole"]["updates"], 0)]
    for pattern, a, b in totals:
        need(re.findall(pattern, capture) == [(str(a).encode(), str(b).encode())],
             f"{arm}: serial totals differ from EPS1")
    need(score["dense"]["updates"] == 636 and score["whole"]["updates"] == 4544
         and score["poses"] == 22754 and score["submissions"] == 3769, f"{arm}: R03 workload differs")
    return score


def run_kind(kind, job, argv, grant, boots):
    cfg = read(CONFIG)
    state = Path(cfg["report_lease_state"])
    out = DEPLOY / kind / "evidence"
    spec = dict(job["firmware"]["mainboard"], candidate_slot=None, restore_slot=None)

    def custody():
        need(lease(state, OWNER, require_grant=True) == grant, "Olimex grant changed")

    def image(selection, phase=None):
        i = read(Path(cfg["inventory"]))
        need(check_inventory_board(i, cfg), "Firmware inventory board differs")
        if phase is None:
            need(i.get("ready_claim") is True, "A verified production handback is required")
        proof = out / phase / "independent-verification.json" if phase else None
        return installed(i, spec, selection, receipt_path=proof)

    def phase(name):
        custody()
        need(not (out / name).exists(), f"Refusing to replay {name}")
        if name not in ("restore-mainboard", "handback"):
            firmware(kind)
        subprocess.run([*argv, "--out", str(out), "--operator", OWNER, name], check=True, cwd=BENCH)
        proof = read(out / name / "complete.json")["proof"]
        need(proof["all_joined"] and proof["actual_returncode"] == 0, f"Unjoined phase: {name}")

    @contextmanager
    def bench_operation(label):
        with Path(cfg["operation_lock"]).open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            custody()
            folder = out / label
            folder.mkdir()
            bench = Bench(cfg, job, folder)
            bench.lock = lock
            bench.validate_ports()
            bench.idle()
            yield bench, folder

    production = image("restore")
    out.mkdir(exist_ok=False)
    save(out / "grant.json", grant)
    save(out / "entry-vdp.json", production)
    with bench_operation("retained-assets") as (bench, folder):
        with bench.uart_listener("assets") as client:
            observed = {}
            for path, expected in read(DEPLOY / "assets.json").items():
                size, attrs = client.stat_entry(path)
                need(size == expected and not attrs & 16, f"Retained asset changed: {path}")
                observed[path] = size
        save(folder / "assets.json", observed)
    phase("stage")
    need(read(out / "stage/startup-stage.json")["sha256"] == STARTUP, "Startup was not witnessed")
    phase("install-mainboard")
    image("candidate", "install-mainboard")
    scores = {}
    for arm in ARMS[kind]:
        firmware(kind)
        image("candidate", "install-mainboard")
        with bench_operation("reset-" + arm) as (bench, folder):
            previous = bench.keyboard()
            need(type(previous["boot"]) is int, "Missing boot before reset")
            save(folder / "before.json", previous)
            pulse(bench.reset_config)
            after = wait_boot(bench.url, previous["boot"], 60)
            boot = after["boot"]
            need(type(boot) is int and boot != previous["boot"] and boot not in boots,
                 "No distinct fresh boot for arm")
            save(folder / "after.json", after)
            boots.add(boot)
        phase("run-" + arm)
        with bench_operation("post-" + arm) as (bench, folder):
            after = bench.keyboard()
            need(after["boot"] == boot, "Mainboard rebooted during the arm")
            save(folder / "keyboard.json", after)
        scores[arm] = validate_report(out / ("run-" + arm), arm)
        save(out / ("run-" + arm) / "validated.json", scores[arm])
        if arm == "smoke-vdu":
            save(out / "smoke-parity.json", compare(out/"run-smoke-vdu", out/"run-smoke-typed", True))
        if arm == "trace-typed":
            save(out / "earth-parity.json", compare(out/"run-trace-vdu", out/"run-trace-typed", False))
    save(out / "scores.json", scores)
    phase("restore-mainboard")
    image("restore", "restore-mainboard")
    phase("handback")
    h = read(out / "handback/handback.json")
    need(all(h[k] for k in ("working_legacy_cli", "listener_offline",
                            "staged_transfer_idle", "serial_handles_free")), "Incomplete handback")
    custody()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=("prepare", "preflight", "run"))
    action = p.parse_args().action
    host_check()
    if action == "prepare":
        prepare()
        return
    pin(DEPLOY / "assets.json", ASSET_PIN)
    packets = {kind: preflight(kind) for kind in ARMS}
    if action == "run":
        ready = read(DEPLOY / "operator-ready.json")
        need(ready["ready"] and ready["revision"] == REV and ready["operator_thread"] == OWNER,
             "Missing operator readiness")
        grant = lease(Path(read(CONFIG)["report_lease_state"]), OWNER, require_grant=True)
        boots = set()
        for kind, (job, argv) in packets.items():
            run_kind(kind, job, argv, grant, boots)


if __name__ == "__main__":
    main()
