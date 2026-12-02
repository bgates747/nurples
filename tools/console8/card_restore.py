"""Restore the returned Console8 boot script from Smith's backup after collection."""
import fcntl
import json
import os
import subprocess
import sys
from tempfile import NamedTemporaryFile

from card_stage import BOOT, CARD, MANIFEST, UUID, mount, need, path
from package import remove_line, sha


def main():
    receipt = json.load(sys.stdin)
    need(receipt["phase"] == "stage" and receipt["uuid"] == UUID and receipt["manifest"] == MANIFEST
         and receipt["boot"]["before"] == BOOT and receipt["synced"], "wrong stage receipt")
    mount()
    done = path("NURPTEST/DONE.TAG")
    need(done.is_file() and done.stat().st_size == 0 and not path("NURPTEST/ARMED.TAG").exists(), "not disarmed")
    boot, bak = path("autoexec.txt"), path("autoexec.bak")
    need(boot.is_file() and bak.is_file() and not boot.samefile(bak), "unexpected boot/backup")
    original = bak.read_bytes()
    with boot.open("rb") as old:
        fcntl.flock(old, fcntl.LOCK_EX | fcntl.LOCK_NB)
        need(remove_line(old.read(), receipt["boot"]) == original, "armed file or backup changed")
        # Same-volume rename: do not truncate the boot file during the copy.
        with NamedTemporaryFile(dir=CARD, prefix="NURP-", suffix=".TMP", delete=False) as tmp:
            tmp.write(original)
            tmp.flush()
            os.fsync(tmp.fileno())
        staged = path(os.path.basename(tmp.name))
        mount()
        need(staged.read_bytes() == original == bak.read_bytes()
             and os.path.samestat(os.fstat(old.fileno()), boot.stat())
             and sha(boot.read_bytes()) == receipt["boot"]["armed"], "card changed before restore")
        os.replace(staged, boot)
    subprocess.run(["sync", "-f", CARD], check=True)
    mount()
    need(boot.read_bytes() == bak.read_bytes() == original, "restore readback failed")
    print(json.dumps(dict(uuid=UUID, boot_sha256=sha(original), bytes=len(original),
                          restored_from="autoexec.bak", synced=True, mounted=True)))


if __name__ == "__main__":
    main()
