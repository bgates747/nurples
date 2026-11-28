"""Offboard-only preparation for the frozen Earth R32 packet and one explicit FAT volume."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys

CARD = Path("/run/media/smith/AGONEX")
HERE = Path(__file__).resolve().parent
JOB = "olimex-deadlines-r32-r01.json"
ASSETS = "olimex-align-vdplet.json"
PIN = "b4209645ee8dad793dfc02367412a65cc8841d21ee778bcb103ada03cb237207"
NS = "earth-edl-r32-r01"
FLASH = "/mos/flash.bin"
FLASH_SHA = "480b476703b798cf8d93294cac42d77cad93f7747003b061520b86685c75eb57"
ROOTS = (
    "test/nurples-overlay-r01", "test/nurples-go-immediate", "test/nurples-go-r02",
    "test/nurples-go-r03", "test/nurples-mixed-air-r01", "test/nurples-f40-r01",
    "test/nurples-f40-hw-r01", "test/earth-pose-r02", "test/earth-pose-r03",
    "test/earth-pose-r03-visual2", "test/earth-deadlines-r01", "test/earth-dl-sd256-r01",
    "test/earth-dl-sd512-r01", "test/earth-dl-aligned-r01", "test/earth-dl-sync-a-r01",
    "test/earth-dl-async-a-r01", "extender/install/nurples-set01-r01",
    "extender/install/earth-pose-prod-20261127-r01",
)
OLD_REPORTS = (
    "EARTHAB VDPLET STOCK01 STOCK02 EABBASE EARTHFR SETBFR SETAFR STOCKFR VDPLFR "
    "REP01FR REP02FR REP03FR REP04FR VLR02 SET01A"
).split()


def require(ok, msg):
    if not ok:
        raise RuntimeError(str(msg))


def pin(path):
    require(path.is_file() and not path.is_symlink(), path)
    with path.open("rb") as f:
        return {"bytes": path.stat().st_size, "sha256": hashlib.file_digest(f, "sha256").hexdigest()}


def save(path, data):
    with path.open("x") as f:
        json.dump(data, f, sort_keys=True, indent=2)
        f.write("\n")


def mount():
    actual = subprocess.check_output(["findmnt", "-rn", "-M", str(CARD), "-o", "UUID,FSTYPE,TARGET"], text=True)
    require(actual.strip() == f"746D-53DB vfat {CARD}" and CARD.resolve() == CARD, "Wrong card")


def at(rel):
    key = Path(rel)
    require(not key.is_absolute() and key.parts and ".." not in key.parts, rel)
    p = CARD / key
    require(p.resolve() == p and not p.is_symlink(), p)
    return p


def inventory():
    files, dirs = {}, []

    def visit(p):
        key = p.relative_to(CARD).as_posix()
        require(at(key) == p and p.stat(follow_symlinks=False).st_dev == CARD.stat().st_dev, key)
        mode = p.lstat().st_mode
        if stat.S_ISDIR(mode):
            dirs.append(key)
            for child in sorted(p.iterdir()):
                visit(child)
        else:
            require(stat.S_ISREG(mode), key)
            files[key] = pin(p)

    for key in ROOTS:
        require(at(key).is_dir(), key)
        visit(at(key))
    for arm in ("aligned", "control"):
        for name in OLD_REPORTS:
            p = at(f"test/earth-ab-vl1/{arm}/{name}.BIN")
            if p.exists():
                require(p.is_file(), p)
                visit(p)
    return dict(files=files, dirs=sorted(dirs))


def job():
    p = HERE / JOB
    require(pin(p)["sha256"] == PIN, "Job changed")
    return json.loads(p.read_text())


def stage(verify_only):
    j = job()
    payloads = {f["sd_program"]: f["agon"] for f in j["fixtures"]}
    for role in ("candidate", "restore"):
        payloads[f"/extender/install/{NS}/{role}-vdp.bin"] = j["firmware"]["mainboard"][f"{role}_app"]
    pins = {k: {x: v[x] for x in ("bytes", "sha256")} for k, v in payloads.items()}
    absent = [p for f in j["fixtures"] for p in f["results"]]
    require(len(pins) == 9 and len(absent) == 7, "Unexpected packet")
    preserved = {**j["preserve"], FLASH: FLASH_SHA}
    assets = json.loads((HERE / ASSETS).read_text())
    shared = {a["sd_path"]: a["source"]["sha256"] for f in assets["fixtures"] for a in f["inputs"]}
    for k, digest in {**shared, **preserved}.items():
        require(pin(at(k[1:]))["sha256"] == digest, k)
    require(all(not at(k[1:]).exists() for k in absent), "Stale result")
    if not verify_only:
        require(all(not at(k).exists() for k in ("test/" + NS, "extender/install/" + NS)), "Existing job directory")
        for v in pins.values():
            require(pin(HERE / v["sha256"]) == v, "Source changed")
        for k, v in pins.items():
            p = at(k[1:])
            p.parent.mkdir(parents=True, exist_ok=True)
            with (HERE / v["sha256"]).open("rb") as src, p.open("xb") as dst:
                shutil.copyfileobj(src, dst)
        subprocess.run(["sync", "-f", CARD], check=True)
    for k, v in pins.items():
        require(pin(at(k[1:])) == v, k)
    if not verify_only:
        save(HERE / "manifest.json", dict(job_sha256=PIN, payloads=pins, expected_absent=absent, preserve=j["preserve"]))
        save(HERE / "verification.json", dict(job_sha256=PIN, files_verified=len(pins),
             bytes_verified=sum(v["bytes"] for v in pins.values()), expected_results_absent=absent,
             writes_synced=True, preservation_verified=list(preserved), shared_asset_hashes=shared))
    print("Verified staged files, shared assets, preserved files, empty report slots:",
          len(pins), len(shared), len(preserved), len(absent))


def main():
    op = sys.argv[1]
    if op == "verify-archive":
        directory = Path(sys.argv[2]).resolve(strict=True)
        inv = json.loads((directory / "retired.json").read_text())
        root = directory / "archive"
        for key, v in inv["files"].items():
            p = root / key
            require(p.resolve().is_relative_to(root) and pin(p) == v, key)
        print("Verified archive:", len(inv["files"]), "files,", sum(v["bytes"] for v in inv["files"].values()), "bytes")
        return
    mount()
    if op == "inventory":
        inv = inventory()
        save(HERE / "retired.json", inv)
        print(len(inv["files"]), "files,", len(inv["dirs"]), "directories")
    elif op == "retire":
        # The operator supplies the digest and exact counts only after verifying the Pi archive.
        manifest = HERE / "retired.json"
        require(pin(manifest)["sha256"] == sys.argv[2], "Inventory changed")
        inv = json.loads(manifest.read_text())
        require(len(inv["files"]) == int(sys.argv[3]) and len(inv["dirs"]) == int(sys.argv[4])
                and inventory() == inv, "Card no longer matches the archived inventory")
        for key, expected in inv["files"].items():
            p = at(key)
            require(pin(p) == expected, key)
            p.unlink()  # exact inspected file, recoverable from the verified archive
        for key in sorted(inv["dirs"], key=lambda k: -len(Path(k).parts)):
            p = at(key)
            require(p.is_dir() and not any(p.iterdir()), key)
            p.rmdir()
        subprocess.run(["sync", "-f", CARD], check=True)
    elif op in ("stage", "verify"):
        stage(op == "verify")
    else:
        raise ValueError(op)


if __name__ == "__main__":
    main()
