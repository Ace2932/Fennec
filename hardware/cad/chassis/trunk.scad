// =============================================================================
// NOVA chassis — DERIVED TRUNK (stock Nova-SM3 geometry, PRINTED holes)
// =============================================================================
// PRINT: PA6-CF, FLOOR-DOWN (floor slab on the bed, side walls rising, open
//   top) — ~~zero supports~~ supports ONLY under the 4 bottom end corners
//   since 2026-12-25: the SET 4 cuts hang 0..12 mm over the bed at 29-45 deg
//   (about 130 mm2 each). Paint them on; add a brim. The rest prints without,
//   as it did before. The alternative, open-side-down, would bridge the
//   whole floor slab across the top of the walls.
//   ⚠ SLICE trunk.stl, NOT a render of this file — the shipped part is built
//   by trunk_build.py (trimesh + manifold3d); OpenSCAD's boolean leaves 8
//   sliver triangles at the side-wall notch (see that file's docstring).
//
// SOURCED, not guessed (2026-08-07): the upstream project documents this.
// novaspotmicro.com/the-bones-body.html puts the frame in the "black bone
// framework" class — "moderate to high settings, for strength and for
// fasteners" — min layer 0.15, shell 0.8-1.2, infill 15-100% by part, and
// "most external surfaces face upward" with the only stated exceptions being
// the top/bottom covers (vertical) and MidArm covers (outside-down + support).
// The trunk is not an exception, hence floor-down.
//
// Those are PLA-era hobby numbers. NOVA's own PA6-CF process (4 walls / 40%
// infill / 0.2 layer) already exceeds "moderate to high" on strength, and
// load-analysis.md §6 measures every shell-side stress under 1 MPa, so there
// is no case for chasing 100% infill here. Material is PA6-CF because this is
// a deep-walled box (warp behaves) whose real demand is bolt bearing and
// creep resistance at the shoulder screws and the battery sandwich.
//
// Assembly note from the same upstream page: BLUE threadlock, never red —
// red is permanent and every joint on this part is meant to come apart.
// =============================================================================
// User decision (2026-07-10): KEEP the stock Nova-SM3 trunk GEOMETRY as-is
// (no shape redesign) but stop drilling it at assembly. This file imports
// the stock mesh unmodified and subtracts every fastener hole that the
// chassis lane's other parts currently document as "drill Ø_ at first
// assembly", so the printed part comes off the bed ready to bolt.
//
// Frame: SAME as the stock mesh / battery_pocket.scad / check_fit.py — z0 =
// floor bottom, +x = FRONT (stock "F" arrow), y = lateral.
//
// RETENTION for every hole below is a CLEARANCE bore only — the nut or
// heat-set lives in the MATING part, never on the trunk itself (verified
// per-hole against the source files; see each comment). That means every
// cut here is a plain (or countersunk) cylinder subtracted from the shell,
// no nut-trap geometry needed in this file.
//
// SOURCE PATH: the stock shell is VENDORED inside proj/, in the URDF's mesh
// folder, so a relative import reaches it and this file no longer depends on
// one laptop's checkout (#166). The comment that used to sit here argued the
// opposite — that original_body_files/ lives above proj/, so a relative path
// was "unreachable". That was true before the mesh was vendored; it is not
// now. The vendored copy is byte-identical to the root-repo original.
// OpenSCAD resolves this relative to THIS file, not the caller's cwd.
TRUNK_STL = "../../../ros2_ws/src/nova_description/meshes/SM3_Frame_ChassisTrunk.stl";

$fn = 48;
EPS = 0.05;

// -----------------------------------------------------------------------
// SET 1 — belly battery mount, 6x M3 clearance through the floor.
// Source: battery_pocket.scad BOSS_X=[-40,0,40], BOSS_Y=26.5, M3_CLEAR=3.4.
// "6x M3 x8 driven from INSIDE the trunk, through the 3.9 floor slab, into"
// a side-loaded nut trap carried in battery_pocket.scad's own rim-flange
// pads (AUD-1 top-flange mount) — the nut lives in battery_pocket, NOT
// here. Trunk just needs a straight Ø3.4 clearance bore; the CSK for the
// screw head is cut in floor_plate.scad (its own top z5.9), not the stock
// shell. Probed 2026-07-10 (probe_trunk.py): floor is solid z 0.00..3.90
// at all 6 XY, no pre-existing hole -- clean new cut.
// -----------------------------------------------------------------------
BATT_BOSS_X   = [-35, 0, 40];   // #68/#72 (2026-07-12): -x col -40->-35 (==
                                //  trunk_build.py BATT_BOSS_X / battery_pocket
                                //  BOSS_X / floor_plate BAT_X -- the built STL)
BATT_BOSS_Y   = 27.5;           // #72: was 26.5 (stale) -- == the AUD-11 axis
BATT_CLEAR_D  = 3.4;
BATT_BORE_Z0  = -2;      // starts below the floor bottom (z0)
BATT_BORE_H   = 8;        // ends well above the floor top (z3.9) -- clean cut

// -----------------------------------------------------------------------
// SET 2 — shoulder LOWER trunk screws, 4x M3 through the end ribs (2026-12-25).
// Source: leg_v6/shoulder.scad TRUNK_SCREWS[1] = [42.5, -27.05], via S2T ->
// trunk (y +/-42.5, z 11), axis along x. The rib is solid |x| 60.0..63.5 there.
// M3x12 from the shoulder side, plain nut (or nyloc) behind the rib, reached
// from inside the open trunk before the riser goes on.
// An already printed trunk: drill these 4 at O3.4 through the shoulder flange.
//
// ~~SET 2 was the shoulder flange-FOOT CSK, 4x M3x14 through the floor at
// (+/-59.5, +/-42)~~: removed with the feet. The feet overlapped these same ribs
// by ~100 mm3 each (docs/cad-review-2026-12-25.md). Holes already printed in a
// trunk are harmless.
// -----------------------------------------------------------------------
RIB_Y = 42.5;
RIB_Z = 11;
RIB_D = 3.4;
NUT_Y0 = 48.4;   // inner end of the upper nut slots, SET 3

// -----------------------------------------------------------------------
// SET 4 — end-corner cut, 4x: the knee arm sweeps the shell's bottom outer
// corner from ~53 deg of fold toward the trunk; the trot asks 55.2.
// Swept volume at fold <= 60 (58 past 5 deg of inboard roll), + 1 to 1.5 mm. Same
// corner as shoulder.scad FLANGE_CORNER. [y, top z] at the end face |x| 63.5,
// running out to z 0 at |x| CORNER_X0. An already printed trunk: file or saw it.
// -----------------------------------------------------------------------
CORNER_X0  = 43.5;
CORNER_TOP = [[43.5, 6.2], [47, 8.9], [49, 9.8], [55.1, 12.2]];
module corner_cut() {
    hull() {
        for (q = CORNER_TOP) translate([63.5, q[0], -1]) cube([0.2, 0.01, q[1] + 1]);
        translate([CORNER_X0, CORNER_TOP[0][0], -1])
            cube([0.01, CORNER_TOP[3][0] - CORNER_TOP[0][0] + 0.01, 1]);
    }
}

// -----------------------------------------------------------------------
// SET 3 — shoulder-flange end-wall clearance -- ALREADY STOCK, NOT CUT HERE.
// UPDATE 2026-12-25: only the z 24 pair is used now, from the shoulder side into
// a plain M3 nut in the stock side slot (|x| 57..60, 5.8 tall, open outboard).
// That slot stops at |y| 49.5, 2.25 from the bore; a nut corner needs 3.2, so the
// nut sat 0.9 off the screw. NUT_Y0 cuts it deeper. An already printed trunk:
// needle-file those 4 slots 1 mm deeper.
// Source: leg_v6/shoulder.scad TRUNK_HOLE_X=51.75, TRUNK_HOLE_Z=[-33.05,
// -14.05] (shoulder-local, heat-set side) -> trunk (x=+/-63.5ish end face,
// y=+/-51.75, z=5.0/24.0), transformed the same way as SET 2 above.
// shoulder.scad's own header (L20) already calls these "the stock shell's
// own holes (measured)"; measure_trunk.py + chassis/README.md §"What the
// trunk ACTUALLY is" independently confirm: "shoulder bolt bores | Ø3.16
// along x at (y +/-51.75, z 5 & 24), 6.5 deep, both ends -- matches
// shoulder.scad". Re-probed 2026-07-10 directly against this STL
// (probe_trunk.py, ray cast along +x through the exact bore centerlines):
// the side wall is solid from x -50..48.8, then OPEN (no material) from
// x 48.8 all the way to the trunk edge (63.5) at every one of the 4
// (y,z) combinations on both ends -- i.e. the bore path is already clear.
// NOTHING to subtract here; re-cutting an already-open hole would be a
// no-op. check_fit.py's new alignment case (below) still gates this axis
// so a stock-mesh swap or shoulder rev can't silently break it.
// -----------------------------------------------------------------------

// -----------------------------------------------------------------------
// SET 5 — rear corner slabs, inner ends back to x -60.5 (2026-12-25, for the
// reprint). The boards' rear edge is at x -59.5 and they go in from above, so the
// cut is open to the top. It was a hand trim "when the boards arrive". The slabs
// carried the stock covers only; the riser stops 0.1 above them.
// An already printed trunk: trim the two slabs by hand as before.
// -----------------------------------------------------------------------
SLAB_X  = -60.5;
SLAB_Y0 = 28.5;
SLAB_Y1 = 46;      // board edge is y 45
SLAB_Z0 = 24.5;    // board bottom is z 26

// -----------------------------------------------------------------------
// SET 6 — board standoff holes, 4x O3.4 + countersink from below (2026-12-25; were
// pilots, 4x O2.5, M3x10 self-tap) through floor_plate
// (its STK_X / STK_Y / pilot). They were drilled with the plate as a guide.
// The (-40.5, -33) one lands on the edge of the stock rear corner opening
// (y < -33.5), so STK_TAB adds floor under it. floor_plate covers that opening.
// -----------------------------------------------------------------------
STK_X = [-40.5, 33.5];
STK_Y = 33;
// 2026-12-25: was 2.5, a self-tap pilot. The stack is brass M3x20 standoffs held by an
// M3x10 countersunk screw from BELOW (5.9 of floor + plate, 4.1 into the standoff), so the
// hole must clear M3, and the head sinks flush: the battery pocket's pad covers part of it.
STK_D = 3.4;
STK_CSK_D = 6.2;
STK_TAB = [-45, -37, 9, 5];     // x0, y0, size x, size y; z 0.05..3.8

module trunk() {
    difference() {
        union() {
            import(TRUNK_STL, convexity = 10);
            translate([STK_TAB[0], STK_TAB[1], 0.05]) cube([STK_TAB[2], STK_TAB[3], 3.75]);
        }

        // SET 1 — battery mount, 6x
        for (bx = BATT_BOSS_X, sy = [1, -1])
            translate([bx, sy * BATT_BOSS_Y, BATT_BORE_Z0])
                cylinder(d = BATT_CLEAR_D, h = BATT_BORE_H);

        // SET 2 — shoulder lower screws through the end ribs
        for (sx = [1, -1], sy = [1, -1])
            translate([sx * 61.75 - 1.85, sy * RIB_Y, RIB_Z]) rotate([0, 90, 0])
                cylinder(d = RIB_D, h = 3.7);

        // SET 3 — upper screws: stock nut slot, 1 mm deeper
        for (sx = [1, -1], sy = [1, -1])
            translate([sx * 58.5, sy * (NUT_Y0 + 52) / 2, 24])
                cube([3, 52 - NUT_Y0, 5.8], center = true);

        // SET 4 — end corners
        for (mx = [0, 1], my = [0, 1])
            mirror([mx, 0, 0]) mirror([0, my, 0]) corner_cut();

        // SET 5 — rear slab ends
        for (my = [0, 1])
            mirror([0, my, 0]) translate([SLAB_X, SLAB_Y0, SLAB_Z0])
                cube([8, SLAB_Y1 - SLAB_Y0, 24]);

        // SET 6 — board standoff pilots
        for (bx = STK_X, sy = [1, -1])
            translate([bx, sy * STK_Y, -0.1]) {
                cylinder(d = STK_D, h = 4.1);
                cylinder(d1 = STK_CSK_D + 0.2, d2 = STK_D, h = (STK_CSK_D + 0.2 - STK_D) / 2);
            }
    }
}

trunk();
