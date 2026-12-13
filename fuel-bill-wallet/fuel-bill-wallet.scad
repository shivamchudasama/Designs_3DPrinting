// === DESCRIPTION ===
// Fuel bill wallet: a pocket-wallet-sized hinged case that keeps fuel bills
// together in a car's armrest cavity until the reimbursement claim.
// It lies loose in the cavity. Loads: hand forces and cabin heat only.
//
// Design decisions:
//   - Prints open and flat as ONE piece: both halves are the same height, so
//     both outer faces sit on the bed and the hinge prints already assembled.
//   - The hinge has 45-degree cones instead of a pin: no hardware, no supports.
//   - The hook snaps over a long leaf in front of the base. The leaf bends
//     within the layers, so it does not split like an upright printed clip.
//     Both sides of the snap are 45 degrees: pull the tab up to open.
//   - A tongue inside the lid's front edge limits hinge play at the hook.
//   - The spring strip is a separate part, printed on edge for the same reason.
//     To fit it: push one end fully into its side slot, arch the strip upwards,
//     then let the other end snap in. Push a tab from outside to remove it.
//     It holds a stack up to about 5.5 mm; without it, both halves are free.
//
// Terminology -> code:
//   "the case"      -> case_w, case_d, half_h, half_shell()
//   "hinge"         -> hinge_*, cone_*, knuckle()
//   "hook" / "tab"  -> arm_*, hook_arm()
//   "leaf"          -> leaf_*, latch_leaf()
//   "snap strength" -> snap_overlap
//   "spring strip"  -> strip_*, spring()
//   "thumb notch"   -> notch_*
//
// Common modifications:
//   Bigger bills     -> bill_w, bill_d (asserts say if case_w / case_d must grow)
//   More bills       -> half_h and strip_z together (raises both halves)
//   Hook too stiff   -> snap_overlap down 0.1 at a time (or leaf_free up)
//   Hook too loose   -> snap_overlap up 0.1 at a time
//   Hinge fused      -> hinge_clear up 0.05 at a time
//
// Overall: 120 x 200 mm printed open, 16.7 high; about 120 x 107 x 20 closed.
//   Fits the Bambu Lab H2D (325 x 320 x 320, one nozzle).
// Design review: 2026-12-14, claude-sonnet-5-5
// Coordinates: X along the hinge, hinge axis at Y=0, Z up from the bed.
//   Base is at +Y, lid at -Y. Closing turns the lid 180 degrees about the axis.
// Animated model: fuel-bill-wallet.glb, from fuel-bill-wallet.motion.json. Update its
//   pivots and bend box if the hinge, leaf or strip positions change.
// NOTE: modelled in print orientation (open). View "assembly" shows it closed.

// === PRINT SETTINGS ===
// Material: ASA (cabin heat); PETG is the second choice. Not PLA.
// Layer height: 0.2 mm
// Walls: 4
// Infill: 20% gyroid
// Supports: none
// Brim: outer only (large flat ASA part)
// Orientation: as modelled
// Notes: print "test_parts" first; it has the real hinge and hook.

// === PARAMETERS ===
part = "all"; // "all", "case_parts", "spring", "plate_all", "test_parts", "assembly", "assembly_open", "section_latch", "section_hinge", "check_base", "check_lid", "view_spring_fitted", "view_bills", "clash_closed", "clash_5", "clash_15", "clash_45", "clash_90", "clash_135", "clash_open", "clash_spring", "clash_test"

nudge = [0, 0, 0];    // test only: pushes the closed lid in clash_closed; a hit proves it is held

nozzle_diameter = 0.4;
layer_height    = 0.2;

// Contents
bill_w = 100;         // longest bill side after folding
bill_d = 76;          // other side

// Case
case_w   = 120;       // along the hinge
case_d   = 88;        // front to back, without hinge and hook
half_h   = 10;        // height of each half
floor_t  = 1.6;
corner_r = 6;
edge_ch  = 1;         // chamfer on the bed edges (also covers elephant foot)

// Clearances per side (starting points, not yet measured on this printer)
fit_clear   = 0.15;   // tongue and spring tabs
hinge_clear = 0.30;   // hinge cones, normal to the surface
hinge_gap   = 0.40;   // between knuckle faces
seam_gap    = 0.20;   // between the closed halves

// Hinge
hinge_r      = 4;
hinge_offset = 4.5;   // axis to case back wall
knuckle_w    = 18;
cone_r       = 2.6;   // cone radius at the knuckle face
cone_h       = 2.0;

// Hook and leaf
snap_overlap = 0.7;   // how far the leaf must bend to pass the hook
bump_h       = 0.95;  // height of each snap bump
leaf_free    = 62;    // bending length of the leaf
leaf_gap     = 2.2;   // space behind the leaf
leaf_end     = 3;     // solid block at each leaf end
leaf_fillet  = 1;     // rounds the inner corners where the leaf bends
leaf_bump_w  = 14;    // narrower than the arm, so the snap stays centred
leaf_bump_z  = 6.6;   // height of the leaf's bump above the bed
arm_w        = 24;
arm_tip_z    = 3.5;   // finger room under the tab when closed on a table
tab_out      = 3.0;   // how far the pull tab flares out

// Tongue
tongue_w = 50;
tongue_h = 1.8;       // above the lid rim

// Thumb notch
notch_r = 8;
notch_x = 43;         // from the case centre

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
leaf_t  = extrusion_width * 3;   // 1.35
arm_t   = extrusion_width * 6;   // 2.70
tongue_t = extrusion_width * 3;
strip_t = extrusion_width * 3;
fudge   = 0.01;
$fn     = $preview ? 32 : 64;

axis_z   = half_h + seam_gap/2;
inner_w  = case_w - 2*wall;
inner_d  = case_d - 2*wall;
// "u" = distance outwards from the front wall
leaf_out = leaf_gap + leaf_t;
latch_space = 2*bump_h - snap_overlap;      // leaf face to arm face
arm_in   = leaf_out + latch_space;
arm_out  = arm_in + arm_t;
leaf_h   = half_h - 0.4;
barb_z   = leaf_bump_z - snap_overlap - 0.2; // hook bump height, closed
strip_free = inner_w - 2*strip_slack;
strip_low  = strip_z - strip_t/2 - strip_sag;
stack_max  = strip_z - strip_t/2 - floor_t;   // strip is flat at this stack height
strip_grow = pow(PI*strip_sag, 2)/(4*strip_free); // extra length when pressed flat
// Fitting the strip: one end pushed in to its shoulder, the other must clear the wall by 0.2
fit_short  = strip_tuck - strip_slack + 0.2;
fit_arch   = sqrt((strip_grow + fit_short)*4*strip_free)/PI;        // upward arch needed
fit_strain = (strip_sag + fit_arch)/2*pow(2*PI/strip_free, 2)*strip_t/2;
printed_d = 2*(hinge_offset + case_d) + leaf_out + bump_h + arm_out + tab_out;

// Estimates only (ASA modulus 2000 MPa, friction 0.35, leaf fixed at both ends)
leaf_eff    = leaf_free - leaf_bump_w;
leaf_strain = 12*snap_overlap*leaf_t/pow(leaf_eff, 2);
leaf_force  = 192*2000*(leaf_h*pow(leaf_t, 3)/12)/pow(leaf_eff, 3)*snap_overlap;
echo(inner = [inner_w, inner_d, 2*(half_h - floor_t)], printed_d = printed_d,
     closed_d = hinge_r + hinge_offset + case_d + arm_out + tab_out);
echo(leaf_strain_pct = 100*leaf_strain, open_force_N_estimate = leaf_force*tan(45 + atan(0.35)));

echo(stack_max = stack_max, fit_arch = fit_arch, fit_strain_pct = 100*fit_strain);

// === CONTRACTS ===
assert(inner_w >= bill_w + 4, "bill too wide: raise case_w");
assert(inner_d >= bill_d + tongue_t + fit_clear + 4, "bill too deep: raise case_d");
assert(snap_overlap > 2*fit_clear, "hook could let go within the tongue's play");
assert(bump_h < latch_space, "leaf bump touches the arm at rest");
assert(snap_overlap + bump_h < leaf_gap, "leaf bottoms out before the hook passes");
assert(leaf_strain < 0.01, "leaf bends too far for ASA");
assert(hinge_r < hinge_offset, "knuckles rub the opposite wall");
assert(cone_h - hinge_gap - 2*hinge_gap > 0.5, "cones could slip out sideways");
assert(hinge_r - (cone_r - hinge_gap + hinge_clear*sqrt(2)) >= 3*extrusion_width, "hinge socket wall under 3 lines");
assert(leaf_free/2 + leaf_end < notch_x - notch_r, "thumb notch cuts into the leaf");
assert(notch_x + notch_r < case_w/2 - corner_r, "thumb notch reaches the corner");
assert(strip_low >= floor_t, "strip presses into the floor");
assert(strip_tuck + strip_grow/2 < wall, "flattened strip sticks out of the side walls");
assert(stack_max >= 5.5, "strip leaves too little room for bills");
assert(fit_strain < 0.015, "strip must bend too far to be fitted");
assert(arm_tip_z + 1 < barb_z - bump_h, "hook bump runs into the tab");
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

// Bar standing on the bed in front of the base; bends in the XY plane
module latch_leaf(d) translate([0, hinge_offset + d, 0]) {
    l = leaf_free + 2*leaf_end;
    translate([-l/2, leaf_gap, 0]) cube([l, leaf_t, leaf_h]);
    for (s = [-1, 1]) translate([s*(leaf_free + leaf_end)/2 - leaf_end/2, -1, 0]) cube([leaf_end, leaf_out + 1, leaf_h]);
    for (s = [0, 1]) mirror([s, 0, 0]) translate([-leaf_free/2 - fudge, leaf_gap + fudge, 0]) linear_extrude(leaf_h)
        difference() { translate([0, -leaf_fillet]) square(leaf_fillet); translate([leaf_fillet, -leaf_fillet]) circle(leaf_fillet); }
    translate([-leaf_bump_w/2, leaf_out, leaf_bump_z]) rotate([90, 0, 90]) linear_extrude(leaf_bump_w)
        polygon([[-0.5, -bump_h], [0, -bump_h], [bump_h, 0], [0, bump_h], [-0.5, bump_h]]);
}

// Rigid arm on the lid. Profile is [u, height when closed], flipped into print position
module hook_arm(d) {
    function p(u, z) = [u, 2*axis_z - z];
    top = 2*axis_z;
    translate([0, hinge_offset + d, 0]) {
        translate([-arm_w/2, 0, 0]) rotate([90, 0, 90]) linear_extrude(arm_w) {
            polygon([p(-1, top - edge_ch), p(-1, axis_z + seam_gap/2), p(arm_in - 0.8, axis_z + seam_gap/2),
                     p(arm_in, axis_z + seam_gap/2 - 0.8), p(arm_in, arm_tip_z + 1), p(arm_in + 1, arm_tip_z),
                     p(arm_out + tab_out, arm_tip_z), p(arm_out + tab_out, arm_tip_z + 1),
                     p(arm_out, arm_tip_z + 1 + tab_out), p(arm_out, top - edge_ch), p(arm_out - edge_ch, top),
                     p(-1, top)]);
            polygon([p(arm_in + 0.5, barb_z - bump_h), p(arm_in, barb_z - bump_h), p(arm_in - bump_h, barb_z),
                     p(arm_in, barb_z + bump_h), p(arm_in + 0.5, barb_z + bump_h)]);
        }
    }
}

module tongue(d) translate([-tongue_w/2, hinge_offset + d - wall, 0]) {
    translate([0, -tongue_t - fit_clear, floor_t - fudge]) cube([tongue_w, tongue_t + fit_clear + 1, half_h - floor_t]);
    translate([0, 0, half_h - 1]) rotate([90, 0, 90]) linear_extrude(tongue_w)
        polygon([[-tongue_t - fit_clear, 0], [-fit_clear, 0], [-fit_clear, tongue_h + 0.5], [-fit_clear - 0.5, tongue_h + 1], [-tongue_t - fit_clear, tongue_h + 1]]);
}

module base(w = case_w, d = case_d, n = 5, full = true) {
    difference() {
        half_shell(w, d);
        if (full) {
            translate([notch_x, hinge_offset + d + fudge, half_h + 1]) rotate([90, 0, 0]) cylinder(r = notch_r, h = wall + 2*fudge);
            for (s = [-1, 1]) translate([s*(w/2 - wall/2) - wall, hinge_offset + strip_y - 0.25, strip_z - strip_t/2 - fit_clear])
                cube([2*wall, strip_tab + 0.5, strip_t + fit_clear + 0.25]);  // top gets 0.25: it is a bridge
        }
    }
    hinge(n, true);
    latch_leaf(d);
}
module lid(w = case_w, d = case_d, n = 5) mirror([0, 1, 0]) {
    half_shell(w, d);
    hinge(n, false);
    hook_arm(d);
    tongue(d);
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
module coloured(a) { color("#3d4a5c") base(); color("#e8833a") lid_at(a); color("#f5c542") spring_fitted(); }
module test_base() base(80, 20, 3, false);
module test_lid(a) lid_at(a, 80, 20, 3);

// === ASSEMBLY / RENDER ===
if (part == "all" || part == "case_parts") { base(); lid(); }
if (part == "spring") spring();
if (part == "plate_all") { base(); lid(); translate([0, hinge_offset + case_d + 22, 0]) spring(); }
if (part == "test_parts") { test_base(); test_lid(180); }
if (part == "assembly") coloured(0);
if (part == "assembly_open") { coloured(110); bills(); }
if (part == "section_latch") intersection() { coloured(0); translate([0, 70, -1]) cube([4, 60, 40]); }
if (part == "section_hinge") intersection() { union() { color("#3d4a5c") base(); color("#e8833a") lid(); } translate([-50, -20, -1]) cube([60, 40, axis_z + 1]); }
if (part == "check_base") base();
if (part == "check_lid") lid();
if (part == "view_spring_fitted") spring_fitted();
if (part == "view_bills") bills();
if (part == "clash_closed") intersection() { base(); translate(nudge) lid_at(0); }
if (part == "clash_5") intersection() { base(); lid_at(5); }
if (part == "clash_15") intersection() { base(); lid_at(15); }
if (part == "clash_45") intersection() { base(); lid_at(45); }
if (part == "clash_90") intersection() { base(); lid_at(90); }
if (part == "clash_135") intersection() { base(); lid_at(135); }
if (part == "clash_open") intersection() { base(); lid_at(180); }
if (part == "clash_spring") intersection() { spring_fitted(); union() { base(); lid_at(0); } }
if (part == "clash_test") intersection() { test_base(); test_lid(0); }
