"""Package retained controls without reassembly. Replace only the jit_filename string."""
from hashlib import sha256
from pathlib import Path

root = Path(__file__).resolve().parents[4] / ".build"
src = b"/test/earth-ab-vl1/control/earth.agnb\0"
dst = b"/test/earth-ab-vl1/aligned/earth.agnb\0"
assert len(src) == len(dst)
aligned = (root / "earth-jit-256/aligned/earth.agnb").read_bytes()
assert sha256(aligned).hexdigest() == "13be5a719c649e0852e7148a57cb653da7748752a549e652f07bfe679217292b"
for size, pin in [(512, "7a249977bf997eaed772a822fb1f930f61aec94f10fce6a3b42f54b96b2b15b5"),
                  (256, "c1180afce1b47b91fb6322b95931a32d728290dd460b16628b9ebea3e7492d3f")]:
    folder = root / f"earth-deadlines-sd{size}-r01"
    assert aligned[512:] == (folder / "earth.agnb").read_bytes()[72:]
    data = (folder / "nurples.bin").read_bytes()
    symbols = (folder / "nurples.symbols").read_text().splitlines()
    at, = {int(s.split("$")[1], 16)-0x40000 for s in symbols if s.startswith("jit_filename $")}
    assert sha256(data).hexdigest() == pin and data.count(src) == 1 and data.index(src) == at
    candidate = data.replace(src, dst)
    out = root / "earth-deadlines-aligned-r01" / str(size)
    out.mkdir(parents=True, exist_ok=True)
    with (out / "nurples.bin").open("xb") as f:
        f.write(candidate)
    print(size, sha256(candidate).hexdigest())
