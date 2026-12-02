"""Materialize the pinned fixture build inputs in a new ignored workspace."""

from hashlib import sha256
from pathlib import Path
import shutil
import subprocess
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
RUNNER = Path("/Agon/mystuff/olimex-bench-cleanup")
REVISION = "2cc394ab0b425fe46adef2b8ee608ea7a335e03e"
MAP_HASH = "2166883259c73098f2bf4e0aa5c0b954d64343d05e2c47f9179d60ab4f3d75e9"
CWD = ROOT / ".build/olimex/deployments/bench025-offline-r01"


def main():
    tmx = (ROOT / "level-design/levels/01/level.tmx").read_bytes()
    if sha256(tmx).hexdigest() != MAP_HASH:
        raise ValueError("Earth map pin differs")

    def runner_file(path):
        return subprocess.check_output(
            ["git", "-C", RUNNER, "show", f"{REVISION}:examples/olimex-report/{path}"]
        )

    layer = ElementTree.fromstring(tmx).find("./layer[@name='Tiles']/data")
    cells = [int(token) for token in layer.text.split(",") if token.strip()]
    rows = [cells[y * 16:(y + 1) * 16] for y in range(207, 199, -1)]
    if len(cells) != 4096 or not all(len(row) == 16 and all(0 <= n < 256 for n in row) for row in rows):
        raise ValueError("Earth row layout differs")

    src = CWD / "src"
    CWD.mkdir(parents=False, exist_ok=False)
    src.mkdir()
    for name in ("report_writer.c", "report_writer.h", "mos_write.src"):
        (src / name).write_bytes(runner_file(f"src/{name}"))
    makefile = runner_file("Makefile")
    if not makefile.startswith(b"NAME = OLXRPT\n"):
        raise ValueError("Unexpected report example makefile")
    (CWD / "Makefile").write_bytes(makefile.replace(b"NAME = OLXRPT\n", b"NAME = NTILE\n", 1))
    for name, dest in (("main.c", src), ("validate_report.py", CWD)):
        shutil.copyfile(HERE / name, dest / name)
    row_source = "".join("    {" + ", ".join(map(str, row)) + "},\n" for row in rows)
    (src / "earth_rows.h").write_text(
        "enum { FIRST_ROW = 207, ROWS = 8, COLS = 16 };\n"
        "static const volatile uint8_t tile_gids[ROWS][COLS] = {\n"
        + row_source + "};\n"
    )


if __name__ == "__main__":
    main()
