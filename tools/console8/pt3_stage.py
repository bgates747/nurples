"""Install one private MUS-002 demo in a new directory on Smith's C8 card."""
import hashlib
import os
from pathlib import Path
import socket
import subprocess
import sys


def main():
    root = Path("/run/media/smith/AGONC8")
    dest = root / "mystuff/pt3demo"
    names = ("pt3demo.bin", "demo.pt3", "README.txt", "source.zip")
    pins = sys.argv[1:]
    if len(pins) != len(names) or pins[1] != "0675a93c1964d1801c582ef6ff6b615a6e1b202ee7adf2881e02491074c5d4f2":
        raise ValueError("incorrect package or splash pin")
    def check_mount():
        mount = subprocess.check_output(["findmnt", "-rn", "-M", root, "-o", "TARGET,UUID,FSTYPE,LABEL"], text=True).strip()
        if (socket.gethostname() != "oryx-linuxlite" or mount != f"{root} 8658-1C23 vfat AGONC8"
                or not root.is_mount() or dest.resolve() != dest
                or dest.parent.stat().st_dev != root.stat().st_dev):
            raise ValueError("unexpected destination")
    check_mount()
    data = [Path(name).read_bytes() for name in names]
    if [hashlib.sha256(item).hexdigest() for item in data] != pins:
        raise ValueError("off-card input mismatch")
    dest.mkdir()  # fresh namespace only
    for name, content in zip(names, data):
        with (dest / name).open("xb") as out:
            out.write(content)
            out.flush()
            os.fsync(out.fileno())
    subprocess.run(["sync", "-f", root], check=True)
    check_mount()
    for name, expected in zip(names, pins):
        if hashlib.sha256((dest / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"card verification failed: {name}")
        print(name, expected)


if __name__ == "__main__":
    main()
