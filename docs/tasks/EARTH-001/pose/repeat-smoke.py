"""Second visual observation only; original stage, smoke and score arms stay intact."""
import importlib.util
import subprocess
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("pose03", here / "run-r03.py")
job = importlib.util.module_from_spec(spec)
spec.loader.exec_module(job)
job.job = here / "olimex-smoke-repeat.json"
job.pin = "832efa9a8e8ef092aa0fafb01f8d322299993897467d0101916727a2e35b4355"
job.r.OUT = job.r.ROOT / ".build/earth-pose-r03/visual-02"

if __name__ == "__main__":
    if sys.argv[1:] == ["preflight"]:
        job.main()
    elif sys.argv[1:] == ["observe"]:
        sys.argv[1] = "stage"
        job.main()
        job.joined("stage")
        job.r.custody()
        subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=7", "oryx-linuxlite",
                        "~/.local/bin/oryx-voice-alert 'Purple Nurples' 'Watch the Olimex now. Small ship left, then large ship right.'"],
                       check=True, timeout=45)
        sys.argv[1] = "smoke"
        job.main()
    else:
        raise SystemExit("Expected preflight or observe")
