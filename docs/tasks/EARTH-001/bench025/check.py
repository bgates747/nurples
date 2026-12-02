"""Exercise the real C payload and writer with a host FatFS double."""

import json
import os
from pathlib import Path
import subprocess
import sys

from prepare import CWD, RUNNER
from validate_report import REMOTE, TOTALS

TOKEN = "0123456789abcdef"
SENTINEL = f"OLXR1 {TOKEN} TILERPT.BIN"
SUCCESS = "NURPLES TILE PASS"
FAILURE = "NURPLES TILE FAIL:"


def main():
    sys.path.insert(0, str(RUNNER / "scripts"))
    from olimex_cli import report_run_result
    from olimex_reports import validate_report

    evidence = CWD / "host-check"
    evidence.mkdir(exist_ok=False)

    def run(case, argument=TOKEN, expect=0, env=None):
        out = evidence / case
        out.mkdir()
        result = subprocess.run(
            [CWD / "ntile-host", argument], capture_output=True, text=True, cwd=out,
            env=os.environ | (env or {}), timeout=5, check=False,
        )
        assert result.returncode == expect, result
        (out / "serial.txt").write_text(result.stdout)
        return out / "TILERPT.BIN", result.stdout.splitlines()

    def validate(report, witness, token=TOKEN, remote=REMOTE):
        wp = report.parent / "report-run.json"
        wp.write_text(json.dumps(witness))
        payload = subprocess.check_output([
            sys.executable, CWD / "validate_report.py", report, wp, remote, token,
        ], text=True, timeout=5)
        return json.loads(payload)

    report, lines = run("valid")
    assert lines == [TOTALS, f"{SENTINEL} 73 73 saved 0 0", SUCCESS]
    command = f"RUN &040000 {TOKEN}"
    prompt = b"/test/nurples/bench025/direct *"
    transcript = "\r\n".join([command, *lines, ""]).encode("ascii") + prompt
    witness = report_run_result(transcript, command, prompt, SUCCESS.encode(), FAILURE.encode())
    witness.update(token=TOKEN, command=command, prompt=prompt.decode("ascii"))
    generic = validate_report("token-v1", {"token": TOKEN}, witness, REMOTE, report,
                              lambda path: validate(path, witness))
    assert generic["saved"] == "confirmed" and generic["owned"] and generic["accepted"], generic

    good = report.read_bytes()
    for name, payload in (
        ("short.bin", good[:-1]),
        ("stale.bin", good[:6] + b"f" * 16 + good[22:]),
        ("badrow.bin", good[:31] + bytes([good[31] ^ 1]) + good[32:]),
        ("total.bin", good[:-1] + bytes([good[-1] ^ 1])),
    ):
        path = report.with_name(name)
        path.write_bytes(payload)
        assert not validate(path, witness)["accepted"], name
    assert not validate(report, witness | {"output": lines[1:]})["accepted"]
    assert not validate(report, witness | {"command": f"RUN &040001 {TOKEN}"})["accepted"]
    assert not validate(report, witness, remote="/test/nurples/TILERPT.BIN")["accepted"]
    assert not validate(report, witness, token="fedcba9876543210")["accepted"]
    assert validate(report, witness)["accepted"]

    failed, invalid_lines = run("bad-argument", "INVALID", 1)
    assert not failed.exists() and invalid_lines == [f"{FAILURE} invalid attempt argument"]
    for case, env, stage in [("short-write", "MOCK_SHORT", "22 short 0 0"),
                             ("close-failure", "MOCK_CLOSE", "73 close 0 1")]:
        _, output = run(case, expect=1, env={env: "1"})
        assert output == [TOTALS, f"{SENTINEL} 73 {stage}", f"{FAILURE} report I/O"]
    collision = subprocess.run(
        [CWD / "ntile-host", TOKEN], capture_output=True, text=True,
        timeout=5, cwd=report.parent, check=False,
    )
    assert collision.returncode == 1 and report.read_bytes() == good
    assert collision.stdout.splitlines() == [TOTALS, f"{SENTINEL} 73 0 open 8 0", f"{FAILURE} report I/O"]
    print("PASS: runner witness, semantic verdict, token, shape, row/aggregate totals and save failures")


if __name__ == "__main__":
    main()
