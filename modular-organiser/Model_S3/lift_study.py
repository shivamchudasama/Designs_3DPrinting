"""Strength check for lifting the tower by its handle: the roof, and the 1F shell under it, at a steady 10 kg (100 N).

Run after `cad run s3.py` and `cad run roof.py`:   python lift_study.py <output folder>
Each part is held by its underside hooks (rollers) and pulled upwards. Solid plastic, 20 MPa allowed across the layers.
Faces are found by position, so this stops with an error if the hooks are moved: update the positions then.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "lift_study_out")
OUT.mkdir(parents=True, exist_ok=True)
ROOF, SHELL, KX = "5eb15d5b-fee9-5453-b784-572894f30209", "12327c9e-00e3-57e0-bc86-99b05d3353c1", 82.4
HOOK_X = [12.8, 25.1, 47.7, 71.1, 93.7, 117.1, 139.7, 152.0]


def cad(*a):
    r = subprocess.run(["cad", "model", "solve", *a], capture_output=True, text=True, encoding="utf8", errors="replace")
    return r.stdout + r.stderr


def faces(doc):
    pat = r"^\s+(\S+/f:\S+)\s+([\d.]+) mm\^2\s+at \((-?[\d.]+), (-?[\d.]+), (-?[\d.]+)\)"
    return [(m[0], *map(float, m[1:])) for m in re.findall(pat, cad(doc), re.M)]


def pick(F, test, n, what):
    r = [f[0] for f in F if test(*f[1:])]
    assert len(r) == n, f"{what}: found {len(r)} faces, expected {n}"
    return r


def study(name, doc, size):
    F = faces(doc)
    hooks = pick(F, lambda a, x, y, z: min(abs(x-h) for h in HOOK_X) < .12 and abs(y-15.81) < .12 and abs(z+2.32) < .12, 8, "front hooks")
    hooks += pick(F, lambda a, x, y, z: -3.2 < z < -1.8 and 95 < y < 118 and 36 < abs(x-KX) < 40 and a > 120, 2, "clip frame sides")
    stop = pick(F, lambda a, x, y, z: abs(abs(x-KX)-14) < .3 and abs(y-132.2) < .5 and z < -.5, 2, "stops")[:1]
    if name == "roof":
        loads = [(pick(F, lambda a, x, y, z: min(abs(x-31.4), abs(x-133.4)) < .12 and abs(y-73.3) < .12 and abs(z-2) < .12, 2, "bolt holes"), 100)]
    else:
        edge = lambda x: min(abs(x-(c+s*11)) for c in (36.4, 82.4, 128.4) for s in (-1, 1)) < 1 or min(abs(x-12.4), abs(x-152.4)) < .9
        loads = [(pick(F, lambda a, x, y, z: 48.8 < z < 49.9 and 12 < y < 24 and edge(x), 8, "top pads"), 46),
                 (pick(F, lambda a, x, y, z: 48.8 < z < 49.9 and 115 < y < 130 and abs(abs(x-KX)-38.8) < .6, 2, "latch plates"), 54)]
    js = {"material": {"name": "printed, across layers", "E_MPa": 2000, "nu": .36, "yield_MPa": 20}, "margin": 3,
          "fixtures": [{"faces": hooks, "type": "roller"}, {"faces": stop, "type": "roller"}],
          "loads": [{"faces": f, "type": "force", "vector_N": [0, 0, n]} for f, n in loads], "mesh": {"size_mm": size}}
    p = OUT / f"{name}.json"
    p.write_text(json.dumps(js), encoding="utf8")
    log = cad(doc, "--study", str(p), "--out", str(OUT / name))
    print(f"== {name}")
    print("\n".join(l[:160] for l in log.splitlines() if re.match(r"max |applied|error|.*FAILED", l)))


study("roof", ROOF, 4)
study("shell", SHELL, 5)
