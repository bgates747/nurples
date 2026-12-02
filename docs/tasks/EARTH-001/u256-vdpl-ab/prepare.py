"""Prepare the exact two retained U256 guests for the commissioned runner."""

from hashlib import sha256
import json
from pathlib import Path
import subprocess

PROJECT = Path(__file__).resolve().parents[4]
BENCH = Path("/Agon/mystuff/olimex-bench")
VDPL = PROJECT.parent / "agon-vdplet"
DEPLOY = PROJECT / ".build/olimex/deployments/u256-vdpl-ab-r01"
OUT = DEPLOY / "evidence"
REV = "7ae804f40becc2160416ba7d3f2361bfdcb92269"
APP_SHA = "19074207c7d416899a7c4260bcd0b966214de4d9a84885ad918370030e501284"
APP = VDPL / "build/dev-target/firmware.bin"
JOB = DEPLOY / "job.json"
CONFIG = PROJECT.parent / "agon-extender/agents/bench-025/nurples-pilot-r01/bench.local.json"
OWNER = "019fc0a7-f33a-7160-a663-427af9394e01"
ROOT = "/test/nurples/u256-vdpl-ab-r01"
ASSET_ROOT = "/test/earth-ab-vl1/control"
PHASES = ("stage", "install-mainboard", "run-direct", "run-changed", "restore-mainboard", "handback")
RUNNER = (str(BENCH / ".venv/bin/python"), str(BENCH / "scripts/olimex_bench.py"))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def write(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, indent=2)
        stream.write("\n")


def need(condition, message):
    if not condition:
        raise RuntimeError(message)


def pin(path, expected=None):
    data = path.read_bytes()
    checksum = sha256(data).hexdigest()
    need(expected is None or checksum == expected, f"Pin changed: {path}")
    return {"path": str(path), "bytes": len(data), "sha256": checksum}


def revision():
    return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=BENCH, text=True).strip()


def guard_command(job):
    selected = job["firmware"]["mainboard"]["candidate_app"]
    need(selected == {"path": str(APP), "bytes": 1_170_176, "sha256": APP_SHA}, "Wrong shared image")
    return [str(VDPL / ".venv/bin/python"), str(VDPL / "tools/check_dev_target.py"),
            "--pinned-manifest", str(DEPLOY / "fixture-vdpl-manifest.json"),
            "--job-app-sha256", selected["sha256"], "--app", selected["path"]]


def preflight(packet_hash):
    need(revision() == REV and digest(JOB) == packet_hash, "Runner or packet changed")
    job = read(JOB)
    subprocess.run(guard_command(job), check=True)
    argv = [*RUNNER, "--job", str(JOB), "--sha256", packet_hash, "--config", str(CONFIG)]
    output = subprocess.check_output([*argv, "preflight"], cwd=BENCH, text=True)
    need(output.splitlines() == list(PHASES), f"Unexpected phases: {output!r}")
    return argv


def main():
    need(revision() == REV, "Commissioned runner changed")
    manifest = (APP.parent / "manifest.json").read_bytes()
    standard_path = BENCH / "docs/olimex-firmware-standard.json"
    standard = read(standard_path)
    release = standard["vdp"]
    firmware_dir = (standard_path.parent / release["retained_assets"]).resolve()
    candidate = pin(APP, APP_SHA)
    restore = pin(firmware_dir / release["asset"], release["sha256"])
    table = pin(firmware_dir / "partitions.bin")
    retained = PROJECT / ".build"
    artifacts = [
        ("direct", retained / "earth-deadlines-sd256-r01/nurples.bin",
         "c1180afce1b47b91fb6322b95931a32d728290dd460b16628b9ebea3e7492d3f"),
        ("changed", retained / "earth-frame-delta-r01/u256/nurples.bin",
         "5732bc76f0f15be7c56b9228382acb580222886af1651801e094bf04f615d76d"),
    ]
    baseline = read(PROJECT / "docs/tasks/EARTH-001/olimex-align-vdplet.json")
    asset_manifest = baseline["fixtures"][0]["inputs"]
    assets = {}
    for item in asset_manifest:
        path = item["sd_path"]
        need(path.startswith(ASSET_ROOT + "/"), "Wrong retained asset directory")
        info = item["source"]
        assets[path] = {k: info[k] for k in ("bytes", "sha256")}
    need(len(assets) == 5, "Unexpected retained asset set")
    inputs = []
    for arm, source, expected in artifacts:
        data = source.read_bytes()
        need(sha256(data).hexdigest() == expected, f"Guest pin differs: {arm}")
        need(all(path.encode() + b"\x00" in data for path in assets), f"Guest asset paths differ: {arm}")
        inputs.append((arm, data, expected))
    preserve = dict(baseline["preserve"])
    listener = standard["listener"]
    preserve[listener["sd_path"]] = listener["sha256"]
    job = dict(schema=3, transfer="uart", namespace="nurples-u256-vdpl-ab-r01",
               firmware={"mainboard": {"method": "agon-flash", "candidate_app": candidate,
                                        "restore_app": restore, "partition_table": table}},
               preserve=preserve, fixtures=[])
    DEPLOY.mkdir(exist_ok=False)
    (DEPLOY / "fixture-vdpl-manifest.json").write_bytes(manifest)
    write(DEPLOY / "retained-assets.json", assets)
    for arm, data, expected in inputs:
        target = DEPLOY / "inputs" / arm / "nurples.bin"
        target.parent.mkdir(parents=True)
        target.write_bytes(data)
        cwd = f"{ROOT}/{arm}"
        job["fixtures"].append(dict(id=arm, cwd=cwd, address="040000", sd_program=cwd + "/nurples.bin",
                                    agon=pin(target, expected), seconds=300, success="EARTH AB SAVED",
                                    failure="EARTH AB FAILED", results=[cwd + "/DEADLINE.BIN"]))
    subprocess.run(guard_command(job), check=True)
    write(DEPLOY / "job.template.json", job)
    subprocess.run([*RUNNER, "--job", str(DEPLOY / "job.template.json"), "--write-job", str(JOB),
                    "prepare-job"], cwd=BENCH, check=True)
    packet_hash = digest(JOB)
    preflight(packet_hash)
    write(DEPLOY / "packet.json", {
        "job_sha256": packet_hash, "config_sha256": digest(CONFIG), "runner": REV,
        "manifest_sha256": digest(DEPLOY / "fixture-vdpl-manifest.json"),
        "asset_manifest_sha256": digest(DEPLOY / "retained-assets.json"),
    })
    print(JOB, packet_hash)


if __name__ == "__main__":
    main()
