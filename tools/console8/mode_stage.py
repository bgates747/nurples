"""One additive card handoff for the two-launch C8 mode diagnostic."""
import argparse
import json
import os
import subprocess

from card_stage import CARD, UUID, mount, need, path
from package import sha
from sequence_stage import APPS, HERE, baseline, verified

BASE = "NURPTEST/MODE014"
RUNNER = "8e2e88b4d6f36b1dc0cf734d6bde7e31be2395b74b12f0f7df96f1d5aface40c"


def previous():
    baseline()
    verified(path("VDPL014.BIN"), APPS["VDPL014.BIN"][1])
    sums = verified(HERE / "sameboot.sha256", "9a96f1bd526bb372c243cd419cb6782fe647c0f6baef96104fc04795fda3bf5d")
    for line in sums.decode("ascii").splitlines():
        digest, name = line.split("  ")
        verified(path("NURPTEST/" + name), digest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("check", "stage", "verify"))
    phase = parser.parse_args().phase
    mount()
    previous()
    runner = "mos/NURPMODE.bin"
    payloads = {runner: verified(HERE / "NURPMODE.bin", RUNNER), BASE + "/README.TXT":
                (HERE / "mode-readme.txt").read_text().replace("\n", "\r\n").encode("ascii")}
    if phase != "verify":
        need(not path(BASE).exists() and not path(runner).exists(), "existing diagnostic; do not overwrite")
    if phase == "stage":
        path(BASE).mkdir()
        for arm in ("U1024", "U256"):
            path(f"{BASE}/{arm}").mkdir()
        for k, data in payloads.items():
            with path(k).open("xb") as out:
                need(out.write(data) == len(data), k)
                out.flush()
                os.fsync(out.fileno())
        subprocess.run(["sync", "-f", CARD], check=True)
        mount()
        for k, data in payloads.items():
            verified(path(k), sha(data))
        path(BASE + "/ARMED.TAG").touch(exist_ok=False)
        subprocess.run(["sync", "-f", CARD], check=True)
    if phase != "check":
        mount()
        previous()
        for k, data in payloads.items():
            verified(path(k), sha(data))
        need({p.name for p in path(BASE).iterdir()} == {"U1024", "U256", "ARMED.TAG", "README.TXT"}, BASE)
        verified(path(BASE + "/ARMED.TAG"), sha(b""))
        for arm in ("U1024", "U256"):
            need(not any(path(f"{BASE}/{arm}").iterdir()), arm)
    print(json.dumps(dict(phase=phase, uuid=UUID, runner=RUNNER, previous="verified", mounted=True)))


if __name__ == "__main__":
    main()
