"""Commissioned stock VDP runner for the private U256 no-artwork fixture."""
from hashlib import sha256
import fcntl
import json
from pathlib import Path
import re
import subprocess
import sys

PROJECT = Path(__file__).resolve().parents[4]
BENCH = Path("/Agon/mystuff/olimex-bench")
REV = "7ae804f40becc2160416ba7d3f2361bfdcb92269"
CONFIG = PROJECT.parent / "agon-extender/agents/bench-025/nurples-pilot-r01/bench.local.json"
OWNER = "019fc0a7-f33a-7160-a663-427af9394e01"
DEPLOY = PROJECT / ".build/olimex/deployments/earth-stock-no-jit-r01"
OUT = DEPLOY / "evidence"
JOB = DEPLOY / "job.json"
ROOT = "/test/nurples/stock-no-jit-r01"
PHASES = ("stage", "install-mainboard", "run-no-jit", "restore-mainboard", "handback")
RUNNER = (str(BENCH / ".venv/bin/python"), str(BENCH / "scripts/olimex_bench.py"))
STOCK = "02c59b882d5d4289dd373e85020e6554dbe7193a222e60861338d8064a36910f"
GUEST = "0c409c3f70b8db4f8e89377fd6d76e4338bb9986126ffa643781ccc059e4202f"
CONTROL = (PROJECT / ".build/olimex/deployments/u256-vdpl-ab-r01-startup-rebind-r01"
           / "evidence/run-changed/results/DEADLINE.BIN")
CONTROL_SHA = "d2b10b99be1d1ad65c6f0ef0f626e10be0c68563734fd304beef11e37c1146f4"

sys.path[:0] = [str(BENCH / "scripts"), str(PROJECT)]
from olimex_bench import Bench, check_inventory_board  # noqa: E402
from olimex_scheduler_state import lease  # noqa: E402
from olimex_vdp_ota import installed  # noqa: E402
from reset_agon import wait_boot  # noqa: E402
from reset_agon_usb import pulse  # noqa: E402

from nurples_tools.earth_stock_no_jit import score_no_jit  # noqa: E402


def need(condition, message):
    if not condition:
        raise RuntimeError(message)


def read(path):
    return json.loads(path.read_text())


def write(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, indent=2)
        stream.write("\n")


def pin(path, expected=None):
    data = path.read_bytes()
    digest = sha256(data).hexdigest()
    need(expected is None or digest == expected, f"Pin changed: {path}")
    return {"path": str(path), "bytes": len(data), "sha256": digest}


def preflight(expected):
    need(subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=BENCH, text=True).strip() == REV,
         "Commissioned checkout changed")
    pin(CONTROL, CONTROL_SHA)
    pin(JOB, expected)
    cmd = [*RUNNER, "--job", str(JOB), "--sha256", expected, "--config", str(CONFIG)]
    result = subprocess.check_output([*cmd, "preflight"], cwd=BENCH, text=True)
    need(tuple(result.splitlines()) == PHASES, f"Unexpected phases: {result!r}")
    return cmd


def prepare():
    standard_path = BENCH / "docs/olimex-firmware-standard.json"
    standard = read(standard_path)
    release = standard["vdp"]
    restore_dir = (standard_path.parent / release["retained_assets"]).resolve()
    stock_path = PROJECT.parent / "agon-vdplet/.worktrees/sprite-scanout/build/vdpl061/stock/firmware.bin"
    guest = PROJECT / ".build/earth-stock-no-jit-r01/nurples.bin"
    historic = read(PROJECT / "docs/tasks/EARTH-001/olimex-align-vdplet.json")
    assets = {item["sd_path"]: item["source"]["bytes"] for item in historic["fixtures"][0]["inputs"]
              if not item["sd_path"].endswith("/earth.agnb")}
    need(len(assets) == 4 and all(p.encode() + b"\0" in guest.read_bytes() for p in assets),
         "Historical resident asset set does not match guest")
    preserve = {"/autoexec.txt": "91428508c4a8192afb4706057bec28f071b45488294752c70b753bfb73b9f542",
                standard["listener"]["sd_path"]: standard["listener"]["sha256"]}
    job = dict(schema=3, transfer="uart", namespace="nurples-stock-no-jit-r01",
               preserve=preserve, firmware={"mainboard": {
                   "method": "agon-flash", "candidate_app": pin(stock_path, STOCK),
                   "restore_app": pin(restore_dir / release["asset"], release["sha256"]),
                   "partition_table": pin(restore_dir / "partitions.bin")}},
               fixtures=[dict(id="no-jit", cwd=ROOT, address="040000", sd_program=ROOT + "/nurples.bin",
                              agon=pin(guest, GUEST), seconds=300, success="EARTH AB SAVED",
                              failure="EARTH AB FAILED", results=[ROOT + "/DEADLINE.BIN"])])
    DEPLOY.mkdir(parents=True, exist_ok=False)
    template = DEPLOY / "job.template.json"
    write(template, job)
    write(DEPLOY / "retained-assets.json", assets)
    subprocess.run([*RUNNER, "--job", str(template), "--write-job", str(JOB), "prepare-job"],
                   cwd=BENCH, check=True)
    digest = pin(JOB)["sha256"]
    preflight(digest)
    write(DEPLOY / "pins.json", {p.name: pin(p)["sha256"] for p in (JOB, CONFIG, DEPLOY / "retained-assets.json")})
    print(JOB, digest)


def execute():
    pins = read(DEPLOY / "pins.json")
    for p in (CONFIG, JOB, DEPLOY / "retained-assets.json"):
        pin(p, pins[p.name])
    argv = preflight(pins["job.json"])
    ready = read(DEPLOY / "operator-ready.json")
    need(ready["ready"] and ready["revision"] == REV and ready["operator_thread"] == OWNER,
         "Missing operator readiness")
    config = read(CONFIG)
    job = read(JOB)
    state = Path(config["report_lease_state"])
    grant = lease(state, OWNER, require_grant=True)
    spec = dict(job["firmware"]["mainboard"], candidate_slot=None, restore_slot=None)

    def custody():
        need(grant == lease(state, OWNER, require_grant=True), "Bench grant changed")

    def image(selection, name=None):
        inv = read(Path(config["inventory"]))
        need(check_inventory_board(inv, config), "Inventory board differs")
        need(name is not None or inv["ready_claim"] is True, "Missing ready handback before run")
        receipt = None
        if name:
            root = OUT / name
            reused = root / "reused-install.json"
            receipt = (Path(read(reused)["verification_receipt"]) if reused.is_file()
                       else root / "independent-verification.json")
        return installed(inv, spec, selection, receipt_path=receipt)

    def phase(name):
        custody()
        need(not (OUT / name).exists(), f"Refusing to replay {name}")
        subprocess.run([*argv, "--out", str(OUT), "--operator", OWNER, name], cwd=BENCH, check=True)
        proof = read(OUT / name / "complete.json")["proof"]
        need(proof["all_joined"] and proof["actual_returncode"] == 0, f"{name} did not join cleanly")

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

    def retained(bench, folder):
        results = {}
        with bench.uart_listener("assets") as client:
            for path, size in read(DEPLOY / "retained-assets.json").items():
                measured, attributes = client.stat_entry(path)
                need(measured == size and not (attributes & 16), f"Retained asset changed: {path}")
                results[path] = measured
        write(folder / "assets.json", results)

    def reset(bench, folder):
        before = bench.keyboard()
        need(type(before["boot"]) is int, "No pre-reset boot")
        write(folder / "before.json", before)
        pulse(bench.reset_config)
        after = wait_boot(bench.url, before["boot"], 60)
        need(type(after["boot"]) is int and after["boot"] != before["boot"], "No fresh mainboard boot")
        write(folder / "after.json", after)
        return after["boot"]

    OUT.mkdir(exist_ok=False)
    write(OUT / "grant.json", grant)
    write(OUT / "entry-vdp.json", image("restore"))
    with_bench("retained-assets", retained)
    phase("stage")
    need(read(OUT / "stage/startup-stage.json")["sha256"] == job["preserve"]["/autoexec.txt"],
         "Startup witness missing before reset")
    phase("install-mainboard")
    candidate = image("candidate", "install-mainboard")
    boot = with_bench("reset-no-jit", reset)
    cue = subprocess.run(["ssh", "-o", "BatchMode=yes", "oryx-linuxlite",
                          "~/.local/bin/oryx-voice-alert 'Purple Nurples' 'Watch the Olimex now for scanline errors.'"],
                         capture_output=True, text=True, timeout=20, check=False)
    write(OUT / "voice-cue.json", {"returncode": cue.returncode, "stderr": cue.stderr})
    need(cue.returncode == 0, "Spoken cue failed before visual run")
    phase("run-no-jit")
    after = with_bench("post-no-jit", lambda bench, folder: bench.keyboard())
    write(OUT / "post-no-jit/keyboard.json", after)
    need(after["boot"] == boot, "Mainboard rebooted during run")
    folder = OUT / "run-no-jit/results"
    report = folder / "DEADLINE.BIN"
    receipt = read(folder.parent / "sd-collect-01.receipt.json")
    need(receipt["payload_carrier"] == "uart" and receipt["sha256"] == pin(report)["sha256"]
         and receipt["bytes"] == 45_473, "Report transfer receipt differs")
    score = score_no_jit(report.read_bytes(), CONTROL.read_bytes())
    for expr, keys in [(rb"Skipped / VBlanks:\s*(\d+)\s*/\s*(\d+)", ("skipped", "vblanks")),
                       (rb"Updates / zero-tick waits:\s*(\d+)\s*/\s*(\d+)", ("updates", "zero_tick"))]:
        values = tuple(str(score["all"][k]).encode() for k in keys)
        need(re.findall(expr, (folder / "vdp-usb.bin").read_bytes()) == [values], "Serial totals differ")
    write(OUT / "score.json", {"firmware": candidate["sha256"], "boot": boot, **score})
    phase("restore-mainboard")
    image("restore", "restore-mainboard")
    phase("handback")
    returned = read(OUT / "handback/handback.json")
    need(all(returned[k] for k in ("working_legacy_cli", "listener_offline",
                                  "staged_transfer_idle", "serial_handles_free")), "Incomplete handback")
    custody()


if __name__ == "__main__":
    {"prepare": prepare, "run": execute}[sys.argv[1]]()
