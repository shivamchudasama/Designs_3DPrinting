"""Pencil-style sketches of the stackable drawer organiser in instagram.com/p/DeFMEN2KFCo.

Personal hobby study of VAULT by USSA Design / Alimp Design. Sizes are measured from the reel's
frames and scaled by the 42 mm Gridfinity pitch and 48 mm unit height (about +-1 to 2 mm).
Sheet 1 is the exploded view, sheet 2 the measured parts.

Run:  python modular-organiser/modular_organiser_sketch.py
"""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

OUT = Path(__file__).resolve().parent
W, D, U, R = 155.0, 146.0, 47.0, 7.0      # shell width, depth (front plate adds 9), 1U height, corner radius
FT = 9.0                                  # front plate thickness
ax = None
PAPER, INK, ORANGE = "#f7f3ea", "#2e2c2a", "#ee8a3c"
LIGHT, MID, SIDE, DARK, BLACK = "#fbf9f4", "#eae5da", "#d9d3c7", "#8d877e", "#5c5853"
rng = np.random.default_rng(7)
HAND = fm.FontProperties(fname="C:/Windows/Fonts/segoepr.ttf")
HANDB = fm.FontProperties(fname="C:/Windows/Fonts/segoeprb.ttf")

Z = [0]


def sheet():
    global ax
    fig = plt.figure(figsize=(24, 17), dpi=110, facecolor=PAPER)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 2400); ax.set_ylim(0, 1700); ax.axis("off")
    return fig


def z():
    Z[0] += 1
    return Z[0]


def stroke(p, lw=2.0, color=INK, wob=0.9, passes=2, close=False):
    """Polyline with a slight hand wobble, drawn twice like a pencil line."""
    p = np.asarray(p, float)
    if close:
        p = np.vstack([p, p[:1]])
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    if s[-1] < 1e-6:
        return
    n = max(int(s[-1] / 5), 2)
    t = np.union1d(np.linspace(0, s[-1], n), s)
    q = np.c_[np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])]
    for k in range(passes):
        kn = max(int(s[-1] / 55), 2) + 1
        off = [np.interp(t, np.linspace(0, s[-1], kn), rng.normal(0, wob, kn)) for _ in "xy"]
        if close:
            off = [o + (o[0] - o[-1]) * t / s[-1] for o in off]
        ax.plot(q[:, 0] + off[0], q[:, 1] + off[1], color=color, lw=lw * (1 if k == 0 else .55),
                alpha=.9 if k == 0 else .5, solid_capstyle="round", solid_joinstyle="round", zorder=z())


def fill(p, c, a=1.0):
    p = np.asarray(p)
    ax.fill(p[:, 0], p[:, 1], color=c, alpha=a, lw=0, zorder=z())


def shape(p, c=None, lw=2.0, color=INK):
    if c:
        fill(p, c)
    stroke(p, lw, color, close=True)


def text(x, y, s, size=17, ha="left", bold=False, color=INK):
    ax.text(x, y, s, fontproperties=HANDB if bold else HAND, fontsize=size, ha=ha, va="center",
            color=color, zorder=z() + 5000, linespacing=1.35)


def label(tx, ty, s, px, py, start="l", ha="left", size=16):
    """Text with a leader line; start = side of the text the line leaves from (l, r, t, b)."""
    lines = s.split("\n")
    tw, hh = max(map(len, lines)) * size * .80, len(lines) * size * 1.12
    sx, sy = {"l": (tx-10, ty), "r": (tx+tw+10, ty), "t": (tx+tw*.4, ty+hh+4), "b": (tx+tw*.4, ty-hh-4)}[start]
    stroke([(sx, sy), (px, py)], 1.2, "#6d675f", .25, 1)
    ax.plot(px, py, "o", ms=5, color="#6d675f", zorder=z() + 4000)
    text(tx, ty, s, size, ha)


def hull(p):
    p = sorted(map(tuple, np.asarray(p)))

    def half(q):
        h = []
        for a in q:
            while len(h) > 1 and ((h[-1][0]-h[-2][0])*(a[1]-h[-2][1]) - (h[-1][1]-h[-2][1])*(a[0]-h[-2][0])) <= 0:
                h.pop()
            h.append(a)
        return h
    return np.array(half(p)[:-1] + half(p[::-1])[:-1])


def rrect(x0, z0, x1, z1, r, n=9):
    """Rounded rectangle, counter-clockwise."""
    out = []
    for cx, cz, a in ((x1-r, z0+r, -90), (x1-r, z1-r, 0), (x0+r, z1-r, 90), (x0+r, z0+r, 180)):
        t = np.radians(np.linspace(a, a + 90, n))
        out += list(zip(cx + r*np.cos(t), cz + r*np.sin(t)))
    return np.array(out)


class Cam:
    """Parallel projection. az: 0 looks along +y (at the front), 180 looks at the back."""
    def __init__(self, az, el, scale, ox, oy):
        a, e = np.radians(az), np.radians(el)
        self.r = np.array([np.cos(a), -np.sin(a), 0])
        f = np.array([np.sin(a)*np.cos(e), np.cos(a)*np.cos(e), -np.sin(e)])
        self.u = np.cross(self.r, f)
        self.s, self.o = scale, np.array([ox, oy])

    def __call__(self, pts):
        p = np.atleast_2d(np.asarray(pts, float))
        return np.c_[p @ self.r, p @ self.u] * self.s + self.o

    def xz(self, prof, y):
        return self(np.c_[prof[:, 0], np.full(len(prof), y), prof[:, 1]])

    def xy(self, prof, zz):
        return self(np.c_[prof[:, 0], prof[:, 1], np.full(len(prof), zz)])

    def extrude_y(self, prof, ynear, yfar, end=LIGHT, body=SIDE, lw=2.0):
        a, b = self.xz(prof, ynear), self.xz(prof, yfar)
        h = hull(np.vstack([a, b]))
        fill(h, body); stroke(h, lw, close=True)
        return lambda: shape(a, end, lw)

    def extrude_z(self, prof, z0, z1, top=LIGHT, body=SIDE, lw=1.7):
        prof = np.asarray(prof, float)
        a, b = self.xy(prof, z0), self.xy(prof, z1)
        n = len(prof)
        for i in range(n):             # walls that face the viewer (profile is counter-clockwise)
            j = (i + 1) % n
            e = prof[j] - prof[i]
            nrm = np.array([e[1], -e[0], 0])
            if nrm @ np.cross(self.u, self.r) < 0:
                continue
            fill([a[i], a[j], b[j], b[i]], body)
            if n < 12:
                stroke([a[i], a[j], b[j], b[i]], lw * .8, close=True)
        shape(b, top, lw)


def box(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def module_top_shade(c, zt, y0, y1):
    fill(c([(R*.5, y0, zt), (W-R*.5, y0, zt), (W-R*.5, y1, zt), (R*.5, y1, zt)]), LIGHT)
    e = rrect(0, zt - U, W, zt, R)
    stroke(hull(np.vstack([c.xz(e, y0), c.xz(e, y1)])), 2.0, close=True)


def ring(cx, cz, r, rz=None, n=60):
    a = np.linspace(0, 2*np.pi, n, endpoint=False)
    return np.c_[cx + r*np.cos(a), cz + (rz or r)*np.sin(a)]


def mirror(p, w=W):
    return [(w - x, y) for x, y in p][::-1]


def ribbon(q, width_px, color=ORANGE, edge=2.4):
    """A printed spring strip: an outlined line, width given in page units."""
    lw = width_px * 1.1 * 72 / 110
    for c, w in ((INK, lw + edge), (color, lw)):
        ax.plot(q[:, 0], q[:, 1], color=c, lw=w, solid_joinstyle="round", solid_capstyle="round", zorder=z())


def serpentine(a0, a1, lo, hi, n):
    """Pleats from a0 to a1; returns (across, along) with round turns."""
    xs, pts = np.linspace(a0, a1, n), []
    r = abs(a1 - a0) / (n - 1) / 2
    for i, x in enumerate(xs):
        up = i % 2 == 0
        pts += [(x, lo + r if up else hi - r), (x, hi - r if up else lo + r)]
        if i < n - 1:
            t = np.linspace(0, np.pi, 9)
            s = np.sign(a1 - a0)
            pts += [(x + s*r*(1 - np.cos(q)), (hi - r + r*np.sin(q)) if up else (lo + r - r*np.sin(q))) for q in t]
    return pts


# ------------------------------------------------------------------ part outlines, mm
CAVITY = rrect(3.5, 3, W-3.5, U-3, 4)
HOLES = [ring(29.6, 23.5, 11.6), ring(W-29.6, 23.5, 11.6), rrect(52.3, 11.5, W-52.3, 35.5, 11.9)]
RECESS = np.array([(7, 13)] + [(40 + 10.5*np.cos(a), 23.5 + 10.5*np.sin(a)) for a in np.linspace(-np.pi/2, np.pi/2, 20)] + [(7, 34)])
KX = W/2                                                        # knob centre
# top rail (plan; y from the front of the front plate): widened front, plain middle, hook and barb notch at the back
TOPRAIL = [(26.2, 20), (39, 20), (39, 46), (34, 54), (30.4, 54), (30.4, 134), (36, 134), (36, 103), (39.3, 103),
           (39.3, 139), (33.5, 145.5), (38.5, 151), (36, 155), (26.2, 155)]
LONGRAIL = rrect(22.4, 20.4, 25.5, 147.2, 1.4)
NUB = rrect(30.7, 104, 35.5, 132.4, 2.2)
PAD = [(39.8, 20.8), (114.2, 20.8), (114.2, 45.8), (110.7, 54.3), (43.5, 54.3), (39.8, 45.8)]
_c = [(332, 210), (285, 216), (245, 238), (212, 270), (190, 310), (178, 350), (172, 385), (172, 510), (166, 520), (158, 522),
      (150, 515), (150, 235), (152, 215), (198, 165), (200, 150), (188, 138), (133, 138), (125, 145), (125, 480), (122, 487),
      (80, 487), (77, 492), (100, 522), (130, 552), (150, 558), (165, 558), (182, 548), (190, 530), (190, 390), (195, 350),
      (207, 312), (225, 282), (248, 260), (268, 254), (285, 258), (297, 272), (298, 290), (262, 525), (263, 555), (275, 580),
      (298, 600), (332, 610)]                                    # traced from the frame at 34.9 s
_h = [((300 + .625*x - 194.6)/4.11, (900 + .625*y - 607.5)/4.11) for x, y in _c]
_m = _h[0][0]
CLIP = np.array(_h + [(2*_m - x, y) for x, y in _h[::-1]]) + [KX - _m, 0]
_f = [(93, 465), (93, 140), (98, 127), (110, 122), (332, 122), (332, 158), (265, 158), (160, 235), (150, 235), (150, 215),
      (125, 145), (125, 487), (108, 487)]
FRAME = [(39.9, 141.8), (39.9, 92), (42, 89.7), (KX, 89.7), (KX, 95), (67, 95), (50.5, 106.5), (49, 106.5), (49, 141.8), (44, 145)]
# drawer, x from its own left edge (135 wide, 126 inside)
DW, DL = 135.0, 140.0
_b = np.linspace(np.radians(142), np.radians(218), 16)
FRONTWALL = [(0, 3), (50, 3), (50, 5.5)] + [(67.5 + 25*np.cos(a), 23.5 + 25*np.sin(a)) for a in _b[::-1]] + [(50, 41.5), (50, 44), (0, 44)]
SIDEWALL = [(0, 44), (9, 44), (13, 43), (19, 38.5), (25, 37), (DL, 37)]
# back panel, x from the drawer's inside edge (126 wide)
def _hump(cx, half, top=35.0, base=26.5):
    return [(cx-half-3, base), (cx-half+1, top-2.5), (cx-half+4, top), (cx+half-4, top), (cx+half-1, top-2.5), (cx+half+3, base)]
PANEL = [(0, 26.5)] + _hump(15.1, 9) + _hump(63, 24) + _hump(110.9, 9) + [(126, 26.5), (126, 10), (104, 10), (104, 3), (82, 3),
         (82, 10), (44, 10), (44, 3), (22, 3), (22, 10), (0, 10)]
PANELHOLES = [ring(15.1, 23.5, 5.5), ring(110.9, 23.5, 5.5), rrect(45.5, 17.5, 80.5, 29.5, 5.9)]
# side runner: (distance from front, height)
RL = 136.0
RUNNER = [(0, 14), (1.5, 12.6), (8, 12.6), (13, 9), (124, 9), (127, 6.5), (133, 6.2), (136, 8), (136, 11), (133, 12.4), (103, 12.4),
          (103, 15.6), (119, 15.6), (119, 31.4), (103, 31.4), (103, 34.6), (133, 34.6), (136, 36), (136, 39), (133, 40.8),
          (127, 40.5), (124, 38), (2, 38), (0, 36)]
RZIG = [(y, zz) for zz, y in serpentine(14.2, 32.8, 121.5, 134, 8)]


# ------------------------------------------------------------------ 3D helpers
def yz(c, p, x):
    return c([(x, y, zz) for y, zz in p])


def slab_y(c, prof, y0, y1, face, side, lw=1.8):
    """Any flat outline in x-z, thickness along y, seen from the front left and above."""
    prof = np.asarray(prof, float)
    if np.sum(prof[:, 0]*np.roll(prof[:, 1], -1) - np.roll(prof[:, 0], -1)*prof[:, 1]) < 0:
        prof = prof[::-1]
    a, b = c.xz(prof, y0), c.xz(prof, y1)
    f = np.cross(c.r, c.u)                                       # points at the viewer
    order = sorted(range(len(prof)), key=lambda i: prof[i] @ np.array([f[0], f[2]]))
    for i in order:
        j = (i + 1) % len(prof)
        e = prof[j] - prof[i]
        if e[1]*f[0] - e[0]*f[2] > 0:
            fill([a[i], a[j], b[j], b[i]], side)
            if len(prof) < 60:
                stroke([a[i], a[j], b[j], b[i]], lw*.6, close=True, passes=1, wob=.4)
            else:
                stroke([b[i], b[j]], lw*.8, passes=1, wob=.2)
    shape(a, face, lw)


def slab_x(c, prof, x0, x1, face, side, lw=1.8):
    """Outline in y-z, thickness along x, outer (left) face towards the viewer."""
    prof = np.asarray(prof, float)
    if np.sum(prof[:, 0]*np.roll(prof[:, 1], -1) - np.roll(prof[:, 0], -1)*prof[:, 1]) < 0:
        prof = prof[::-1]
    a, b = yz(c, prof, x0), yz(c, prof, x1)
    f = np.cross(c.r, c.u)
    for i in range(len(prof)):
        j = (i + 1) % len(prof)
        e = prof[j] - prof[i]
        if e[1]*f[1] - e[0]*f[2] > 0:
            q = [a[i], a[j], b[j], b[i]]
            fill(q, side); stroke(q, lw*.6, close=True, passes=1, wob=.4)
    shape(a, face, lw)


def off(p, dx=0.0, dy=0.0):
    return [(x + dx, y + dy) for x, y in p]


def d_shell(c, y0=0.0):
    end = c.extrude_y(rrect(0, 0, W, U, R), y0, y0 + D)
    module_top_shade(c, U, y0, y0 + D)
    end()
    for r in (mirror(TOPRAIL), TOPRAIL):
        c.extrude_z(off([(x, min(y, 155)) for x, y in r], 0, y0 - FT), U, U + 3.5, LIGHT, SIDE, 1.5)
    shape(c.xz(CAVITY, y0), BLACK, 1.6)
    fill(c([(5, y0, 4), (W-9, y0, 3.5), (W-54, y0, U-3.5), (5, y0, U-4)]), "#b3aca1")
    stroke(c([(W-9, y0, 3.5), (W-54, y0, U-3.5)]), 1.2)
    for x0, x1 in ((3.5, 11), (W-11, W-3.5)):                    # ledges that guide the runners, with their sockets
        for z0, z1 in ((3, 10), (U-10, U-3)):
            shape(c.xz(np.array(box(x0, z0, x1, z1)), y0), LIGHT, 1.4)
            shape(c.xz(np.array(box(x0+1.6, z0+1.4, x1-1, z1-1)), y0), DARK, 1)


def d_drawer(c, y0, x=10.0, panel=True, cut=None):
    w, zf = 4.5, 5.0
    DL = cut or 140.0
    X = lambda v: x + v
    top = SIDEWALL[:-1] + [(DL, 37)]
    ywall = lambda xx: [(xx, y0 + y, h) for y, h in top]
    shape(c([(X(0), y0, 3), (X(DW), y0, 3), (X(DW), y0+DL, 3), (X(0), y0+DL, 3)]), "#77716a", 1.4)
    shape(c([(X(w), y0, zf), (X(DW-w), y0, zf), (X(DW-w), y0+DL, zf), (X(w), y0+DL, zf)]), DARK, 1.2)
    for a, b in () if cut else ((4.5, 24), (49, 86), (111, 130.5)):              # ledges at the back edge of the floor
        shape(c([(X(a), y0+DL, 3), (X(b), y0+DL, 3), (X(b), y0+DL, 10), (X(a), y0+DL, 10)]), "#6b655e", 1.3)
        shape(c([(X(a), y0+DL, 10), (X(b), y0+DL, 10), (X(b), y0+DL-3, 10), (X(a), y0+DL-3, 10)]), "#a59e94", 1)
    if panel and not cut:
        d_panel(c, y0 + DL - 6, X(w))
    shape(c([(X(DW-w), y0, zf), (X(DW-w), y0+DL, zf)] + ywall(X(DW-w))[::-1]), "#a59e94", 1.5)
    shape(c(ywall(X(DW-w)) + ywall(X(DW))[::-1]), "#c4bdb2", 1.3)
    for m in (False, True):
        p = mirror(FRONTWALL, DW) if m else FRONTWALL
        slab_y(c, off(p, x), y0, y0 + 3, "#857e75", "#b3aca1", 1.6)
        shape(c.xz(ring(x + (DW-15.5 if m else 15.5), 23.5, 1.8), y0), BLACK, 1)
    shape(c([(X(0), y0, 3), (X(0), y0+DL, 3)] + ywall(X(0))[::-1]), "#6f6962", 1.8)
    shape(c(ywall(X(0)) + ywall(X(w))[::-1]), "#c4bdb2", 1.3)
    # wear pad on the side: low step at the front, thick at the back
    slab_x(c, [(y0, 12), (y0+44, 12), (y0+44, 33), (y0, 33)], X(-3.5), X(0), "#8a837a", "#b3aca1", 1.4)
    slab_x(c, [(y0+44, 10), (y0+min(114, DL), 10), (y0+min(114, DL), 35), (y0+44, 35)], X(-5), X(0), "#8a837a", "#b3aca1", 1.4)


def d_panel(c, y0, x):
    slab_y(c, off(PANEL, x), y0, y0 + 5.5, ORANGE, "#f5a765", 1.7)
    for h in PANELHOLES:
        shape(c.xz(h + [x, 0], y0), "#8a4a1c", 1.4)
    for a in (24, 34, 84, 94):                                    # little springs in the two feet
        stroke(c.xz(np.array([(a, 3.5), (a, 9.5), (a+2.7, 9.5), (a+2.7, 4), (a+5.4, 4), (a+5.4, 9.5), (a+8, 9.5), (a+8, 3.5)]) + [x, 0], y0), 1, passes=1, wob=.2)


def d_runner(c, y0, x0, outer=True):
    slab_x(c, off(RUNNER, y0), x0, x0 + 5, LIGHT, SIDE, 1.7)
    q = yz(c, off(RZIG, y0), x0)
    ribbon(q, 1.5*c.s, LIGHT, 2.2)
    if not outer:                                                # inner side: the groove the wear pad slides in
        shape(yz(c, off([(0, 14.5), (112, 14.5), (112, 33), (0, 33)], y0), x0), MID, 1.3)


def d_plate(c, y0, hole=True):
    c.extrude_y(rrect(0, 0, W, U, R), y0, y0 + FT)()
    shape(c.xz(RECESS, y0), MID, 1.4)
    if hole:
        shape(c.xz(ring(KX, 23.5, 16.5), y0), BLACK, 1.8)
        lo = ring(KX, 23.5, 16.5)
        q = c.xz(lo, y0 + FT)
        fill(c.xz(ring(KX - 5, 24.5, 9.5, 12), y0), PAPER)
    for cx, r in ((100.5, 4),):
        shape(c.xz(ring(cx, 23.5, r), y0), MID, 1.2)


def d_knob(c, y0, cam_horizontal=True):
    """One black part: toothed oval at the back, notched disc, grip blade at the front."""
    c.extrude_y(ring(KX, 23.5, 22.5, 12.5), y0 + 5, y0 + 13, BLACK, "#77716a", 1.5)()
    c.extrude_y(ring(KX, 23.5, 19), y0, y0 + 5, "#77716a", "#8d877e", 1.6)()
    c.extrude_y(ring(KX, 23.5, 16), y0 - 4, y0, "#77716a", "#8d877e", 1.5)()
    c.extrude_y(rrect(KX-11, 19.2, KX+11, 27.8, 2), y0 - 19, y0 - 4, "#8d877e", BLACK, 1.5)()


def d_cap(c, y0):
    c.extrude_y(rrect(KX-15, 17.2, KX+15, 29.8, 4), y0, y0 + 12)()
    shape(c.xz(ring(KX+10.5, 23.5, 2.4), y0), MID, 1.1)


def spring_outline(m=False):
    """Block with boss cut-out plus the pleated strip that presses on the knob (x-z, mm)."""
    blk = rrect(15.5, 5.5, 33, 41.5, 1.5)
    path = [(33, 10), (35.2, 7)] + serpentine(35.8, 57.5, 7, 40, 5)
    path = path[2:-2] + [(57.6, 33)]
    return (mirror(blk), mirror(path)) if m else (blk, path)


def d_springs(c, y0):
    for m in (True, False):
        blk, path = spring_outline(m)
        slab_y(c, blk, y0, y0 + 5, ORANGE, "#d9752a", 1.5)
        q = c.xz(np.array(path, float), y0)
        for k in range(5, 0, -1):
            b = c.xz(np.array(path, float), y0 + k)
            ax.plot(b[:, 0], b[:, 1], color="#c9671f", lw=3.4*c.s*.72 + (1.5 if k == 5 else 0), solid_joinstyle="round", zorder=z())
        ribbon(q, 3.2*c.s)
        bx = W - 25.5 if m else 25.5
        shape(c.xz(ring(bx, 23.5, 5.2), y0), PAPER, 1.3)


def d_clip(c, y0, zt):
    c.extrude_z(off(CLIP[::-1] if _area(CLIP) < 0 else CLIP, 0, y0 - FT), zt - 5, zt, ORANGE, "#d9752a", 1.5)


def _area(p):
    p = np.asarray(p)
    return np.sum(p[:, 0]*np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1)*p[:, 1]) / 2


# ================================================================== sheet 1: exploded view
fig = sheet()
c = Cam(40, 30, 3.55, 1010, 655)
P = lambda *q: c([q])[0]
Y_CAP, Y_PLATE, Y_KNOB, Y_SPR, Y_DRW, Y_PAN, Y_SH = -205, -172, -112, -78, -38, 135, 188
stroke([P(KX, Y_CAP-18, 23.5), P(KX, Y_SH+D, 23.5)], 1.1, "#b9b1a3", .4, 1)
d_shell(c, Y_SH)
d_panel(c, Y_PAN, 14.5)
d_runner(c, Y_DRW + 14, W + 42, outer=False)
d_drawer(c, Y_DRW, panel=False)
d_runner(c, Y_DRW + 14, -52)
d_springs(c, Y_SPR)
d_knob(c, Y_KNOB)
d_plate(c, Y_PLATE)
d_cap(c, Y_CAP)
b = Cam(40, 30, 3.55, 265, 765)
d_clip(b, 0, 0)
stroke([b([(KX, 100, 3)])[0], P(KX-30, Y_SH+95, -26)], 1.1, "#b9b1a3", .3, 1)

text(1180, 1630, "Modular drawer organiser", 34, bold=True)
text(1182, 1574, "Sheet 1: every part, pulled apart.  Personal study of VAULT by USSA / Alimp Design", 16, color="#6d675f")
label(60, 1600, "1  Shell, one print", *P(8, Y_SH+120, U-1), "b")
label(330, 1560, "Hooked rails on top hold\nthe module above", *P(W-35, Y_SH+105, U+3.5), "b")
label(60, 700, "2  Stacking clip, snaps\ninto the underside", *b([(50, 150, 0)])[0], "t")
label(1080, 1350, "3  Back panel snaps into the drawer.\nIts holes line up with the shell's", *P(127, Y_PAN, 35), "b")
label(1640, 1035, "4  Side runner (pair). Springy\ntail clicks into the shell", *P(W+42, Y_DRW+40, 38), "l")
label(60, 590, "Barbs and zigzag spring", *P(-52, Y_DRW+14+130, 9), "r")
label(330, 505, "5  Drawer, 126 mm inside\n(3 Gridfinity squares)", *P(10, Y_DRW+10, 7), "r")
label(490, 405, "6  Wear pads slide in\nthe runners", *P(5, Y_DRW+55, 14), "t")
label(780, 310, "7  Two zigzag springs click\nthe knob into position", *P(24, Y_SPR, 8), "t")
label(1010, 190, "8  Knob: grip, disc and\ntoothed oval in one piece", *P(KX-20, Y_KNOB+10, 20), "t")
label(1880, 800, "9  Front plate", *P(W-12, Y_PLATE, 40), "l")
label(1560, 230, "10  Grip cap, tapped on", *P(KX-4, Y_CAP, 19), "t")

# assembled, small
a = Cam(40, 30, 1.95, 1930, 1180)
O = -95
d_shell(a, 0)
d_drawer(a, O, cut=-O)
slab_x(a, [(-45, 12.6), (-37, 12.6), (-33, 9), (0, 9), (0, 38), (-45, 38)], 4.5, 9.5, LIGHT, SIDE, 1.4)
d_plate(a, O - FT, hole=False)
shape(a.xz(ring(KX, 23.5, 16.5), O - FT), BLACK, 1.5)
d_cap(a, O - FT - 16)
text(2030, 1500, "Assembled, drawer open", 17, "center", bold=True)

# how it locks
text(60, 320, "How it locks", 21, bold=True)
for ox, hor, cap in ((60, True, "Grip flat: drawer slides"), (395, False, "Quarter turn: locked")):
    f = lambda p: np.asarray(p, float)*1.95 + [ox, 165]
    shape(f(rrect(0, 0, W, U, R)), SIDE, 1.8)
    shape(f(rrect(3.5, 4.5, W-3.5, U-4.5, 4)), PAPER, 1.3)
    for z0 in (0.8, U-4.6):
        fill(f(box(KX-15, z0, KX+15, z0+3.9)), PAPER); 
    o = ring(KX, 23.5, 22.4, 12.5) if hor else ring(KX, 23.5, 12.5, 22.4)
    shape(f(o), BLACK, 1.5)
    shape(f(rrect(KX-11, 19.5, KX+11, 27.5, 3) if hor else rrect(KX-4, 12.5, KX+4, 34.5, 3)), LIGHT, 1.2)
    text(ox, 146, cap, 14)
text(60, 78, "The oval behind the knob turns into slots in the\nshell's roof and floor. Slots are hidden in the reel;\nthis follows the maker's description.", 13, color="#6d675f")
text(2340, 30, "Traced from the reel frame by frame. Sizes on sheet 2", 13, "right", color="#6d675f")
fig.savefig(OUT / "sketch_v2_exploded.png", facecolor=PAPER); plt.close(fig)


# ================================================================== sheet 2: measured parts
fig = sheet()


def flat(ox, oy, k):
    return lambda p: np.atleast_2d(np.asarray(p, float)) * k + [ox, oy]


def dim(p, q, txt, o, vertical=False, size=14):
    p, q = np.ravel(p).astype(float), np.ravel(q).astype(float)
    v = np.array([o, 0]) if vertical else np.array([0, o])
    for e in (p, q):
        stroke([e + v*.2, e + v*1.15], 1, "#6d675f", .3, 1)
    stroke([p + v, q + v], 1.1, "#6d675f", .3, 1)
    d = (q - p) / np.hypot(*(q - p)); n = np.array([-d[1], d[0]])
    for e, sg in ((p + v, 1), (q + v, -1)):
        stroke([e + d*sg*9 + n*4, e, e + d*sg*9 - n*4], 1.2, "#6d675f", .2, 1)
    m = (p + q)/2 + v
    if vertical:
        ax.text(m[0] + (-14 if o < 0 else 14), m[1], txt, fontproperties=HAND, fontsize=size, rotation=90,
                ha="center", va="center", color=INK, zorder=z() + 5000)
    else:
        text(m[0], m[1] + (-15 if o < 0 else 15), txt, size, "center")


text(60, 1645, "Modular drawer organiser", 30, bold=True)
text(660, 1640, "Sheet 2: parts, in millimetres.  Measured from the reel, good to about 1 to 2 mm", 16, color="#6d675f")
K = 2.5
# --- row 1
f = flat(120, 1400, K); text(120, 1592, "Front, locked", 19, bold=True)
shape(f(rrect(0, 0, W, U, R)), LIGHT, 2.1); shape(f(RECESS), MID, 1.4)
shape(f(ring(KX, 23.5, 16.5)), BLACK, 1.6); shape(f(rrect(KX-6.3, 8.5, KX+6.3, 38.5, 4)), LIGHT, 1.6); shape(f(ring(KX, 34, 2.4)), MID, 1)
for cx, r in ((100.5, 4),):
    shape(f(ring(cx, 23.5, r)), MID, 1.2)
dim(f((0, 0)), f((W, 0)), "155", -36); dim(f((0, 0)), f((0, U)), "47", -32, True)
dim(f((KX-16.5, U)), f((KX+16.5, U)), "33", 18)
text(*(f((98, 37))[0]), "lock mark", 12)

f = flat(680, 1400, K); text(680, 1592, "Back", 19, bold=True)
shape(f(rrect(0, 0, W, U, R)), LIGHT, 2.1)
for h in HOLES:
    shape(f(h), "#f0a56b", 1.6)
for h in PANELHOLES:
    fill(f(h + [14.5, 0]), BLACK)
for m in (False, True):
    q = [(26.2, U), (36, U), (33, U+3.5), (26.2, U+3.5)]
    shape(f(mirror(q) if m else q), SIDE, 1.2)
dim(f((29.6, 0)), f((W-29.6, 0)), "96", -36)
dim(f((52.3, 35.5)), f((W-52.3, 35.5)), "50 x 24", 46)
dim(f((18, 35.1)), f((41.2, 35.1)), "23", 46)

f = flat(1240, 1400, K); text(1240, 1592, "Behind the front plate", 19, bold=True)
shape(f(rrect(0, 0, W, U, R)), LIGHT, 2.1); shape(f(rrect(14.5, 4.7, W-14.5, 42.3, 2.5)), MID, 1.4)
for m in (False, True):
    blk, path = spring_outline(m)
    shape(f(blk), ORANGE, 1.3); ribbon(f(path), 3.2*K, ORANGE, 2)
    bx = W-25.5 if m else 25.5
    shape(f(ring(bx, 23.5, 5.2)), LIGHT, 1.2); fill(f(ring(bx, 23.5, 1.5)), INK)
a = np.linspace(0, 2*np.pi, 200, endpoint=False)
disc = 19 - 1.6*np.exp(-((np.abs(((a + np.pi/4) % (np.pi/2)) - np.pi/4))/.13)**2)
shape(f(np.c_[KX + disc*np.cos(a), 23.5 + disc*np.sin(a)]), "#77716a", 1.4)
t = np.where(np.abs(np.cos(a)) < .62, 1.3*np.sign(np.sin(a*30)), 0)
shape(f(np.c_[KX + 22.5*np.cos(a), 23.5 + (12.5 + t)*np.sin(a)]), BLACK, 1.4)
dim(f((25.5, 0)), f((W-25.5, 0)), "104 between screws", -36)
dim(f((KX-22.5, U)), f((KX+22.5, U)), "oval 45 x 25", 18)

f = flat(1800, 1385, 3.2); text(1800, 1592, "Knob and plate, from the side", 19, bold=True)
shape(f(rrect(0, 12, 155, 21, 4)), LIGHT, 1.8)
shape(f(box(KX-19, 7, KX+19, 12)), "#77716a", 1.4); shape(f(box(KX-22.5, 0, KX+22.5, 7)), BLACK, 1.4)
for x in np.arange(KX-13, KX+14, 4.3):
    stroke(f([(x, .6), (x, 6.4)]), 1, "#aaa397", .2, 1)
shape(f(box(KX-11, 21, KX+11, 25)), BLACK, 1.4); shape(f(rrect(KX-15, 25, KX+15, 37, 2.5)), LIGHT, 1.7)
dim(f((155, 12)), f((155, 21)), "9", 22, True)
dim(f((KX+15, 21)), f((KX+15, 37)), "16", 30, True)
dim(f((KX-15, 37)), f((KX+15, 37)), "30", 14)

# --- row 2
f = flat(110, 845, 2.5); g = lambda p: f([(x, 155 - y) for x, y in np.atleast_2d(p)])     # back edge at the bottom, as in the reel
text(110, 1285, "Top", 19, bold=True)
shape(g(rrect(0, 0, W, 155, 6)), LIGHT, 2.1); stroke(g([(0, FT), (W, FT)]), 1.2)
shape(g(box(KX-6.3, -15.5, KX+6.3, -3.5)), LIGHT, 1.3); shape(g(box(KX-4.5, -3.5, KX+4.5, 0)), BLACK, 1)
for r in (TOPRAIL, mirror(TOPRAIL)):
    shape(g(r), SIDE, 1.5)
dim(g((0, 155)), g((0, 0)), "155 with front plate", -34, True)
dim(g((W, 155)), g((W, FT)), "146 shell", 30, True)
label(225, 1020, "barb notch", *g((35, 145.5))[0], "b", size=13)
label(225, 1085, "hook", *g((37.6, 108))[0], "l", size=13)

f2 = flat(680, 845, 2.5); g2 = lambda p: f2([(x, 155 - y) for x, y in np.atleast_2d(p)])
text(680, 1285, "Underside", 19, bold=True)
shape(g2(rrect(0, 0, W, 155, 6)), LIGHT, 2.1); stroke(g2([(0, FT), (W, FT)]), 1.2)
shape(g2(box(KX-6.3, -15.5, KX+6.3, -3.5)), LIGHT, 1.3); shape(g2(box(KX-4.5, -3.5, KX+4.5, 0)), BLACK, 1)
for r in (LONGRAIL, mirror(LONGRAIL), NUB, mirror(NUB)):
    shape(g2(r), SIDE, 1.3)
shape(g2(PAD), MID, 1.5); stroke(g2([(39.8, 45.8), (114.2, 45.8)]), 1)
shape(g2(FRAME[:3] + mirror(FRAME[:3]) + mirror(FRAME[5:]) + FRAME[5:]), SIDE, 1.5)
shape(g2(CLIP), ORANGE, 1.5)
dim(g2((24, 155)), g2((W-24, 155)), "107 rail to rail", -42)
label(1105, 1185, "ramped pad", *g2((111, 32))[0], "l", size=13)
label(1105, 1100, "long rail", *g2((131, 85))[0], "l", size=13)
label(1105, 1030, "locating bar", *g2((121.5, 115))[0], "l", size=13)
label(1105, 935, "clip frame", *g2((112, 130))[0], "l", size=13)

f = flat(1290, 845, 2.5); g3 = lambda p: f([(x, 140 - y) for x, y in np.atleast_2d(p)])
text(1290, 1285, "Drawer from above", 19, bold=True)
for m in (False, True):
    q1, q2 = box(-5, 44, 0, 114), box(-3.5, 0, 0, 44)
    shape(g3(mirror(q1, DW) if m else q1), "#8a837a", 1.3); shape(g3(mirror(q2, DW) if m else q2), "#8a837a", 1.3)
shape(g3(box(0, 0, DW, DL)), "#6f6962", 2); shape(g3(box(4.5, 3, DW-4.5, DL-6)), DARK, 1.4)
shape(g3(box(4.5, DL-5.5, DW-4.5, DL)), ORANGE, 1.5)
for a0, b0 in ((10.6, 28.6), (43.5, 91.5), (106.4, 124.4)):
    stroke(g3([(a0, DL-5.5), (a0, DL)]), 1); stroke(g3([(b0, DL-5.5), (b0, DL)]), 1)
shape(g3(box(50, -.5, 85, 3.2)), DARK, 1.2)
dim(g3((4.5, DL)), g3((DW-4.5, DL)), "126 inside = 3 x 42", -42)
dim(g3((-5, 0)), g3((DW+5, 0)), "145 over the pads", 24)
dim(g3((DW+5, DL)), g3((DW+5, 0)), "140", 30, True)

f = flat(1840, 960, 4.1); text(1840, 1285, "Stacking clip", 19, bold=True)
g4 = lambda p: f([(x - 36, 163 - y) for x, y in np.atleast_2d(p)])
shape(g4(CLIP), ORANGE, 1.9)
xs, ys = CLIP[:, 0], CLIP[:, 1]
dim(g4((xs.min(), ys.max())), g4((xs.max(), ys.max())), f"{np.ptp(xs):.0f}", -24)
dim(g4((xs.max(), ys.max())), g4((xs.max(), ys.min())), f"{np.ptp(ys):.0f}", 34, True)
label(2240, 1010, "barb", *g4((xs.max()-3, 146))[0], "l", size=13)
label(2240, 1180, "spring arm", *g4((107.5, 118))[0], "l", size=13)

# --- row 3
f = flat(110, 560, 2.85); text(110, 735, "Side runner (one of a mirrored pair)", 19, bold=True)
shape(f(RUNNER), LIGHT, 1.9); ribbon(f(RZIG), 1.5*2.85, LIGHT, 2)
dim(f((0, 6)), f((RL, 6)), "136", -30); dim(f((0, 9)), f((0, 38)), "29", -26, True)
text(*(f((6, 23.5))[0]), "front", 13, color="#6d675f"); text(*(f((88, 23.5))[0]), "back", 13, color="#6d675f")

f = flat(660, 560, 2.85); text(660, 735, "Drawer from the side", 19, bold=True)
shape(f([(0, 3), (DL, 3)] + SIDEWALL[::-1]), "#77716a", 1.9)
shape(f(box(0, 12, 44, 33)), "#a59e94", 1.3); shape(f(box(44, 10, 114, 35)), "#b3aca1", 1.4)
shape(f(box(-FT, 0, 0, U)), LIGHT, 1.5)
dim(f((44, 3)), f((114, 3)), "thick part 70", -34); dim(f((DL, 3)), f((DL, 37)), "34", 26, True)

f = flat(1240, 560, 2.85); text(1240, 735, "Drawer front wall, without the plate", 19, bold=True)
shape(f([(-5, 12), (0, 12), (0, 33), (-5, 33)]), "#b3aca1", 1.2); shape(f([(DW, 12), (DW+5, 12), (DW+5, 33), (DW, 33)]), "#b3aca1", 1.2)
for m in (False, True):
    shape(f(mirror(FRONTWALL, DW) if m else FRONTWALL), "#77716a", 1.8)
    shape(f(ring(DW-15.5 if m else 15.5, 23.5, 1.8)), PAPER, 1)
stroke(f([(50, 3), (85, 3)]), 1.3)
dim(f((0, 3)), f((DW, 3)), "135", -34)
label(1780, 600, "curved to clear\nthe knob disc", *f((92, 23.5))[0], "l", size=13)

f = flat(1985, 560, 2.75); text(1985, 735, "Back panel", 19, bold=True)
shape(f(PANEL), ORANGE, 1.8)
for h in PANELHOLES:
    shape(f(h), PAPER, 1.4)
for a0 in (23.5, 34, 83.5, 94):
    stroke(f([(a0, 3.5), (a0, 9.5), (a0+2.7, 9.5), (a0+2.7, 4), (a0+5.4, 4), (a0+5.4, 9.5), (a0+8, 9.5), (a0+8, 3.5)]), 1.1, wob=.2, passes=1)
dim(f((0, 3)), f((126, 3)), "126, about 5.5 thick", -30)

# --- row 4
text(110, 440, "Module heights", 19, bold=True)
x = 120
for n, h in ((1, 47), (2, 95), (4, 191)):
    k = 1.45; f = flat(x, 80, k)
    shape(f(rrect(0, 0, W, h, R)), LIGHT, 1.8)
    for i in range(n):
        for q in HOLES:
            shape(f(q + [0, 48*i]), DARK, 1.1)
    dim(f((W, 0)), f((W, h)), str(h), 24, True)
    text(*(f((KX, -14))[0]), f"{n}U", 16, "center", bold=True)
    x += 310
f = flat(1150, 130, 5.2); text(1130, 440, "How two modules grip, cut across the rails", 19, bold=True)
up = [(8, 34), (8, 22), (22.4, 22), (21.2, 17), (25.5, 17), (25.5, 22), (30.7, 22), (30.7, 18), (35.5, 18), (35.5, 22), (39.9, 22), (38.2, 17), (47, 17), (47, 22), (66, 22), (66, 34)]
lo = [(8, 3), (8, 16), (26.2, 16), (26.2, 20.2), (30.2, 20.2), (30.2, 16.6), (36, 16.6), (36, 20.2), (39.0, 20.2), (37.4, 16), (66, 16), (66, 3)]
shape(f(up), SIDE, 1.8); shape(f(lo), LIGHT, 1.8)
text(*(f((10, 28))[0]), "module above", 14); text(*(f((10, 9))[0]), "module below", 14)
label(1530, 330, "Slanted edges: modules\nslide together but\ncannot lift apart", *f((38.9, 18.4))[0], "l", size=14)
label(1530, 175, "Locating bar sits in the\nslit behind the hook", *f((33, 18.2))[0], "l", size=14)
text(1860, 440, "Seen but not measurable", 19, bold=True)
text(1860, 300, "- wall thickness inside the shell\n- slot depth for the oval\n- angle of the slanted edges\n- print clearances between parts\n- what the small square sockets\n  at the shell mouth are for", 14)
text(2340, 30, "Scale: 42 mm grid and 48 mm between openings.  2U and 4U heights are the maker's published figures", 12, "right", color="#6d675f")
fig.savefig(OUT / "sketch_v2_parts.png", facecolor=PAPER); plt.close(fig)
