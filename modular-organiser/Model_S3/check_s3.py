"""Moves the S3 parts and compares them with the maker's published figures.  Run: cad run check_s3.py"""
import build123d as bd

import s3 as o

S = {m.__name__: m().shape for m in o.SHARED}
kn, ra, sp, ru, ba, ke, cl, cap = (S[k] for k in ("knob", "rack", "spring", "runner", "slide_bar", "key", "clip", "grip_cap"))
sh, dr, fp = (m().shape for m in o.SIZES[1])
rb = o.solid(o.half_turn(ra))
bad = count = 0


def vol(a, b):
    r = a & b
    return 0.0 if r is None else sum(x.volume for x in (r if isinstance(r, (list, bd.ShapeList)) else [r]))


def at(p, x=0, y=0, z=0):
    return bd.Pos(x, y, z) * p


def say(name, v, touch):
    global bad, count
    ok = (v > .05) == touch
    bad += not ok; count += 1
    print(f"{'ok ' if ok else 'BAD'} {name:70s} {v:8.2f} mm3  ({'must touch' if touch else 'must be clear'})")


def inside(d, n):
    """Inner size of the drawer, measured on the model by probing with boxes."""
    def free(x0, x1, y0, y1, z0, z1):
        return vol(o.box(x0, x1, y0, y1, z0, z1), d) < .05
    z = 30 + 48*(n-1)
    w = next(v/10 for v in range(1300, 1200, -1) if free(o.KX-v/20, o.KX+v/20, 60, 90, z-2, z))
    l = next(v/10 for v in range(1400, 1300, -1) if free(120, 124, o.D_IN0+.01, o.D_IN0+v/10, z-2, z))
    h = d.bounding_box()
    side = max(v.Z for v in d.vertices() if v.Y > 60)
    return side - o.FLOOR, l, w


print("--- against section 5.1 (S3)")
for n, hh, ih in ((1, 47, 35), (2, 95, 83), (4, 191, 179)):
    s, d, f = (m().shape for m in o.SIZES[n])
    b, g, i = s.bounding_box().size, f.bounding_box().size, inside(d, n)
    body = b.Z - o.GAP + .0 - o.RAIL_H + 0
    print(f"{n}F  width {b.X:.1f} (164.8)  length {b.Y:.1f} (146)  front height {g.Z:.1f} ({hh})  inside {i[0]:.1f} x {i[1]:.1f} x {i[2]:.1f} ({ih} x 134 x 125)")
    for a, want in ((b.X, 164.8), (b.Y, 146), (g.Z, hh), (i[0], ih), (i[1], 134), (i[2], 125)):
        assert abs(a - want) < .11, (a, want)

print(f"--- mechanism: drawer opens {o.TRAVEL_BAR:.1f} + {o.TRAVEL_RUN:.1f} = {o.FULL:.1f} mm, inside length 134; racks move {o.STROKE:.2f} mm")
for t in range(0, 91, 5):
    k, s = o.spin(kn, t), o.STROKE*t/90
    say(f"knob at {t} deg: racks mesh freely", vol(k, at(ra, x=-s)) + vol(k, at(rb, x=s)), False)
    if t % 15 == 0:
        say(f"knob at {t} deg: shell, drawer, plate", vol(k, sh) + vol(k, dr) + vol(k, fp), False)
        say(f"racks at {t} deg: shell, drawer, plate", sum(vol(at(r, x=x), q) for r, x in ((ra, -s), (rb, s)) for q in (sh, dr, fp)), False)
say("knob turned 8 deg with a rack held still: teeth catch", vol(o.spin(kn, 8), ra), True)
lk = o.spin(kn, 90)
say("locked, pulled 1 mm: oval against the shell", vol(at(lk, y=-1), sh), True)
say("locked, pulled 1 mm: left rack against the shell's rib", vol(at(ra, x=-o.STROKE, y=-1), sh), True)
say("locked, pulled 1 mm: right rack against the shell's rib", vol(at(rb, x=o.STROKE, y=-1), sh), True)
say("unlocked, pulled 1 mm: nothing holds", vol(at(kn, y=-1), sh) + vol(at(ra, y=-1), sh) + vol(at(rb, y=-1), sh), False)
for y in (-14, -10, -7, -4, -2, 0):
    say(f"fitting the knob, lying flat, {y} mm out: drawer + racks", vol(at(kn, y=y), dr) + vol(at(kn, y=y), ra) + vol(at(kn, y=y), rb), False)
say("knob pushed 1.5 mm in: held by the racks and wall", vol(at(kn, y=1.5), ra) + vol(at(kn, y=1.5), dr), True)
say("spring at a click position", vol(sp, kn), False)
say("spring between clicks is pushed", vol(sp, o.spin(kn, 45)), True)
say("spring, label, cap in place", vol(sp, fp) + vol(S["label"], fp) + vol(cap, kn) + vol(cap, fp), False)
print("--- drawer travel")
for e in (5, 25, o.TRAVEL_BAR, 80, 110, o.FULL):
    r = max(0, e - o.TRAVEL_BAR)
    say(f"drawer open {e:.1f} mm", vol(at(dr, y=-e), sh) + vol(at(ru, y=-r), sh) + vol(at(ru, y=-r), at(dr, y=-e)) + vol(at(ru, y=-r), at(ba, y=-e)) + vol(at(ba, y=-e), sh) + vol(at(ru, y=-r), ke), False)
say("bar in the drawer's side", vol(ba, dr), False)
say("bar 0.6 mm past the runner's finger: caught", vol(at(ba, y=-o.TRAVEL_BAR-.6), ru), True)
say("runner 0.6 mm past the key: stopped", vol(at(ru, y=-o.TRAVEL_RUN-.6), ke), True)
say("key taken out: runner slides past", vol(at(ru, y=-o.TRAVEL_RUN-20), sh), False)
say("runner 0.6 mm sideways: held by the brackets", vol(at(ru, x=.6), sh), True)
say("key in the shell's slot", vol(ke, sh), False)
print("--- stacking")
for n in (1, 2, 4):
    low = o.SIZES[n][0]().shape
    up = o.top(n) + o.GAP
    for z in (6, 3, 0):
        say(f"1F set down on a {n}F, {o.SLIDE:.0f} mm forward, {z} mm up", vol(at(sh, y=-o.SLIDE, z=up+z), low) + vol(at(cl, y=-o.SLIDE, z=up+z), low), False)
    for y in (-26, -18, -10, -4, 0):
        say(f"   sliding back, {y} mm: shells", vol(at(sh, y=y, z=up), low), False)
    say("   half way: barbs are squeezed", vol(at(cl, y=-8, z=up), low), True)
    say("   home: clip", vol(at(cl, z=up), low), False)
    say("   home, lifted 1.5 mm: held", vol(at(sh, z=up+1.5), low), True)
    say("   home, pulled 1 mm forward: barbs hold", vol(at(cl, y=-1, z=up), low), True)
    say("   home, pushed 1 mm back: stopped", vol(at(sh, y=1, z=up), low), True)
say("clip in its frame", vol(cl, sh), False)
for n in (2, 4):
    print(f"--- {n}F")
    s, d, f = (m().shape for m in o.SIZES[n])
    for t in (0, 45, 90):
        k, q = o.spin(kn, t), o.STROKE*t/90
        say(f"knob and racks at {t} deg", sum(vol(k, p) for p in (s, d, f)) + sum(vol(at(r, x=x), p) for r, x in ((ra, -q), (rb, q)) for p in (s, d, f)), False)
    say("locked, pulled 1 mm", min(vol(at(lk, y=-1), s), vol(at(ra, x=-o.STROKE, y=-1), s), vol(at(rb, x=o.STROKE, y=-1), s)), True)
    for e in (5, 50, 100, o.FULL):
        r = max(0, e - o.TRAVEL_BAR)
        say(f"drawer open {e:.1f} mm", vol(at(d, y=-e), s) + vol(at(ru, y=-r), s) + vol(at(ru, y=-r), at(d, y=-e)), False)
    say("drawer leaning 0.8 mm sideways: ribs hold it", vol(at(d, x=-.8), s), True)
print(f"{count} checks: " + ("ALL OK" if not bad else f"{bad} PROBLEM(S)"))
