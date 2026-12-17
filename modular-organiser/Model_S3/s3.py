"""Stackable drawer organiser, S3 size in 1F, 2F and 4F heights, for FDM printing.

Personal hobby rebuild of the released VAULT S3 module by USSA Design, from the figures and pictures on its
Kickstarter page (section 5.1 sizes, 4.7 lock x-ray, 3.1 exploded view, 6.2 newest prototypes with their sizes). Published: width 164.8, length 146,
heights 47 / 95 / 191, inside 35 / 83 / 179 x 134 x 125 mm. Features no picture shows are our own working design.

Axes: x across, y from the front (front plate y -9..0, shell 0.3..146.3), z up.   Run:  cad run s3.py
"""
import math

import build123d as bd
from cad import model

FIT = model.param("fit", 0.30, min=0.15, max=0.5, unit="mm")      # gap between sliding parts
PRESS = model.param("press", 0.10, min=0.0, max=0.25, unit="mm")  # gap where a part is tapped in

W, UH, KX, ZC = 164.8, 48.0, 82.4, 23.5
PT, S0, S1, GAP = 9.0, 0.3, 146.3, 5.0
WALL = 3.0
GREY, BLACK, ORANGE = "#d4d3cf", "#2d2d2f", "#ee7a22"


def top(n):
    return 47.0 + UH*(n - 1)


# ---------------------------------------------------------------- helpers
def poly(plane, pts):
    return plane * bd.make_face(bd.Polyline(*[(float(a), float(b)) for a, b in pts], close=True))


def plane_y(y):
    return bd.Plane((0, y, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))


def pz(pts, z0, z1):
    return bd.extrude(poly(bd.Plane.XY.offset(z0), pts), amount=z1 - z0, dir=(0, 0, 1))


def py(pts, y0, y1):
    return bd.extrude(poly(plane_y(y0), pts), amount=y1 - y0, dir=(0, 1, 0))


def px(pts, x0, x1):
    return bd.extrude(poly(bd.Plane((x0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0)), pts), amount=x1 - x0, dir=(1, 0, 0))


def box(x0, x1, y0, y1, z0, z1):
    return bd.Pos((x0+x1)/2, (y0+y1)/2, (z0+z1)/2) * bd.Box(x1-x0, y1-y0, z1-z0)


def rr_y(x0, x1, z0, z1, r, y0, y1):
    return bd.extrude(plane_y(y0) * bd.Pos((x0+x1)/2, (z0+z1)/2) * bd.RectangleRounded(x1-x0, z1-z0, r), amount=y1-y0, dir=(0, 1, 0))


def rr_x(y0, y1, z0, z1, r, x0, x1):
    f = bd.Plane((x0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0)) * bd.Pos((y0+y1)/2, (z0+z1)/2) * bd.RectangleRounded(y1-y0, z1-z0, r)
    return bd.extrude(f, amount=x1-x0, dir=(1, 0, 0))


def cyl_y(x, z, r, y0, y1):
    return bd.Pos(x, (y0+y1)/2, z) * bd.Rot(-90, 0, 0) * bd.Cylinder(r, y1-y0)


def mir(p):
    return bd.mirror(p, about=bd.Plane((KX, 0, 0), z_dir=(1, 0, 0)))


def both(p):
    return [p, mir(p)]


def half_turn(p):             # the knob and racks are the same after half a turn
    return bd.Pos(KX, 0, ZC) * bd.Rot(0, 180, 0) * bd.Pos(-KX, 0, -ZC) * p


def loft_z(p0, z0, p1, z1):
    return bd.loft([poly(bd.Plane.XY.offset(z0), p0), poly(bd.Plane.XY.offset(z1), p1)], ruled=True)


def done(p, label, color):
    solids = p.solids()
    assert len(solids) == 1, f"{label}: {len(solids)} separate bodies {[round(s.volume, 1) for s in solids]}"
    s = solids[0]
    s.label, s.color = label, color
    return s


def bar(pts, t):
    """Outline of a strip of width t along a smooth centre line."""
    l, r = [], []
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(i-1, 0)], pts[min(i+1, len(pts)-1)]
        dx, dy = b[0]-a[0], b[1]-a[1]
        n = math.hypot(dx, dy)
        l.append((x - dy/n*t/2, y + dx/n*t/2)); r.append((x + dy/n*t/2, y - dx/n*t/2))
    return l + r[::-1]


def arc(cx, cy, r, a0, a1, n=14):
    return [(cx + r*math.cos(math.radians(a0 + (a1-a0)*i/n)), cy + r*math.sin(math.radians(a0 + (a1-a0)*i/n))) for i in range(n+1)]


# ---------------------------------------------------------------- stacking joint
# Top: two latch plates at the back, hooked pads and ears at the front. Edges lean over by SL, so a module slides
# back 33 mm into them and cannot lift. The clip's barbs then snap behind the latch plates' teeth.
SL, RAIL_H, SLIDE = 1.2, GAP - .5, 33.0
XI = KX - 38.2                                       # inner edge of the left latch plate
PADS = (KX - 46, KX, KX + 46)
PAD_W, PY0, PY1 = 11.5, 8.0, 30.0
CATCH = 135.9                                        # face the barbs sit behind


def top_joint(h):
    up = [(KX-56, 99.3), (KX-54.5, 99.3), (XI, 112), (XI, CATCH), (KX-44, CATCH), (KX-44, CATCH+1.1), (KX-39, 142), (KX-41, 146.3), (KX-56, 146.3)]
    root = [(x - SL if x in (XI, KX-39) else x, y) for x, y in up]
    out = both(loft_z(root, h - .01, up, h + RAIL_H))
    for c in PADS:
        f = lambda w, y1: [(c-w+2, PY0), (c+w-2, PY0), (c+w, PY0+4), (c+w, y1), (c-w, y1), (c-w, PY0+4)]
        out.append(loft_z(f(PAD_W-SL, PY1), h - .01, f(PAD_W, PY1-RAIL_H), h + RAIL_H))
    e = lambda x, y1: [(4.2, 9), (x-2, 9), (x, 12), (x, y1), (4.2, y1)]
    out += both(loft_z(e(13-SL, 35), h - .01, e(13, 35-RAIL_H), h + RAIL_H))
    out += both(px([(132.8, h-.01), (144, h-.01), (144, h+1), (141, h+4), (135, h+4), (132.8, h+3)], KX-15.2, KX-12.8))   # alignment fins
    return out


def _spline(p, n=6):
    q, out = [p[0]] + p + [p[-1]], []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i-1:i+3]
        for k in range(n):
            t = k / n
            out.append(tuple(.5*(2*b[m] + (c[m]-a[m])*t + (2*a[m]-5*b[m]+4*c[m]-d[m])*t*t + (3*b[m]-a[m]-3*c[m]+d[m])*t**3) for m in (0, 1)))
    return out + [p[-1]]


def clip_outline():
    """Newest clip (81.3 mm wide), traced from the reel; the tongue is now the stem of a ring pull."""
    arch = _spline([(332, 210), (285, 216), (245, 238), (212, 270), (190, 310), (178, 350), (172, 390)])
    ubend = _spline([(172, 505), (169, 517), (161, 522), (153, 517), (150, 505)], 4)
    arm = [(150, 235), (152, 215), (198, 165), (200, 150), (188, 138), (133, 138), (125, 145), (125, 487), (63, 487), (96, 522)]
    foot = _spline([(128, 551), (150, 558), (165, 558), (182, 548), (190, 528)], 4)
    inner = _spline([(190, 390), (195, 350), (207, 312), (225, 282), (248, 260), (268, 254), (285, 258), (297, 272), (299, 292)])
    left = [(KX - (332 - x)*.625/4.11, (900 + .625*y - 607.5)/4.11 - 9) for x, y in arch + ubend + arm + foot + inner]
    left += [(KX - 9.4, 136), (KX - 9.4, 140), (KX, 140)]
    return left + [(2*KX - x, y) for x, y in left[-2:0:-1]]


RING_Y = 143.0


def clip_shape():
    z0, z1 = -GAP + .1, 0
    c = pz(clip_outline(), z0, z1)
    c += bd.Pos(KX, RING_Y, (z0+z1)/2) * bd.Cylinder(11.5, z1-z0)
    c -= bd.Pos(KX, RING_Y, 0) * bd.Cylinder(5.5, 30)
    return done(c, "clip", ORANGE)


def under_edge(h):            # leaning edge of the module above, h over the lower module's top face; from XI
    return XI - SL + SL*h/RAIL_H + FIT


def under_joint():
    m = lambda x: 2*KX - x
    t, r = under_edge(0), under_edge(GAP)
    frame = loft_z([(r, 132.8), (r, 83.5), (r+3, 80.7), (m(r)-3, 80.7), (m(r), 83.5), (m(r), 132.8)], .01,
                   [(t, 127.8), (t, 83.5), (t+3, 80.7), (m(t)-3, 80.7), (m(t), 83.5), (m(t), 127.8)], -GAP)
    k = lambda d: KX - d
    inner = [(k(11.6), 86.2), (k(27.5), 97.9), (k(29.1), 97.9), (k(29.1), 150)]
    frame -= pz(inner + [(m(x), y) for x, y in inner[::-1]], -GAP-1, 0)
    pocket = bd.offset(poly(bd.Plane.XY.offset(-GAP-1), clip_outline()), amount=PRESS, kind=bd.Kind.INTERSECTION)
    frame -= bd.extrude(pocket, amount=GAP+1, dir=(0, 0, 1))
    stops = both(px([(126.8, .01), (129.3, -4), (132.0, -4), (132.4, .01)], KX-15.4, KX-12.6))   # meet the fins at the end of the slide
    out = list(frame.solids()) + stops
    c = FIT                                                                  # pads that tuck under the hooked pads of the module below
    for a, b in [(13, PADS[0]-PAD_W), (PADS[0]+PAD_W, PADS[1]-PAD_W)]:
        f = lambda s, y1: [(a+c-s, PY0), (b-c+s, PY0), (b-c+s, y1-4), (b-c+s-2, y1), (a+c-s+2, y1), (a+c-s, y1-4)]
        lo, hi = SL, SL - SL*GAP/RAIL_H                                      # wide at the bottom, narrow at the top
        out += both(loft_z(f(hi, PY1), .01, f(lo, PY1-GAP), -GAP+.1))
    return out


# ---------------------------------------------------------------- shell
KEY_Y = 42.3                                          # middle of the side slots
COLLAR = 46.0
RH, RM = 13.6, 11.2                                    # runner half heights: outer tongue, inner body
RACK_Z0, RACK_Z1 = 10.8, 16.3                         # racks, measured from the knob's height
CAM_Y0, CAM_Y1 = 6.6, 11.0


def shell_shape(n=1):
    h = top(n)
    body = rr_y(0, W, 0, h, 8, S0, S1)
    collar = rr_y(0, W, 0, h, 1.5, S0, COLLAR)                               # square shoulders at the front, sloping back
    # shoulders fade out along a 45 degree cut
    cut = [px([(COLLAR, zz), (COLLAR+20, zz + d*20), (COLLAR+20, zz)], -1, W+1) for zz, d in ((h, -1), (0, 1))]
    slope = rr_y(0, W, 0, h, 1.5, COLLAR-.5, COLLAR+7.0)
    for q in cut:
        slope -= q
    skirt = px([(S0, 4), (S0, -GAP+.3), (COLLAR, -GAP+.3), (COLLAR+9, 4)], 0, 3.4)
    s = body.fuse(collar, slope, *both(skirt))
    s -= rr_y(WALL, W-WALL, WALL, h-WALL, 3, S0-1, S1-2.0)
    add = []
    for sg in (1, -1):                                                       # brackets that hold the runner's outer edge
        z = lambda v: ZC + sg*v
        add += both(py([(WALL-.5, z(RH+FIT)), (7.2, z(RH+FIT)), (7.2, z(RM+FIT)), (9.2, z(RM+FIT)), (9.2, z(RH+FIT+2)), (WALL-.5, z(RH+FIT+2))], 7.0, S1-1))
    # ribs the locked racks sit behind: top rack to the left, bottom rack to the right
    rib = box(WALL-.5, 11.8, S0, 1.9, ZC+RH+.4, ZC+RACK_Z1+1)
    add += [rib, half_turn(rib)]
    # stiffening band under the roof behind the mouth, in the room above the drawer's walls, for lifting by the handle
    add.append(px([(12.2, h-WALL+.5), (12.2, h-WALL-2.2), (40, h-WALL-2.2), (42.7, h-WALL+.5)], WALL-.5, W-WALL+.5))
    for k in range(1, n):                                                    # ribs that keep a tall drawer upright
        add += both(py([(WALL-.5, k*UH+28.5), (WALL, k*UH+28.5), (11.9, k*UH+34.5), (11.9, k*UH+37), (WALL, k*UH+43), (WALL-.5, k*UH+43)], S0, S1-1))
    s = s.fuse(*add)
    s -= box(KX-11, KX+11, CAM_Y0-.4, CAM_Y1+.4, ZC-22.4, ZC-19)             # slots the oval turns into
    if n == 1:
        s -= box(KX-11, KX+11, CAM_Y0-.4, CAM_Y1+.4, ZC+19, ZC+22.4)
    for k in range(n):
        z = ZC + UH*k
        for x in (KX-47.9, KX+47.9):
            s -= cyl_y(x, z, 11.6, S1-6, S1+1)
        s -= rr_y(KX-25.2, KX+25.2, z-12, z+12, 11.9, S1-6, S1+1)
        for q in both(rr_x(KEY_Y-7.5, KEY_Y+7.5, z-3.5, z+3.5, 3.45, -1, WALL+.5)):
            s -= q
    s = s.fuse(*top_joint(h), *under_joint())
    return done(s, "shell", GREY)


# ---------------------------------------------------------------- runner, slide bar, key
RL, RY0, RX0, RX1 = 143.4, 0.5, WALL + .3, 12.0
WEB, TONGUE = RX0 + 1.6, 6.9
SLOT0, SLOT1 = 34.3, 132.6                            # groove for the key, along the runner
BAR_STEP, BAR_END = 62.5, 139.0
BAR_F, BAR_N, BAR_T = 8.2, 7.0, 8.0                   # bar half heights: outer face, neck, foot in the drawer


def runner_shape():
    z = lambda v: ZC + v
    r = rr_x(0, RL, z(-RH), z(RH), 2.5, RX0, TONGUE) + rr_x(0, RL, z(-RM), z(RM), 2.5, RX0, RX1)
    g = [(WEB, BAR_F+FIT), (11.0, BAR_N+FIT), (RX1+1, BAR_N+FIT)]
    r -= py([(x, z(v)) for x, v in g] + [(x, z(-v)) for x, v in g[::-1]], -1, RL+1)
    r -= rr_x(SLOT0, SLOT1, z(-3.4), z(3.4), 3.35, RX0-1, WEB+1)
    cut = lambda y0, y1, z0, z1: box(RX0-1, WEB+.2, y0, y1, z(z0), z(z1))     # springy finger at the front
    r -= cut(2, 23, -6, -5) + cut(2, 23, 5, 6) + cut(2, 3, -6, 6)
    r = r.fuse(pz([(WEB-.4, 3.4), (WEB, 3.4), (WEB+1.4, 6.6), (WEB+1.4, 8.0), (WEB-.4, 8.0)], z(-4.6), z(4.6)))
    return done(bd.Pos(0, RY0, 0) * r, "runner", GREY)


DX, DW = 12.4, 140.0
BAR_D = 3.0                                           # how deep the bar sits in the drawer's side


def bar_shape():
    z = lambda v: ZC + v
    prof = [(DX+BAR_D-.15, BAR_T), (DX, BAR_N), (11.0, BAR_N), (WEB+.3, BAR_F)]
    p = py([(x, z(v)) for x, v in prof] + [(x, z(-v)) for x, v in prof[::-1]], .2, BAR_END-.2)
    p -= box(WEB-1, WEB+2.0, -1, BAR_STEP, 0, 50)
    p -= pz([(WEB-1, BAR_END-6), (WEB+.3, BAR_END-6), (WEB+2, BAR_END+1), (WEB-1, BAR_END+1)], 0, 50)
    return done(p, "slide_bar", BLACK)


def key_shape():
    """Pushes in through the shell's side slot and rides in the runner's groove: the drawer's stop."""
    k = rr_x(KEY_Y-7.5+PRESS, KEY_Y+7.5-PRESS, ZC-3.5+PRESS, ZC+3.5-PRESS, 3.3, 0.2, WALL)
    k += rr_x(KEY_Y-7.2, KEY_Y+7.2, ZC-3.0, ZC+3.0, 2.95, WALL-.5, WEB-.2)
    return done(k, "key", ORANGE)


# ---------------------------------------------------------------- knob, racks, springs
M, TEETH = 1.2, 20                                    # gear: pitch radius 12 mm, so a quarter turn moves a rack 18.85 mm
RP = M*TEETH/2
PITCH = math.pi*M
STROKE = math.pi/2*RP


def gear_pts(backlash=.22):
    """Involute gear with a tooth gap straight up and straight down."""
    rb, rt, rr = RP*math.cos(math.radians(20)), RP + M, RP - 1.25*M
    inv = lambda a: math.tan(a) - a
    half = math.pi/2/TEETH - backlash/2/RP + inv(math.radians(20))
    flank = []
    for i in range(7):
        r = max(rb, rr) + (rt - max(rb, rr))*i/6
        flank.append((r, half - inv(math.acos(min(1, rb/r)))))
    out = []
    for k in range(TEETH):
        c = math.pi/2 + (k + .5)*2*math.pi/TEETH
        side = [(rr, flank[0][1])] + flank
        out += [(r*math.cos(c - a), r*math.sin(c - a)) for r, a in side] + [(r*math.cos(c + a), r*math.sin(c + a)) for r, a in side[::-1]]
    return [(KX + x, ZC + z) for x, z in out]


def rack_pts(x0, x1, t0, t1, grow=0.0):
    """Upper rack seen from the front, drawn with the drawer unlocked; teeth between t0 and t1 point down."""
    tip, root, back = RP - M - grow, RP + 1.25*M - grow, RACK_Z1 + grow
    w = lambda d: PITCH/4 - .05 + grow*.8 + math.tan(math.radians(20))*(RP - d)*-1     # half width of a tooth at height d
    pts = [(x0, back), (x0, root)]
    k = math.ceil((t0 - KX)/PITCH)
    while KX + k*PITCH <= t1:
        c = KX + k*PITCH
        pts += [(c - w(root), root), (c - w(tip), tip), (c + w(tip), tip), (c + w(root), root)]
        k += 1
    return [(x, ZC + z) for x, z in pts + [(x1, root), (x1, back)]]


RACK_X0, RACK_X1 = 27.6, 147.4


def rack_shape():
    r = py(rack_pts(RACK_X0, RACK_X1, KX-10, KX+28), .2, 4.8)
    r -= box(RACK_X0-1, RACK_X0+5.5, -1, 2.2, 0, 60)                          # thin tongue that goes behind the shell's rib,
    r -= box(RACK_X0-1, RACK_X0+5.5, -1, 6, 0, ZC+RH+.35)                     # above the runner
    return done(r, "rack", ORANGE)


HOLE_R, DISC_R = 16.9, 35.75/2
GRIP_X, GRIP_Z = 11.4, 3.95


def knob_shape():
    """Drawn unlocked: oval and grip lie flat."""
    cam = bd.extrude(plane_y(CAM_Y0) * bd.Pos(KX, ZC) * bd.Ellipse(21.98, RP+M), amount=CAM_Y1-CAM_Y0, dir=(0, 1, 0))
    gap = py(rack_pts(KX-25, KX+25, KX-22, KX+22, grow=.3), CAM_Y0-1, CAM_Y1+1)   # toothed flanks let it pass between the racks
    cam = (cam & box(KX-30, KX+30, 0, 20, ZC-RP-.35, ZC+RP+.35)) - gap - half_turn(gap)
    k = cam + py(gear_pts(), -1.2, CAM_Y0 + .01)
    disc = cyl_y(KX, ZC, DISC_R, -6.2, -1.0)
    for a in range(4):
        t = math.radians(90*a)
        disc -= cyl_y(KX + (DISC_R+.1)*math.cos(t), ZC + (DISC_R+.1)*math.sin(t), 2.6, -7, 0)
    k = k + disc + cyl_y(KX, ZC, HOLE_R, -PT, -6.1)
    k += rr_y(KX-GRIP_X, KX+GRIP_X, ZC-GRIP_Z, ZC+GRIP_Z, 1.5, -PT-14.5, -PT+1)
    return done(k, "knob", BLACK)


def cap_shape():
    y1 = -PT - 3.5
    c = rr_y(KX-19.2, KX+19.2, ZC-6.5, ZC+6.5, 6.4, y1-12.5, y1)
    c = bd.chamfer(c.faces().sort_by(bd.Axis.Y)[0].edges(), .8)
    c -= rr_y(KX-GRIP_X-PRESS, KX+GRIP_X+PRESS, ZC-GRIP_Z-PRESS, ZC+GRIP_Z+PRESS, 1.5, y1-11.1, y1+1)
    c -= cyl_y(KX+13, ZC, 2.6, y1-13, y1-11.7)
    return done(c, "grip_cap", GREY)


BOLT, BOSS, FLAT = 52.4, 6.5, 4.0                      # screw position, post radius, and the post's flat side facing the knob


def spring_shape():
    """Newest spring: an open D-shaped notch sits on the front plate's post, then four thick pleats and a tapered one
    with a bump that drops into the knob's notches. Pleats, slots and notch are measured from the maker's pictures."""
    y0, y1, hz = -5.95, -.5, 18.65
    lo, hi = ZC-hz, ZC+hz
    t, pitch, slot, ro = 3.9, 6.0, 2.8, 4.95                                 # pleat, spacing, slot at the block, outer bend radius
    edge = KX - BOLT + FLAT                                                  # the block's front, level with the post's flat side
    xs = [edge + slot + t/2 + pitch*k for k in range(4)]
    x4 = KX - 19.85                                                          # last pleat, where it starts

    def bend(xa, xb, up):
        """Half ring joining two pleats."""
        c, z = (xa+xb)/2, (hi-ro if up else lo+ro)
        r = (xb-xa)/2
        ring = cyl_y(c, z, r+t/2, y0, y1) - cyl_y(c, z, r-t/2, y0-1, y1+1)
        return ring & (box(c-10, c+10, y0, y1, z, z+10) if up else box(c-10, c+10, y0, y1, z-10, z))

    block = rr_y(KX-62.45, edge, lo, hi, 2.5, y0, y1)
    block += rr_y(KX-62.45, xs[0]+t/2, lo, lo+12, 2.5, y0, y1) - box(edge, KX, y0-1, y1+1, lo+6, hi)
    block -= rr_y(edge, edge+slot, lo+t, hi+5, slot/2-.01, y0-1, y1+1)
    block -= cyl_y(KX-BOLT, ZC, BOSS+PRESS, y0-1, y1+1)
    tips = [e for e in block.edges().filter_by(bd.Axis.Y) if abs(e.center().X-edge) < .01 and abs(e.center().Z-ZC) < BOSS]
    assert len(tips) == 2, "the notch should open on the pleat side"
    block = bd.fillet(tips, .6)
    add = [box(x-t/2, x+t/2, y0, y1, lo+ro, hi-ro) for x in xs]
    add += [bend(xs[0], xs[1], True), bend(xs[1], xs[2], False), bend(xs[2], xs[3], True), bend(xs[3], x4, False),
            py([(x4-t/2, lo+ro), (KX-20.9, ZC+9), (KX-19.0, ZC+9), (x4+t/2, lo+ro)], y0, y1)]
    s = block.fuse(*add, cyl_y(KX-DISC_R-.15, ZC, 2.3, y0, y1))
    s -= cyl_y(KX, ZC, DISC_R+.25, y0-1, y1+1) - cyl_y(KX-DISC_R-.15, ZC, 2.3, y0-2, y1+2)
    return done(s, "spring", ORANGE)


# ---------------------------------------------------------------- front plate and label
def bolts(n):
    return [(x, z) for z in ([ZC] if n == 1 else [ZC, ZC + UH*(n-1)]) for x in (KX-BOLT, KX+BOLT)]


def engrave_ring(x, z, r=5.4):
    return cyl_y(x, z, r, -PT-1, -PT+.6) - cyl_y(x, z, r-.8, -PT-2, -PT+2)


LX1, LH, LD = 39.8, 10.25, 1.6


def label_outline(g=0.0):
    return [(1.2, ZC-LH+g), (LX1, ZC-LH+g)] + [(a, b) for a, b in arc(LX1, ZC, LH-g, -90, 90, 20)][1:-1] + [(LX1, ZC+LH-g), (1.2, ZC+LH-g)]


def plate_shape(n=1):
    h = top(n)
    p = rr_y(0, W, 0, h, 8, -PT, 0)
    p = bd.chamfer(p.faces().sort_by(bd.Axis.Y)[0].edges(), 2.8)
    for k in range(n):
        p -= rr_y(KX-62.7, KX+62.7, ZC-18.8+UH*k, ZC+18.8+UH*k, 2.5, -6.4, 1)
    p -= cyl_y(KX, ZC, DISC_R+.5, -6.4, 1)
    p -= cyl_y(KX, ZC, HOLE_R+.25, -PT-1, 0)
    for x, z in bolts(n):
        side = 1 if x < KX else -1                                           # the two posts that hold springs are D-shaped, flat towards the knob
        post = cyl_y(x, z, BOSS, -7, 0)
        p = p.fuse(post - box(*sorted((x+side*FLAT, x+side*10)), -6.4, 1, z-10, z+10) if z == ZC else post)
    p -= py(label_outline(), -PT-1, -PT+LD)                                  # nameplate slot
    marks = [engrave_ring(KX+28.2, ZC), box(KX+HOLE_R-.5, KX+23.2, -PT-1, -PT+.6, ZC-.4, ZC+.4), engrave_ring(KX+BOLT, ZC)]
    if n > 1:
        z = ZC + UH*(n-1)
        marks += [engrave_ring(KX, 51.5), box(KX-.4, KX+.4, -PT-1, -PT+.6, 56.5, h+1), box(KX-.4, KX+.4, -PT-1, -PT+.6, ZC+HOLE_R-.5, 46.5),
                  engrave_ring(KX-BOLT, z), engrave_ring(KX+BOLT, z)]
    for m in marks:
        p -= m
    for x, z in bolts(n):
        p -= cyl_y(x, z, 1.7, -6.0, 1)                                       # pilot for M4
    return done(p, "front_plate", GREY)


def label_shape():
    """Blank nameplate; add the text in the slicer."""
    s = py([(max(x, 2.9), z) for x, z in label_outline(PRESS)], -PT, -PT+LD-.1)
    return done(s, "label", GREY)


# ---------------------------------------------------------------- drawer
DZ0, FLOOR, D_IN0, D_IN1, DL = 3.6, 6.0, 6.2, 140.2, 142.4


def drawer_shape(n=1):
    up = UH*(n-1)
    zt, zf = 41.0 + up, 43.4 + up
    d = box(DX, DX+DW, 0, DL, DZ0, zt) - box(DX+7.5, DX+DW-7.5, D_IN0, D_IN1, FLOOR, zt+1)
    d += box(DX, DX+DW, 0, D_IN0, zt-1, zf)
    if n > 1:                                                                # thinner walls above the runners, full at both ends
        for q in both(px([(12, 41), (130, 41), (130, zt+3), (12, zt+3)], DX-1, DX+5.1)):
            d -= q
    # opening for the knob: wide in the middle for the oval, narrow above and below
    a, b, c = 23.2, 17.5, 10.6
    roof = [(KX+b, zf+1), (KX-b, zf+1)] if n == 1 else [(KX+b, 46.2), (KX, 46.2+b), (KX-b, 46.2)]
    d -= py([(KX-b, DZ0-1), (KX+b, DZ0-1), (KX+b, ZC-c-2), (KX+a, ZC-c), (KX+a, ZC+c), (KX+b, ZC+c+2)] + roof + [(KX-b, ZC+c+2), (KX-a, ZC+c), (KX-a, ZC-c), (KX-b, ZC-c-2)], -1, D_IN0+.01)
    d -= box(KX-b, KX+b, -1, CAM_Y1+.6, DZ0-1, FLOOR+.01)
    ch = box(DX-1, RACK_X1+1, -1, 5.0, ZC+RP-M-.3, ZC+RACK_Z1+FIT)           # channels the racks slide in
    d = d - ch - half_turn(ch)
    for x, z in bolts(n):
        d = d.fuse(cyl_y(x, z, 6, D_IN0-.5, D_IN0+2)) - cyl_y(x, z, 2.2, -1, D_IN0+3)
    z, e = (lambda v: ZC + v), FIT/2                                         # slots for the slide bars, open at the front
    slot = py([(DX-1, z(-BAR_N-e)), (DX, z(-BAR_N-e)), (DX+BAR_D, z(-BAR_T-e)), (DX+BAR_D, z(BAR_T+e)), (DX, z(BAR_N+e)), (DX-1, z(BAR_N+e))], -1, BAR_END)
    d = d - slot - mir(slot)
    for k in range(n):                                                       # openings in the back wall
        zz = ZC + UH*k
        d -= rr_y(KX-17.2, KX+17.2, zz-4.5, zz+4.5, 4.4, D_IN1-1, DL+1)
        for x in (KX-47.9, KX+47.9):
            d -= cyl_y(x, zz, 4.6, D_IN1-1, DL+1)
    cy = (D_IN0 + 5.2 + D_IN1)/2                                             # 10.5 mm grid for dividers
    pts = [p for p in bd.GridLocations(10.5, 10.5, 11, 12)]
    d -= bd.Compound(children=[bd.Pos(KX, cy, FLOOR-1) * p * bd.Cylinder(2.1, 8) for p in pts
                               if not (abs(p.position.X) < 20 and cy + p.position.Y < CAM_Y1 + 4)])
    return done(d, "drawer", BLACK)


# ---------------------------------------------------------------- assemblies
TRAVEL_BAR = BAR_STEP - (RY0 + 8.0)
TRAVEL_RUN = RY0 + SLOT1 - (KEY_Y + 7.2) - .05
FULL = TRAVEL_BAR + TRAVEL_RUN


def spin(p, t):
    return bd.Pos(KX, 0, ZC) * bd.Rot(0, -t, 0) * bd.Pos(-KX, 0, -ZC) * p


def solid(p):
    return bd.Solid(p.solids()[0].wrapped)


def module_parts(n=1, ext=0.0, turn=90.0):
    run = max(0.0, ext - TRAVEL_BAR)
    d, r, o, sl = bd.Pos(0, -ext, 0), bd.Pos(0, -run, 0), bd.Location(), STROKE*turn/90
    sh, dr, fp = (m().shape for m in SIZES[n])
    ru, ba, ke, ra, sp = (m().shape for m in (runner, slide_bar, key, rack, spring))
    out = []
    items = [(sh, o, "shell", GREY), (clip().shape, o, "clip", ORANGE), (ru, r, "runner_left", GREY), (solid(mir(ru)), r, "runner_right", GREY),
             (ba, d, "bar_left", BLACK), (solid(mir(ba)), d, "bar_right", BLACK), (dr, d, "drawer", BLACK), (fp, d, "front_plate", GREY),
             (label().shape, d, "label", GREY), (sp, d, "spring_left", ORANGE), (solid(mir(sp)), d, "spring_right", ORANGE),
             (solid(spin(knob().shape, turn)), d, "knob", BLACK), (solid(spin(grip_cap().shape, turn)), d, "grip_cap", GREY),
             (ra, d * bd.Pos(-sl, 0, 0), "rack_top", ORANGE), (solid(half_turn(ra)), d * bd.Pos(sl, 0, 0), "rack_bottom", ORANGE)]
    for k in range(n):
        items += [(ke, bd.Pos(0, 0, UH*k), f"key_left_{k+1}", ORANGE), (solid(mir(ke)), bd.Pos(0, 0, UH*k), f"key_right_{k+1}", ORANGE)]
    for part, loc, name, col in items:
        p = loc * part
        p.label, p.color = name, col
        out.append(p)
    return out


@model
def shell_1f():
    return shell_shape(1)


@model
def shell_2f():
    return shell_shape(2)


@model
def shell_4f():
    return shell_shape(4)


@model
def drawer_1f():
    return drawer_shape(1)


@model
def drawer_2f():
    return drawer_shape(2)


@model
def drawer_4f():
    return drawer_shape(4)


@model
def front_plate_1f():
    return plate_shape(1)


@model
def front_plate_2f():
    return plate_shape(2)


@model
def front_plate_4f():
    return plate_shape(4)


@model
def clip():
    return clip_shape()


@model
def runner():
    return runner_shape()


@model
def slide_bar():
    return bar_shape()


@model
def key():
    return key_shape()


@model
def rack():
    return rack_shape()


@model
def knob():
    return knob_shape()


@model
def grip_cap():
    return cap_shape()


@model
def spring():
    return spring_shape()


@model
def label():
    return label_shape()


SIZES = {1: (shell_1f, drawer_1f, front_plate_1f), 2: (shell_2f, drawer_2f, front_plate_2f), 4: (shell_4f, drawer_4f, front_plate_4f)}
SHARED = (clip, runner, slide_bar, key, rack, knob, grip_cap, spring, label)


@model
def open_1f():
    return bd.Compound(children=module_parts(1, FULL, 0), label="open_1f")


@model
def open_4f():
    return bd.Compound(children=module_parts(4, FULL, 0), label="open_4f")


@model
def tower():
    """Like the maker's S3 set: 4F at the bottom, then 2F, then 1F, all locked."""
    out, z = [], 0.0
    for n in (4, 2, 1):
        out.append(bd.Compound(children=[bd.Pos(0, 0, z) * p for p in module_parts(n, 0, 90)], label=f"module_{n}f"))
        z += top(n) + GAP
    return bd.Compound(children=out, label="tower")


if __name__ == "__main__":
    for m in SHARED + SIZES[1] + SIZES[2] + SIZES[4] + (open_1f, open_4f, tower):
        m()
