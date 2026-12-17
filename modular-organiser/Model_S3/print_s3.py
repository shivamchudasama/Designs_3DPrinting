"""Every S3 part turned the way it prints, with a weight estimate.  Run: cad run print_s3.py [export]

Check: cad model dfm <id> --process printing --technology fdm --layer-height 0.2
"""
import sys
from pathlib import Path

import build123d as bd
from cad import model

import s3 as o

STL = Path(__file__).resolve().parent / "STL"


def lay(shape, rx=0, ry=0, flip=False):
    p = bd.Rot(rx, ry, 0) * (o.solid(o.mir(shape)) if flip else shape)
    b = p.bounding_box()
    p = bd.Pos(-b.center().X, -b.center().Y, -b.min.Z) * p
    p.label, p.color = shape.label, shape.color
    return p


def grams(p, rho=1.24):
    """PLA estimate: two 0.42 mm walls everywhere, 15 % infill inside."""
    skin = min(p.volume, .84*p.area)
    return (skin + .15*(p.volume - skin))*rho/1000


@model
def print_shell_1f():
    return lay(o.shell_1f().shape, rx=-90)


@model
def print_shell_2f():
    return lay(o.shell_2f().shape, rx=-90)


@model
def print_shell_4f():
    return lay(o.shell_4f().shape, rx=-90)


@model
def print_drawer_1f():
    return lay(o.drawer_1f().shape)


@model
def print_drawer_2f():
    return lay(o.drawer_2f().shape)


@model
def print_drawer_4f():
    return lay(o.drawer_4f().shape)


@model
def print_front_plate_1f():
    return lay(o.front_plate_1f().shape, rx=90)


@model
def print_front_plate_2f():
    return lay(o.front_plate_2f().shape, rx=90)


@model
def print_front_plate_4f():
    return lay(o.front_plate_4f().shape, rx=90)


@model
def print_knob():
    return lay(o.knob().shape, rx=-90)


@model
def print_grip_cap():
    return lay(o.grip_cap().shape, rx=90)


@model
def print_spring_x2():
    return lay(o.spring().shape, rx=90)


@model
def print_rack_x2():
    return lay(o.rack().shape, rx=90)


@model
def print_label():
    return lay(o.label().shape, rx=90)


@model
def print_clip():
    return lay(o.clip().shape)


@model
def print_key_x2():
    return lay(o.key().shape, ry=90)


@model
def print_slide_bar_x2():
    return lay(o.slide_bar().shape, ry=90)


@model
def print_runner_left():
    return lay(o.runner().shape, ry=-90)


@model
def print_runner_right():
    return lay(o.runner().shape, ry=90, flip=True)


ALL = (print_shell_1f, print_shell_2f, print_shell_4f, print_drawer_1f, print_drawer_2f,
       print_drawer_4f, print_front_plate_1f, print_front_plate_2f, print_front_plate_4f, print_knob,
       print_grip_cap, print_spring_x2, print_rack_x2, print_label, print_clip,
       print_key_x2, print_slide_bar_x2, print_runner_left, print_runner_right)

if __name__ == "__main__":
    g = {}
    for m in ALL:
        h = m()
        if "export" in sys.argv:
            STL.mkdir(exist_ok=True)
            h.export(STL / (m.__name__.removeprefix("print_") + ".stl"), tolerance=0.02)
        b = h.shape.bounding_box().size
        g[m.__name__] = grams(h.shape)*(2 if m.__name__.endswith("_x2") else 1)
        print(f"PART {m.__name__:22s} {b.X:6.1f} x {b.Y:6.1f} x {b.Z:6.1f} mm  {g[m.__name__]:6.1f} g  {h.id}")
    shared = sum(v for k, v in g.items() if not k.endswith(("_1f", "_2f", "_4f")))
    for n, want in ((1, 300), (2, 448), (4, 775)):
        own = {k[6:]: round(v) for k, v in g.items() if k.endswith(f"_{n}f")}
        extra = (n - 1)*g["print_key_x2"]
        print(f"WEIGHT {n}F: {sum(own.values()) + shared + extra:.0f} g, maker says {want} g   {own}, shared parts {shared:.0f}")
