"""Gridfinity roof and carrying handle for the S3 tower.

The roof locks onto a module exactly as another module does (same hooks, same clip). Its top is a 3 x 3 Gridfinity
grid; the handle stands in the middle row on three Gridfinity feet, held by two M6 x 40 button-head bolts from below.
Width, grid and handle width follow the maker's pictures; plate thickness, bolt places and grip shape are our own.

z = 0 is the roof's underside, 5 mm above the module below.   Run:  cad run roof.py [export]
"""
import sys

import build123d as bd
from cad import model

import s3 as o
from print_s3 import STL, grams, lay

KX, W = o.KX, o.W
PLATE = 4.0                                           # tray floor
GY = (o.S0 + o.S1)/2                                  # middle of the grid
CELL = 42.0
RIB = [(2.95, 0), (2.25, .7), (2.25, 2.5), (.5, 4.25)]   # half width and height of a grid wall
BOLT_X = 51.0


def wall_profile(c):
    return [(c - w, PLATE - .01 + h) for w, h in RIB] + [(c + w, PLATE - .01 + h) for w, h in RIB[::-1]]


def roof_shape():
    r = bd.extrude(bd.Pos(W/2, GY) * bd.RectangleRounded(W, o.S1 - o.S0, 5), amount=PLATE)
    r = bd.chamfer(r.faces().sort_by(bd.Axis.Z)[0].edges(), 1.2)
    walls = [o.py(wall_profile(KX + k*CELL), o.S0 + 1.5, o.S1 - 1.5) for k in (-1.5, -.5, .5, 1.5)]
    walls += [o.px(wall_profile(GY + k*CELL), 1.5, W - 1.5) for k in (-1.5, -.5, .5, 1.5)]
    r = r.fuse(*walls, *o.under_joint())
    for x in (KX - BOLT_X, KX + BOLT_X):
        r -= bd.Pos(x, GY, 0) * bd.Cylinder(3.3, 40)
    return o.done(r, "roof", o.GREY)


def foot(x):
    """Standard Gridfinity foot for one 42 mm square, standing on the tray floor."""
    sq = lambda h, r, z: bd.Pos(x, GY, PLATE + z) * bd.RectangleRounded(2*h, 2*h, r)
    return bd.loft([sq(17.8, .8, .05), sq(18.5, 1.5, .75)]) + bd.extrude(sq(18.5, 1.5, .74), amount=1.82) + bd.loft([sq(18.5, 1.5, 2.55), sq(20.65, 3.65, 4.7)])


HB, HT, HX, HY = 4.7, 46.0, 62.6, 20.65               # handle body above the tray floor, half width, half depth
G0, G1, GX = 14.5, 35.0, 40.0                         # grip opening: bottom, top, half width


def handle_shape():
    z = lambda v: PLATE + v
    b = bd.extrude(bd.Pos(KX, GY, z(HB)) * bd.RectangleRounded(2*HX, 2*HY, 3.65), amount=.31)
    body = o.rr_y(KX-HX, KX+HX, z(HB), z(HT), .5, GY-HY, GY+HY)
    cut = o.rr_y(KX-HX, KX+HX, z(HB)-20, z(HT), 10, GY-HY-1, GY+HY+1)        # big round shoulders
    body = body & cut
    for side in (-1, 1):                                                     # slope the long top edges for the palm
        y = GY + side*HY
        body -= o.px([(y + side, z(HT)+1), (y - side*8, z(HT)+1), (y - side*7, z(HT)), (y, z(HT)-7), (y + side, z(HT)-8)], KX-HX-1, KX+HX+1)
    mid = (z(G0) + z(G1))/2
    h = (G1 - G0)/2
    slot = o.rr_y(KX-GX, KX+GX, mid-h, mid+h, h-.1, GY-HY-1, GY+HY+1)
    body -= slot
    for side in (-1, 1):                                                     # flared mouths so fingers roll in
        a = o.plane_y(GY + side*(HY - 9)) * bd.Pos(KX, mid) * bd.RectangleRounded(2*GX, 2*h, h-.1)
        c = o.plane_y(GY + side*(HY + .01)) * bd.Pos(KX, mid) * bd.RectangleRounded(2*GX+9, 2*h+9, h+4.4)
        body -= bd.loft([a, c], ruled=True)
    hnd = (body & o.box(0, W, GY-HY, GY+HY, 0, 100)).fuse(*[foot(KX + k*CELL) for k in (-1, 0, 1)])
    for x in (KX - BOLT_X, KX + BOLT_X):
        hnd -= bd.Pos(x, GY, PLATE) * bd.Cylinder(2.6, 37.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))   # pilot for M6
    return o.done(hnd, "handle", o.BLACK)


@model
def roof():
    return roof_shape()


@model
def handle():
    return handle_shape()


@model
def print_roof():
    return lay(roof().shape, rx=-90)                  # stands on its back edge, like the shells


@model
def print_handle():
    return lay(handle().shape, rx=90)                 # lies on its side


@model
def tower_with_roof():
    parts = [bd.Pos(0, 0, 0) * o.tower().shape]
    z = sum(o.top(n) + o.GAP for n in (4, 2, 1))
    for p, name, col in ((roof().shape, "roof", o.GREY), (handle().shape, "handle", o.BLACK), (o.clip().shape, "roof_clip", o.ORANGE)):
        q = bd.Pos(0, 0, z) * p
        q.label, q.color = name, col
        parts.append(q)
    return bd.Compound(children=parts, label="tower_with_roof")


def checks():
    from check_s3 import at, vol
    rf, hd, cl = roof().shape, handle().shape, o.clip().shape
    bad = 0
    def say(name, v, touch):
        nonlocal bad
        ok = (v > .05) == touch
        bad += not ok
        print(f"CHECK {'ok ' if ok else 'BAD'} {name:62s} {v:8.2f} mm3 ({'must touch' if touch else 'must be clear'})")
    heads = [bd.Pos(x, GY, -1.65) * bd.Cylinder(5.4, 3.3) for x in (KX - BOLT_X, KX + BOLT_X)]
    for n in (1, 2, 4):
        low, up = o.SIZES[n][0]().shape, o.top(n) + o.GAP
        for y in (-o.SLIDE, -22, -11, 0):
            say(f"roof on a {n}F, {y} mm: roof and bolt heads", vol(at(rf, y=y, z=up), low) + sum(vol(at(h, y=y, z=up), low) for h in heads), False)
        say("   set down 3 mm above, fully forward", vol(at(rf, y=-o.SLIDE, z=up+3), low) + vol(at(cl, y=-o.SLIDE, z=up+3), low), False)
        say("   clip squeezed on the way", vol(at(cl, y=-8, z=up), low), True)
        say("   home: clip", vol(at(cl, z=up), low), False)
        say("   home, lifted 1.5 mm: held", vol(at(rf, z=up+1.5), low), True)
        say("   home, pulled 1 mm forward: barbs hold", vol(at(cl, y=-1, z=up), low), True)
        say("   home, pushed 1 mm back: stopped", vol(at(rf, y=1, z=up), low), True)
    say("handle standing on the roof", vol(hd, rf), False)
    say("handle pushed 1 mm sideways: feet hold", vol(at(hd, x=1), rf), True)
    say("clip and bolt heads against the roof", vol(cl, rf) + sum(vol(h, cl) for h in heads), False)
    bin_ = foot(KX)                                   # a plain Gridfinity bin foot in other squares
    for dx, dy in ((0, 42), (42, -42), (-42, 42)):
        say(f"Gridfinity bin in square {dx:+d},{dy:+d}", vol(at(bin_, x=dx, y=dy), rf), False)
    print("CHECK " + ("ALL OK" if not bad else f"{bad} PROBLEM(S)"))


if __name__ == "__main__":
    for m in (print_roof, print_handle):
        h = m()
        if "export" in sys.argv:
            h.export(STL / (m.__name__.removeprefix("print_") + ".stl"), tolerance=0.02)
        b = h.shape.bounding_box().size
        print(f"PART {m.__name__:14s} {b.X:.1f} x {b.Y:.1f} x {b.Z:.1f} mm  {grams(h.shape):.0f} g  {h.id}")
    t = tower_with_roof()
    print("TOWER", t.id)
    checks()
