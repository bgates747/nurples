"""Prepare a new Nurples UART packet offline; never initialize a card or receipt."""

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
BUILD = PROJECT / ".build/olimex"
BENCH = Path("/Agon/mystuff/olimex-bench")
REV = "75ee0bdd70d8ea1fd0214d76d268b81b3cfea375"
TEMPLATE = Path(__file__).with_name("incremental-stage.json")


def prepare(source, deployment):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", deployment):
        raise ValueError("Use a fresh lowercase deployment name")
    rev = subprocess.check_output(["git", "-C", BENCH, "rev-parse", "HEAD"], text=True).strip()
    if rev != REV:
        raise ValueError("Review the commissioned runner revision before preparing")
    sys.path.insert(0, str(BENCH / "scripts"))
    import olimex_bench as runner

    job = json.loads(source.read_text())
    if job.get("schema") != 3 or job.get("transfer") != "uart" or not job.get("fixtures"):
        raise ValueError("Expected a named schema-3 UART packet")
    listener = json.loads((BENCH / "docs/olimex-firmware-standard.json").read_text())["listener"]
    job["preserve"][listener["sd_path"]] = listener["sha256"]
    spec = json.loads(TEMPLATE.read_text())["incremental_stage"]
    receipt = Path(spec["receipt"])
    if receipt.resolve() != (BUILD / "receipts" / spec["card_id"] / "nurples.json").resolve():
        raise ValueError("Template receipt does not belong to this project's card directory")
    job["incremental_stage"] = spec
    runner.require_commissioned_policy(job)
    runner.preflight(job)
    out = BUILD / "deployments" / deployment
    out.mkdir(parents=True, exist_ok=False)
    for fixture in job["fixtures"]:
        for sd_path, pin in runner.fixture_inputs(fixture).items():
            data = runner.pinned(pin)
            dest = out / "inputs" / sd_path.removeprefix(spec["root"] + "/")
            dest.parent.mkdir(parents=True, exist_ok=True)
            with dest.open("xb") as stream:
                stream.write(data)
            pin["path"] = str(dest)
    runner.preflight(job)
    receipt.parent.mkdir(parents=True, exist_ok=True)
    packet = out / "job.json"
    packet.write_text(json.dumps(job, indent=2) + "\n")
    print(packet, hashlib.sha256(packet.read_bytes()).hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job", type=Path)
    parser.add_argument("deployment")
    args = parser.parse_args()
    prepare(args.job, args.deployment)
