"""Prepare a private directory on the build host. Never mount or deploy to an SD."""
import hashlib
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / ".build/console8-earth-r01"
ARCHIVE = ROOT / "docs/tasks/EARTH-001/pose/olimex-deadlines-r32-r01.json"
ARCHIVE_SHA = "b4209645ee8dad793dfc02367412a65cc8841d21ee778bcb103ada03cb237207"
ARMS = ("u1024", "u256", "u512", "a512", "a256", "sync")
BASE = ROOT / ".build/earth-pose-r01/pi-stock-r01/direct/sdcard/test/earth-ab-vl1/control"
PINS = {
    "earth.agnb": "abf3e8355be3e90eca77c8dd22606d26626e8f64c6e0204743325c9a2cae35ee",
    "game.agnb": "30edadee99aafb65487657f5eaee6c4b6b4d7bb3bf047b8fd9e5fb677063318f",
    "ui.agnb": "d0024003369c8674a3e7989efa6d45c264ab2a455e6da628b16b2afd9594d41a",
    "voice.agnb": "3ba577d5053ce9ef5579ea6c2807f68a5e4523e8ded06684a4005e82707715fe",
    "fonts/Lat38-VGA8_8x8.font": "23321abb10437db6b8bc8f21907268b46615d409b38975f6a195eb9643065a69",
}
ALIGN_SHA = "13be5a719c649e0852e7148a57cb653da7748752a549e652f07bfe679217292b"
CALLER = b"IFTHERE /NURPTEST/ARMED.TAG THEN MOSLET:NURPTEST"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def checked(path, digest):
    data = path.read_bytes()
    if sha(data) != digest:
        raise ValueError(f"hash mismatch: {path}")
    return data


def install_line(original):
    """Pure transform; receipt kept off-card, not a backup of the boot script."""
    if b"NURPTEST" in original.upper() or any(c < 32 and c not in (9, 10, 13) for c in original):
        raise ValueError("pre-existing runner reference or non-text startup file")
    nl = b"\r\n" if b"\r\n" in original or not original else b"\n" if b"\n" in original else b"\r\n"
    if b"\r" in original and b"\n" not in original:
        nl = b"\r"
    sep = b"" if not original or original.endswith((b"\r", b"\n")) else nl
    updated = original + sep + CALLER + nl
    return updated, {"original_size": len(original), "before": sha(original), "armed": sha(updated)}


def remove_line(current, receipt):
    """Fail closed if Smith changed autoexec after arming it."""
    prefix = current[:receipt["original_size"]]
    if (sha(current) != receipt["armed"] or sha(prefix) != receipt["before"]
            or install_line(prefix)[0] != current):
        raise ValueError("startup file changed; preserve it for review")
    return prefix


def bind_runner_sizes(runner, jobs, files):
    """Specialize the six ADL24 size fields of the known, linked queue table only."""
    old, new = bytearray(), bytearray()
    for n, (arm, job) in enumerate(zip(ARMS, jobs, strict=True), 1):
        path = f"/NURPTEST/{arm.upper()}"
        literal = path.encode() + b"\0"
        if job["id"] != arm or runner.count(literal) != 1:
            raise ValueError(f"unexpected launcher directory: {arm}")
        addr = (0xB0000 + runner.index(literal)).to_bytes(3, "little")
        suffix = (72 if arm.startswith("u") else 512).to_bytes(3, "little") + bytes([ord("0")+n])
        size = len(files[path[1:] + "/nurples.bin"])
        if not 69 <= size <= 0xB0000-0x40000:
            raise ValueError(f"guest outside load region: {arm}")
        old += addr + job["agon"]["bytes"].to_bytes(3, "little") + suffix
        new += addr + size.to_bytes(3, "little") + suffix
    old += bytes(10)  # end-of-queue sentinel, also verified
    new += bytes(10)
    if runner.count(old) != 1:
        raise ValueError("unrecognized linked launcher arm table")
    return runner.replace(old, new, 1)


def prepare(*, frame_delta=False):
    out = ROOT / ".build/earth-frame-delta-r01" if frame_delta else OUT
    pins = json.loads(ARCHIVE.with_name("frame-delta-pins.json").read_text()) if frame_delta else {}
    jobs = json.loads(checked(ARCHIVE, ARCHIVE_SHA))["fixtures"]
    if [j["id"] for j in jobs] != [*ARMS, "async"]:
        raise ValueError("archived suite changed")
    root = "test/earth-ab-vl1/"
    files = {root + "control/" + key: checked(BASE / key, digest) for key, digest in PINS.items()}
    files[root + "aligned/earth.agnb"] = checked(ROOT / ".build/earth-jit-256/aligned/earth.agnb", ALIGN_SHA)
    assets = {("/" + path).encode() for path in files}
    for job in jobs[:-1]:
        arm, pin = job["id"], job["agon"]
        blob = checked(out / arm / "nurples.bin", pins[arm]) if frame_delta else checked(Path(pin["path"]), pin["sha256"])
        if (not frame_delta and len(blob) != pin["bytes"]) or blob[64:69] != b"MOS\0\1":
            raise ValueError(f"wrong application header/size: {arm}")
        refs = set(re.findall(rb"/test/[A-Za-z0-9/_.-]+", blob))
        expected = assets.copy()
        unused = "control" if arm in ("a512", "a256", "sync") else "aligned"
        expected.remove(f"/{root}{unused}/earth.agnb".encode())
        if refs != expected:
            raise ValueError(f"{arm}: unmatched SD paths: {refs ^ expected}")
        files[f"NURPTEST/{arm.upper()}/nurples.bin"] = blob
    runner = checked(OUT / "asm/NURPTEST.bin", "71ee565052e5fa04de0238ed94f3c3c954d17f07832e19d9851007b0d24c43ac")
    if runner[:1] != b"\xc3" or runner[64:69] != b"MOS\0\1" or not 0xb0000 <= int.from_bytes(
            runner[1:4], "little") < 0xb0000 + len(runner):
        raise ValueError("bad MOSlet header or link address")
    files["mos/NURPTEST.bin"] = bind_runner_sizes(runner, jobs[:-1], files)
    files["NURPTEST/ARMED.TAG"] = b""
    if frame_delta:
        out = out / "c8-package-r02"  # keep the mismatched first package as evidence
        out.mkdir(exist_ok=False)
    dest = out / "sd"
    dest.mkdir(exist_ok=False)
    manifest = {}
    for name, data in files.items():
        path = dest / name
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as f:
            f.write(data)
        digest = sha(data)
        checked(path, digest)
        manifest[name] = {"bytes": len(data), "sha256": digest}
    with (out / "manifest.json").open("x") as f:
        json.dump(manifest, f, indent=2, sort_keys=True)
        f.write("\n")
    print(f"{len(files)} files verified; private SD overlay: {dest}")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--frame-delta", action="store_true")
    prepare(frame_delta=parser.parse_args().frame_delta)
