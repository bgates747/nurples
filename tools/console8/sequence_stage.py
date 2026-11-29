"""Add only the two manual-start same-boot cohorts to the returned C8 card."""
import argparse
import json
import os
import subprocess
from pathlib import Path

from card_stage import BOOT, CARD, MANIFEST, UUID, mount, need, path
from package import ARMS, sha

HERE = Path(__file__).resolve().parent
APPS = {
    "VDPL014.BIN": ("vdp-vdplet-0.1.4-alpha.bin", "1698d5ce5ddb441279feb07198753ce99b242552c0d1245c71a00f67336422b2"),
    "mos/NURPV.bin": ("NURPV.bin", "e07f9eb87d80da37da7002b195d3feaa9d53b86a815173c128c2f68432ee4224"),
    "mos/NURPB.bin": ("NURPB.bin", "583b792b4daa25fc78b5b9c0ce8f97d7a0dff785f1b6c6dcb46a86bb35dd900c"),
}
STOCK = "b807beef35823b13a0a056f11b7464cd1b1c6356dce0e4098b78ebe059ded35f"


def verified(p, digest):
    need(p.is_file(), p)
    raw = p.read_bytes()
    need(sha(raw) == digest, p)
    return raw


def baseline():
    manifest = json.loads(verified(HERE / "manifest.json", MANIFEST))
    for name, pin in manifest.items():
        if name == "NURPTEST/ARMED.TAG":
            need(not path(name).exists(), name)
        else:
            verified(path(name), pin["sha256"])
    old = verified(HERE / "card.sha256", "d39b919a44e5129da09fc2d295938dd12d975583bf3626f4532e972d5695b9d7")
    for line in old.decode("ascii").splitlines():
        digest, name = line.split("  ")
        verified(path(name), digest)
    verified(path("autoexec.txt"), BOOT)
    verified(path("autoexec.bak"), BOOT)
    verified(path("VDP_2.16.0_Bistromathics.bin"), STOCK)
    verified(path("mos/flash.bin"), "480b476703b798cf8d93294cac42d77cad93f7747003b061520b86685c75eb57")
    need(all(not path(n).exists() for n in ("!boot.obey", "autoexec.obey")), "boot precedence changed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("check", "stage", "verify"))
    phase = parser.parse_args().phase
    mount()
    baseline()
    files = {k: verified(HERE / src, digest) for k, (src, digest) in APPS.items()}
    files["NURPTEST/SEQUENCE.TXT"] = (HERE / "sequence-readme.txt").read_text().replace("\n", "\r\n").encode("ascii")
    dirs = []
    tokens = []
    for cohort in ("VDPL014", "STOCK"):
        base = f"NURPTEST/{cohort}"
        dirs.extend([base, *(f"{base}/{a.upper()}" for a in ARMS)])
        tokens.append(f"{base}/ARMED.TAG")
    if phase != "verify":
        for k in (*files, *dirs, *tokens):
            need(not path(k).exists(), f"collision: {k}")
    if phase == "stage":
        for k in dirs:
            path(k).mkdir()
        for k, data in files.items():
            with path(k).open("xb") as f:
                need(f.write(data) == len(data), k)
                f.flush()
                os.fsync(f.fileno())
        subprocess.run(["sync", "-f", CARD], check=True)
        mount()
        for k, data in files.items():
            verified(path(k), sha(data))
        for k in tokens:
            with path(k).open("xb"):
                pass
        subprocess.run(["sync", "-f", CARD], check=True)
    if phase != "check":
        mount()
        baseline()
        for k, data in files.items():
            verified(path(k), sha(data))
        for k in tokens:
            verified(path(k), sha(b""))
            base = path(k).parent
            need({p.name for p in base.iterdir()} == {"ARMED.TAG", *(a.upper() for a in ARMS)}, base)
            for arm in ARMS:
                room = path(str(base.relative_to(CARD)) + "/" + arm.upper())
                need(room.is_dir() and not any(room.iterdir()), room)
    print(json.dumps(dict(phase=phase, uuid=UUID, payloads={k: sha(v) for k, v in files.items()},
                          stock=STOCK, original_suite="verified", autoexec="unchanged", mounted=True)))


if __name__ == "__main__":
    main()
