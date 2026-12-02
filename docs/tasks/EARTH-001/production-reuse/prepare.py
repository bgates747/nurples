"""Package the retained Earth control for the commissioned production-only job."""

from hashlib import sha256
import json
from pathlib import Path
import subprocess

PROJECT = Path(__file__).resolve().parents[4]
BENCH = Path("/Agon/mystuff/olimex-bench")
REVISION = "a71fbe7fafb4e6a2a27253e6f59357be86e88b31"
DEPLOY = PROJECT / ".build/olimex/deployments/earth-reuse-r01"
ROOT = "/test/nurples/earth-reuse-r01/control"


def load(path):
    return json.loads(path.read_text())


def main():
    actual = subprocess.check_output(["git", "-C", BENCH, "rev-parse", "HEAD"], text=True).strip()
    if actual != REVISION:
        raise ValueError("Commissioned runner checkout changed; review before rebinding")
    old = load(PROJECT / "docs/tasks/EARTH-001/olimex-align-vdplet.json")
    [arm] = [fixture for fixture in old["fixtures"] if fixture["id"] == "control"]
    arm.update(cwd=ROOT, sd_program=ROOT + "/nurples.bin", results=[ROOT + "/EARTHFR.BIN"])
    arm["agon"] = {
        "path": str(PROJECT / ".build/earth-jit-256/auto-pair/frame-trace/nurples.bin"),
        "bytes": 113131,
        "sha256": "3f0f26d84d804fab21ff17ed94d03a0c5864bbd1ac9f6d3ca34589b91ce84be4",
    }
    files = [("nurples.bin", arm["agon"])]
    for item in arm["inputs"]:
        name = item["sd_path"].removeprefix("/test/earth-ab-vl1/control/")
        item["sd_path"] = f"{ROOT}/{name}"
        files.append((name, item["source"]))
    payloads = []
    for name, spec in files:
        data = Path(spec["path"]).read_bytes()
        if len(data) != spec["bytes"] or sha256(data).hexdigest() != spec["sha256"]:
            raise ValueError(f"Retained fixture pin changed: {name}")
        payloads.append((name, spec, data))
    standard = load(BENCH / "docs/olimex-firmware-standard.json")
    listener = standard["listener"]
    preserve = dict(old["preserve"])
    preserve[listener["sd_path"]] = listener["sha256"]
    job = dict(schema=3, transfer="uart", namespace="nurples-earth-reuse-r01",
               firmware={}, preserve=preserve, fixtures=[arm])
    DEPLOY.mkdir(exist_ok=False)
    for name, spec, data in payloads:
        path = DEPLOY / "inputs" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(data)
        spec["path"] = str(path)
    packet = DEPLOY / "job.json"
    packet.write_text(json.dumps(job, indent=2) + "\n")
    print(packet, sha256(packet.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
