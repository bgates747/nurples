"""Oryx, one stock-suite handoff only. Never flash, eject or replace shared files.

Pipe the frozen manifest and overlay as a tar on stdin. No extraction or writes
in check mode. Stage mode appends to the reviewed startup file only after sync.
"""
import argparse
import fcntl
import json
import os
import socket
import stat
import subprocess
import sys
import tarfile
from pathlib import Path

from package import install_line, remove_line, sha

CARD = Path("/run/media/smith/AGONC8")
UUID = "8658-1C23"
MANIFEST = "7fd2543a37a908a184ffe4170ec9844227835d1f14717b1cef0b92e5a235088c"
BOOT = "e2e59d694c6fc644e7485a8ef8a06c0b658a31ca2e65e8338e5bf2ab00ea147b"


def need(condition, message):
    if not condition:
        raise ValueError(str(message))


def mount():
    actual = subprocess.check_output(["findmnt", "-rn", "-M", CARD, "-o", "TARGET,UUID,FSTYPE,LABEL"], text=True)
    need(socket.gethostname() == "oryx-linuxlite" and actual.strip() == f"{CARD} {UUID} vfat AGONC8"
         and CARD.resolve() == CARD and CARD.is_mount(), "unexpected host or mounted volume")


def path(name):
    relative = Path(name)
    need(not relative.is_absolute() and ".." not in relative.parts and relative.parts, name)
    p = CARD / relative
    need(p.resolve() == p, p)
    for entry in (p, *p.parents):
        if entry == CARD:
            break
        if entry.exists():
            need(entry.stat().st_dev == CARD.stat().st_dev, entry)
    return p


def packet():
    entries = {}
    with tarfile.open(fileobj=sys.stdin.buffer, mode="r|") as tar:
        for item in tar:
            if item.isdir():
                continue
            need(item.isreg() and item.name not in entries and item.size <= 1_000_000
                 and len(entries) < 15, "unexpected tar entry")
            entries[item.name] = tar.extractfile(item).read()
    raw = entries.pop("manifest.json")
    need(sha(raw) == MANIFEST, "wrong suite manifest")
    pins = json.loads(raw)
    need(len(pins) == 14 and set(entries) == {"sd/" + k for k in pins}, "wrong suite inventory")
    files = {k: entries["sd/" + k] for k in pins}
    for k, data in files.items():
        need(len(data) == pins[k]["bytes"] and sha(data) == pins[k]["sha256"], k)
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("check", "stage"))
    phase = parser.parse_args().phase
    files = packet()
    files["NURPTEST/README.TXT"] = Path(__file__).with_name("card-readme.txt").read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
    mount()
    for name in ("!boot.obey", "autoexec.obey", "NURPTEST", "mos/NURPTEST.bin"):
        need(not path(name).exists(), f"precedence or collision: {name}")
    for name in ("mos", "mystuff/nurples"):
        need(path(name).is_dir(), name)
    boot = path("autoexec.txt")
    backup = path("autoexec.bak")
    need(boot.is_file() and backup.is_file(), "missing boot file or backup")
    original = boot.read_bytes()
    need(sha(original) == BOOT and backup.read_bytes() == original, "changed startup or backup")
    armed, receipt = install_line(original)
    need(remove_line(armed, receipt) == original, "boot-line round trip failed")
    for k, data in files.items():
        p = path(k)
        need(not p.exists() or (k.startswith("test/") and p.is_file() and p.read_bytes() == data), k)
        for parent in p.parents:
            if parent == CARD:
                break
            need(not parent.exists() or parent.is_dir(), parent)
    result = dict(phase=phase, uuid=UUID, manifest=MANIFEST, payloads=14, readme=True, boot=receipt)
    if phase == "stage":
        # Claim the namespace exclusively; errors leave prior evidence intact.
        path("NURPTEST").mkdir()
        for k, data in files.items():
            p = path(k)
            if k.startswith("test/") and p.is_file():
                need(p.read_bytes() == data, p)
                continue
            p.parent.mkdir(parents=True, exist_ok=True)
            with p.open("xb") as out:
                out.write(data)
        subprocess.run(["sync", "-f", CARD], check=True)
        mount()
        for k, data in files.items():
            need(path(k).read_bytes() == data, f"readback failed: {k}")
        # Append only. Keep the original bytes even if interrupted during arm.
        with boot.open("a+b", buffering=0) as f:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            f.seek(0)
            need(stat.S_ISREG(os.fstat(f.fileno()).st_mode) and f.read() == original
                 and os.path.samestat(os.fstat(f.fileno()), path("autoexec.txt").stat()), "boot file changed")
            need(f.write(armed[len(original):]) == len(armed) - len(original), "short append")
            os.fsync(f.fileno())
        subprocess.run(["sync", "-f", CARD], check=True)
        mount()
        need(boot.read_bytes() == armed and backup.read_bytes() == original, "boot or backup verification failed")
        result.update(synced=True, mounted=True, backup_unchanged=True)
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
