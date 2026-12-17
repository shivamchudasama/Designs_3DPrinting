"""The S3 tower with two animations, for a GLB only (a STEP or the model's page shows it closed).

drawers  each knob unlocks, the drawers open in their two stages, then close and lock again
explode  the roof and modules unstack (33 mm forward, then up), then every module comes apart in the order it is taken apart.
         Runners and bars move straight sideways to keep the picture compact; the real ones slide off lengthways

Run:  cad run animated.py [export]
"""
import sys
from pathlib import Path

import build123d as bd
from cad import model
from cad.build123d import animation

import s3 as o
from roof import tower_with_roof

MODULES = {4: 0.0, 2: o.top(4) + o.GAP, 1: o.top(4) + o.top(2) + 2*o.GAP}     # height of each module in the tower
FRONT = ("drawer", "bar_left", "bar_right", "front_plate", "label", "spring_left", "spring_right", "knob", "grip_cap", "rack_top", "rack_bottom")
RUNNERS = ("runner_left", "runner_right")


def paths(n, names):
    return [f"tower/module_{n}f/{p}" for p in names]


def turn_knob(a, n, t0, t1, way):
    """way 1 unlocks, -1 locks. The knob and both racks share one curve, so the gear stays in mesh."""
    for p in paths(n, ("knob", "grip_cap")):
        a.rotation(p, axis=(0, 1, 0), by=90*way, about=(o.KX, 0, MODULES[n] + o.ZC), start=t0, end=t1)
    for p, s in zip(paths(n, ("rack_top", "rack_bottom")), (1, -1)):
        a.translation(p, by=(s*way*o.STROKE, 0, 0), start=t0, end=t1)


def move(a, parts, by, t0, t1):
    for p in parts:
        a.translation(p, by=by, start=t0, end=t1)


def drawers(assembly):
    a = animation(assembly, "drawers", duration=14)
    for i, n in enumerate((1, 2, 4)):
        t = .5 + 1.6*i
        turn_knob(a, n, t, t + .8, 1)
        move(a, paths(n, FRONT), (0, -o.TRAVEL_BAR, 0), t + .9, t + 1.9)                # the bar slides in the runner
        move(a, paths(n, FRONT + RUNNERS), (0, -o.TRAVEL_RUN, 0), t + 1.9, t + 3.1)     # then the runner in the shell
        t = 8.5 + .5*i
        move(a, paths(n, FRONT + RUNNERS), (0, o.TRAVEL_RUN, 0), t, t + 1.2)
        move(a, paths(n, FRONT), (0, o.TRAVEL_BAR, 0), t + 1.2, t + 2.2)
        turn_knob(a, n, t + 2.4, t + 3.2, -1)


LIFT = 75.0                                           # gap opened between stacked modules
OUT = 215.0                                           # how far the drawer comes out of its shell


def explode(assembly):
    a = animation(assembly, "explode", duration=20)

    def stack(t0, way):                               # forward 33, up, back; reversed on the way home
        for k, parts in ((1, ["tower/module_2f"]), (2, ["tower/module_1f"]), (3, ["roof", "handle", "roof_clip"])):
            steps = [(0, -k*o.SLIDE, 0), (0, 0, k*LIFT), (0, k*o.SLIDE, 0)]
            for i, s in enumerate(steps if way > 0 else [tuple(-v for v in s) for s in steps[::-1]]):
                move(a, parts, s, t0 + .8*i, t0 + .8*(i + 1))

    def parts(t, way):                                # t maps a step's own time to the animation's
        move(a, ["roof_clip"], (0, 0, -30*way), *sorted((t(0), t(.8))))
        for n in MODULES:
            p = lambda *names: paths(n, names)
            go = lambda names, by, s0, s1: move(a, p(*names), tuple(way*v for v in by), *sorted((t(s0), t(s1))))
            keys = range(1, n + 1)
            go([f"key_left_{k}" for k in keys], (-45, 0, 0), 0, .8)
            go([f"key_right_{k}" for k in keys], (45, 0, 0), 0, .8)
            go(["clip"], (0, 0, -30), 0, .8)
            go(FRONT + RUNNERS, (0, -OUT, 0), .8, 2.4)
            go(["front_plate", "label", "spring_left", "spring_right", "knob", "grip_cap"], (0, -55, 0), 2.4, 3.2)
            go(["rack_top", "rack_bottom"], (0, -22, 0), 3.2, 4.0)
            go(["front_plate", "label", "spring_left", "spring_right", "grip_cap"], (0, -45, 0), 3.2, 4.0)
            go(["runner_left"], (-60, 0, 0), 3.2, 4.0)
            go(["runner_right"], (60, 0, 0), 3.2, 4.0)
            go(["front_plate", "label", "grip_cap"], (0, -25, 0), 4.0, 4.8)
            go(["bar_left"], (-28, 0, 0), 4.0, 4.8)
            go(["bar_right"], (28, 0, 0), 4.0, 4.8)
            go(["label"], (0, -15, 0), 4.8, 5.4)
            go(["grip_cap"], (0, -35, 0), 4.8, 5.4)

    for n in MODULES:
        turn_knob(a, n, .3, 1.1, 1)
        turn_knob(a, n, 18.9, 19.7, -1)
    stack(1.2, 1)
    parts(lambda s: 3.7 + s, 1)
    parts(lambda s: 16.4 - s, -1)
    stack(16.45, -1)


@model
def tower_animated():
    t = tower_with_roof().shape
    drawers(t)
    explode(t)
    return t


if __name__ == "__main__":
    h = tower_animated()
    if "export" in sys.argv:
        h.export(Path(__file__).with_name("s3_tower_animated.glb"), tolerance=.05, angle=10)
    print("ANIMATED", h.id)
