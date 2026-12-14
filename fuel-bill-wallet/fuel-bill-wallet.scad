// === DESCRIPTION ===
// Fuel bill wallet: a pocket-wallet-sized hinged case that keeps fuel bills
// together in a car's armrest cavity until the reimbursement claim.
// It lies loose in the cavity. Loads: hand forces and cabin heat only.
//
// Design decisions:
//   - Prints open and flat as ONE piece: both halves are the same height, so
//     both outer faces sit on the bed and the hinge prints already assembled.
//   - The hinge has 45-degree cones instead of a pin: no hardware, no supports.
//   - One pair of 5 x 2 mm magnets at the middle of the front edge holds it shut,
//     so no plastic has to flex. They go in during a print pause and the last
//     two layers seal them in. Each pocket is a solid post, joined to the wall.
//   - Tongues inside the lid's front edge keep the halves lined up, so the
//     magnets stay face to face despite the hinge play.
//   - The spring strip is a separate part, printed on edge for the same reason.
//     To fit it: push one end fully into its side slot, arch the strip upwards,
//     then let the other end snap in. Push a tab from outside to remove it.
//     It holds a stack up to about 5.5 mm; without it, both halves are free.
//
// Terminology -> code:
//   "the case"      -> case_w, case_d, half_h, half_shell()
//   "hinge"         -> hinge_*, cone_*, knuckle()
//   "magnet post"   -> magnet_*, post_*, magnet_post()
//   "tongues"       -> tongue_*, tongues()
//   "spring strip"  -> strip_*, spring()
//   "thumb notch"   -> notch_*
//
// Common modifications:
//   Bigger bills     -> bill_w, bill_d (asserts say if case_w / case_d must grow)
//   More bills       -> half_h and strip_z together (raises both halves)
//   Other magnets    -> magnet_d, magnet_h
//   Holds too weakly -> magnet_h = 4 and stack two magnets in each half
//   Magnets loose    -> rib_bite up 0.05 at a time (down if they will not go in)
//   Hinge fused      -> hinge_clear up 0.05 at a time
//
// Overall: 120 x 189 mm printed open, 14.1 high; about 120 x 99 x 20 closed.
//   Fits the Bambu Lab H2D (325 x 320 x 320, one nozzle).
// Design review: 2026-12-14, claude-sonnet-5-5, on the earlier snap-hook version.
//   The magnet latch has passed the build checks only.
// Coordinates: X along the hinge, hinge axis at Y=0, Z up from the bed.
//   Base is at +Y, lid at -Y. Closing turns the lid 180 degrees about the axis.
// Animated model: fuel-bill-wallet.glb, from fuel-bill-wallet.motion.json. Update its
//   pivots and bend box if the hinge or strip positions change.
// NOTE: modelled in print orientation (open). View "assembly" shows it closed.

// === PRINT SETTINGS ===
// Material: ASA (cabin heat); PETG is the second choice. Not PLA.
// Layer height: 0.2 mm
// Walls: 4
// Infill: 20% gyroid
// Supports: none
// Brim: outer only (large flat ASA part)
// Orientation: as modelled
// Pause: before the layer that ends at 9.8 mm (already set in the .3mf files).
//   Let the two magnets snap together and mark the two faces that touch. Push one
//   into each post with its marked face UP, then resume. Wrong way up, they repel.
// Notes: print "test_parts" first; it has the real hinge, magnets and notch.

// === PARAMETERS ===
part = "all"; // "all", "case_parts", "spring", "plate_all", "test_parts", "assembly", "assembly_open", "section_magnet", "section_hinge", "check_base", "check_lid", "view_base", "view_lid", "view_spring_fitted", "view_bills", "view_magnet_base", "view_magnet_lid", "clash_closed", "clash_5", "clash_15", "clash_45", "clash_90", "clash_135", "clash_open", "clash_spring", "clash_test"

// check_base and check_lid leave the magnet pocket open: a sealed pocket is an inner
// shell, which the build check would count as a second body.
sealed = part != "check_base" && part != "check_lid";

nozzle_diameter = 0.4;
layer_height    = 0.2;

// Contents
bill_w = 100;         // longest bill side after folding
bill_d = 76;          // other side

// Case
case_w   = 120;       // along the hinge
case_d   = 90;        // front to back, without hinge
half_h   = 10;        // height of each half
floor_t  = 1.6;
corner_r = 6;
edge_ch  = 1;         // chamfer on the bed edges (also covers elephant foot)

// Clearances per side (starting points, not yet measured on this printer)
fit_clear   = 0.15;   // tongues, spring tabs and magnets
hinge_clear = 0.30;   // hinge cones, normal to the surface
hinge_gap   = 0.40;   // between knuckle faces
seam_gap    = 0.20;   // between the closed halves

// Hinge
hinge_r      = 4;
hinge_offset = 4.5;   // axis to case back wall
knuckle_w    = 18;
cone_r       = 2.6;   // cone radius at the knuckle face
cone_h       = 2.0;

// Magnets (one in each half)
magnet_d     = 5;
magnet_h     = 2;
magnet_room  = 0.2;   // above the magnet, so the nozzle clears it after the pause
magnet_cover = 0.4;   // plastic sealed over it
rib_bite     = 0.05;  // per side: how far the pocket ribs grip the magnet
rib_r        = 0.5;

// Tongues, one each side of the magnet post
tongue_x0 = 10;       // from the case centre
tongue_x1 = 25;
tongue_h  = 1.8;      // above the lid rim

// Thumb notch
notch_r = 8;
notch_side = 17;      // from its centre to the side of the case

// Spring strip
strip_w    = 14;
strip_sag  = 5.0;     // how far it bows down towards the bills
strip_z    = 7.8;     // height of its ends in the base
strip_y    = 26;      // from the back wall to its tabs
strip_tab  = 8;       // tab width
strip_tuck = 1.3;     // tab engagement in the side wall
strip_slack = 0.6;    // room at each end for the strip to flatten

// === DERIVED CONSTANTS ===
extrusion_width = nozzle_diameter * 1.125;
wall    = extrusion_width * 5;   // 2.25
tongue_t = extrusion_width * 3;
strip_t = extrusion_width * 3;
fudge   = 0.01;
$fn     = $preview ? 32 : 64;

axis_z   = half_h + seam_gap/2;
inner_w  = case_w - 2*wall;
inner_d  = case_d - 2*wall;
pocket_r   = magnet_d/2 + fit_clear;
post_wall  = extrusion_width*3;
post_r     = pocket_r + post_wall;
post_in    = 2*post_r - wall;               // how far the post reaches into the case
pocket_top = half_h - magnet_cover;         // pause when the print reaches this height
pocket_z   = pocket_top - magnet_room - magnet_h;
magnet_gap = 2*magnet_cover + seam_gap;     // between the magnet faces at most 2*magnet_room more
strip_free = inner_w - 2*strip_slack;
strip_low  = strip_z - strip_t/2 - strip_sag;
stack_max  = strip_z - strip_t/2 - floor_t;   // strip is flat at this stack height
strip_grow = pow(PI*strip_sag, 2)/(4*strip_free); // extra length when pressed flat
// Fitting the strip: one end pushed in to its shoulder, the other must clear the wall by 0.2
fit_short  = strip_tuck - strip_slack + 0.2;
fit_arch   = sqrt((strip_grow + fit_short)*4*strip_free)/PI;        // upward arch needed
fit_strain = (strip_sag + fit_arch)/2*pow(2*PI/strip_free, 2)*strip_t/2;
printed_d = 2*(hinge_offset + case_d);

echo(inner = [inner_w, inner_d, 2*(half_h - floor_t)], printed_d = printed_d,
     closed_d = hinge_r + hinge_offset + case_d);
echo(pause_before_layer_ending_at = pocket_top + layer_height, magnet_gap = [magnet_gap, magnet_gap + 2*magnet_room]);
echo(stack_max = stack_max, fit_arch = fit_arch, fit_strain_pct = 100*fit_strain);

// === CONTRACTS ===
assert(inner_w >= bill_w + 4, "bill too wide: raise case_w");
assert(inner_d >= bill_d + max(post_in, tongue_t + fit_clear) + 3.5, "bill too deep: raise case_d");
assert(abs(pocket_top/layer_height - round(pocket_top/layer_height)) < 1e-6, "pause height is not on a layer");
assert(magnet_cover >= 2*layer_height - 1e-6, "magnet cover under 2 layers");
assert(magnet_room >= layer_height - 1e-6, "nozzle may touch the magnet");
assert(pocket_z >= floor_t + 1, "magnets too tall for half_h");
assert(tongue_x0 > post_r + 1, "tongue touches the magnet post");
assert(hinge_r < hinge_offset, "knuckles rub the opposite wall");
assert(cone_h - hinge_gap - 2*hinge_gap > 0.5, "cones could slip out sideways");
assert(hinge_r - (cone_r - hinge_gap + hinge_clear*sqrt(2)) >= 3*extrusion_width, "hinge socket wall under 3 lines");
assert(notch_side - notch_r > corner_r, "thumb notch reaches the corner");
assert(case_w/2 - notch_side - notch_r > tongue_x1, "tongue blocks the thumb notch");
assert(strip_low >= floor_t, "strip presses into the floor");
assert(strip_tuck + strip_grow/2 < wall, "flattened strip sticks out of the side walls");
assert(stack_max >= 5.5, "strip leaves too little room for bills");
assert(fit_strain < 0.015, "strip must bend too far to be fitted");
assert(strip_tuck - strip_slack > 0.5, "strip can fall out when pushed to one side");
assert(strip_z + strip_t/2 + 0.25 < half_h - 1.2, "too little wall above the strip windows");

// === MODULES ===
module plate2d(w, d, r) translate([r, r]) offset(r) square([w - 2*r, d - 2*r]);

// Open tray, back wall at y=hinge_offset, front towards +Y, centred on X
module half_shell(w, d) translate([-w/2, hinge_offset, 0]) difference() {
    hull() {
        linear_extrude(fudge) offset(delta = -edge_ch) plate2d(w, d, corner_r);
        translate([0, 0, edge_ch]) linear_extrude(half_h - edge_ch) plate2d(w, d, corner_r);
    }
    translate([wall, wall, floor_t])
        linear_extrude(half_h) plate2d(w - 2*wall, d - 2*wall, corner_r - wall);
}

// Knuckle joined to the back wall; its underside is a 45-degree slope
module knuckle(len) {
    s = hinge_r*sqrt(2);
    translate([0, 0, axis_z]) rotate([90, 0, 90]) linear_extrude(len) {
        circle(hinge_r);
        intersection() {
            polygon([[-hinge_r/sqrt(2), -hinge_r/sqrt(2)], [hinge_offset + 1, -(hinge_offset + 1 + s)],
                     [hinge_offset + 1, -seam_gap/2], [0, -seam_gap/2], [-hinge_r/2, -seam_gap/2]]);
            translate([-hinge_r, -axis_z]) square([hinge_offset + 1 + hinge_r, axis_z]);
        }
    }
}
module xcone(x, dir, r, h) translate([x, 0, axis_z]) rotate([0, 90*dir, 0]) cylinder(r1 = r, r2 = r - h, h = h);

module hinge(n, base) {
    x0 = -n*knuckle_w/2;
    cut = hinge_clear*sqrt(2);
    for (i = [0:n-1]) if ((i % 2 == 0) == base) {
        a = x0 + i*knuckle_w + hinge_gap/2;
        b = a + knuckle_w - hinge_gap;
        if (base) difference() {
            translate([a, 0, 0]) knuckle(b - a);
            // sockets: the cone grown by hinge_clear, measured from the cone's own face
            if (i > 0)     xcone(a - hinge_gap,  1, cone_r + cut, cone_h + hinge_clear);
            if (i < n - 1) xcone(b + hinge_gap, -1, cone_r + cut, cone_h + hinge_clear);
        } else {
            translate([a, 0, 0]) knuckle(b - a);
            xcone(a + fudge, -1, cone_r, cone_h);
            xcone(b - fudge,  1, cone_r, cone_h);
        }
    }
}

// Post behind the front wall, with a pocket that opens upwards until it is sealed
module magnet_at(d) translate([0, hinge_offset + d - post_r, 0]) children();
module magnet_post(d) magnet_at(d) translate([0, 0, floor_t - fudge]) linear_extrude(half_h - floor_t + fudge) {
    circle(post_r);
    translate([-post_r, 0]) square([2*post_r, post_r - wall/2]);
}
module magnet_pocket(d) magnet_at(d) translate([0, 0, pocket_z]) linear_extrude((sealed ? pocket_top : half_h + fudge) - pocket_z) difference() {
    circle(pocket_r);
    for (a = [30, 150, 270]) rotate(a) translate([magnet_d/2 - rib_bite + rib_r, 0]) circle(rib_r, $fn = 24);
}
module magnet(d) magnet_at(d) translate([0, 0, pocket_z]) cylinder(d = magnet_d, h = magnet_h);

module tongues(d) for (s = [0, 1]) mirror([s, 0, 0]) translate([tongue_x0, hinge_offset + d - wall, 0]) {
    l = tongue_x1 - tongue_x0;
    translate([0, -tongue_t - fit_clear, floor_t - fudge]) cube([l, tongue_t + fit_clear + 1, half_h - floor_t]);
    translate([0, 0, half_h - 1]) rotate([90, 0, 90]) linear_extrude(l)
        polygon([[-tongue_t - fit_clear, 0], [-fit_clear, 0], [-fit_clear, tongue_h + 0.5], [-fit_clear - 0.5, tongue_h + 1], [-tongue_t - fit_clear, tongue_h + 1]]);
}

module base(w = case_w, d = case_d, n = 5, strip = true) {
    difference() {
        union() { half_shell(w, d); magnet_post(d); }
        magnet_pocket(d);
        translate([w/2 - notch_side, hinge_offset + d + fudge, half_h + 1]) rotate([90, 0, 0]) cylinder(r = notch_r, h = wall + 2*fudge);
        if (strip) for (s = [-1, 1]) translate([s*(w/2 - wall/2) - wall, hinge_offset + strip_y - 0.25, strip_z - strip_t/2 - fit_clear])
            cube([2*wall, strip_tab + 0.5, strip_t + fit_clear + 0.25]);  // top gets 0.25: it is a bridge
    }
    hinge(n, true);
}
module lid(w = case_w, d = case_d, n = 5) mirror([0, 1, 0]) {
    difference() {
        union() { half_shell(w, d); magnet_post(d); }
        magnet_pocket(d);
    }
    hinge(n, false);
    tongues(d);
}
// a = 180: as printed, a = 0: closed
module lid_at(a, w = case_w, d = case_d, n = 5)
    translate([0, 0, axis_z]) rotate([a - 180, 0, 0]) translate([0, 0, -axis_z]) lid(w, d, n);

// Printed on edge. Symmetric, so it fits either way round
module spring() {
    m = 60; L = strip_free;
    pts = [for (i = [0:m]) let(x = -L/2 + L*i/m) [x, -strip_sag*(1 + cos(360*x/L))/2]];
    up = [for (p = pts) p + [0, strip_t/2]];
    dn = [for (i = [m:-1:0]) pts[i] - [0, strip_t/2]];
    tab = strip_slack + strip_tuck;
    linear_extrude(strip_w) polygon(concat(up, dn));
    // tabs with chamfered tips to find the slots easily
    for (s = [0, 1]) mirror([s, 0, 0]) translate([L/2, 0, 0]) linear_extrude(strip_tab)
        polygon([[-1, -strip_t/2], [tab - 0.4, -strip_t/2], [tab, -strip_t/2 + 0.4], [tab, strip_t/2 - 0.4], [tab - 0.4, strip_t/2], [-1, strip_t/2]]);
}
module spring_fitted() translate([0, hinge_offset + strip_y + strip_tab, strip_z]) rotate([90, 0, 0]) spring();

module bills() color("#fbfbf5") for (i = [0:9]) translate([-bill_w/2 + i%2, hinge_offset + wall + 2 + i%3*0.7, floor_t + 0.02 + i*0.25]) cube([bill_w, bill_d, 0.15]);
module coloured(a) { color("#3d4a5c") base(); color("#e8833a") lid_at(a); color("#f5c542") spring_fitted();
    color("silver") { magnet(case_d); translate([0, 0, axis_z]) rotate([a - 180, 0, 0]) translate([0, 0, -axis_z]) mirror([0, 1, 0]) magnet(case_d); } }
module test_base() base(100, 20, 3, false);
module test_lid(a) lid_at(a, 100, 20, 3);

// === ASSEMBLY / RENDER ===
if (part == "all" || part == "case_parts") { base(); lid(); }
if (part == "spring") spring();
if (part == "plate_all") { base(); lid(); translate([0, hinge_offset + case_d + 22, 0]) spring(); }
if (part == "test_parts") { test_base(); test_lid(180); }
if (part == "assembly") coloured(0);
if (part == "assembly_open") { coloured(110); bills(); }
if (part == "section_magnet") intersection() { coloured(0); translate([0, 70, -1]) cube([14, 60, 40]); }
if (part == "section_hinge") intersection() { union() { color("#3d4a5c") base(); color("#e8833a") lid(); } translate([-50, -20, -1]) cube([60, 40, axis_z + 1]); }
if (part == "check_base") base();
if (part == "check_lid") lid();
if (part == "view_base") base();
if (part == "view_lid") lid();
if (part == "view_spring_fitted") spring_fitted();
if (part == "view_bills") bills();
if (part == "view_magnet_base") magnet(case_d);
if (part == "view_magnet_lid") mirror([0, 1, 0]) magnet(case_d);
if (part == "clash_closed") intersection() { base(); lid_at(0); }
if (part == "clash_5") intersection() { base(); lid_at(5); }
if (part == "clash_15") intersection() { base(); lid_at(15); }
if (part == "clash_45") intersection() { base(); lid_at(45); }
if (part == "clash_90") intersection() { base(); lid_at(90); }
if (part == "clash_135") intersection() { base(); lid_at(135); }
if (part == "clash_open") intersection() { base(); lid_at(180); }
if (part == "clash_spring") intersection() { spring_fitted(); union() { base(); lid_at(0); } }
if (part == "clash_test") intersection() { test_base(); test_lid(0); }
