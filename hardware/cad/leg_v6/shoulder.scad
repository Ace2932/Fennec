// =============================================================================
// V6 Shoulder — one crossmember per trunk end. ~~SAME part both ends; print 2~~
// — not since #377 (2026-08-15): the FRONT end prints `shoulder_sw1.scad`
// (SW1 master-switch cutout added), this file (plain) prints the REAR only.
// =============================================================================
// Frame: X = lateral from robot centerline, Y = fore-aft with 0 at the hip
// stations (+Y = horn/forward side), Z = 0 at the haa axes.
// Hips at x = ±39.05; trunk end face at y = -77.7 (both ends, measured).
//
// STRUCTURE DICTATED BY THE COAX SWEPT WEDGE (haa ±40°+): the coax bottom
// corner sweeps r41.5, reaching ~x2.8 of centerline; top corners r20.8.
// Between the wheel plane (-17.75) and horn plane (+17.75) nothing may exist
// below z +23.5 → C-box over the legs:
//   REAR WALL (-26.6..-22.6) with the Ø19 WHEEL BOSSES (0.4 behind the
//     rotating coax floor, same pattern as the leg yokes)
//   TOP DECK (z 35..41.5, y -32.1..17.0) — the only fore-aft span; carries
//     4x heat-set bores per side for the HORN PLATES (shoulder_plate.scad):
//     LEG DETACHES FROM THE TOP: 4x M3 on the deck + one unplug.
//   ~~CHEEKS |x| 55.4..59.4~~ (gone since the sweep-gate find; deck only)
//   FLANGE at the trunk end, rev 5 (2026-12-25): 4x M3x12 driven from THIS
//     side into plain M3 nuts in the trunk -- see "REV 5" below. ~~4x M3 from
//     inside the trunk into heat-sets at (±51.75, z -33.05/-14.05)~~: both
//     bores were blind, no screw could be put in.
//     webs x ±47.2..50.4 tie flange to wall; 2x Ø12 cable grommets at (±32,-26).
// MATERIAL BASIS (#184): PA6-CF. SOURCED in this file — the cable-notch note
// below calls this part's own material "abrasive PA6-CF".
// Print: PA6-CF, **+Z FACE DOWN** (deck top on the bed); tree supports under the
// flange span.
//
// AXIS RESOLVED 2026-08-02 — this line said only "rear face down", which names a
// face and no axis, and `slice_plate.py` refused to slice the part because of it.
// Measured off shoulder.stl, bed-contact area for each candidate down-face:
//
//     +Z   7880 mm^2   80 mm tall   slenderness 0.90   <-- 9.2x the runner-up
//     +X    856          119                  4.06
//     -X    856          119                  4.06
//     +Y    772          104                  3.73
//     -Z    358           80                  4.20
//     -Y     64          104                 12.96   (knife edge, unprintable)
//
// Not a close call. This is a 138 cm^3 / ~165 g PA6-CF part and PA6-CF warps;
// every alternative is a tall part on a footprint under 900 mm^2.
//
// It is also the right face FUNCTIONALLY, which is the part worth stating: the
// +Z extreme is the DECK TOP (DECK_Z1) -- the face `shoulder_plate` bolts flat
// against, and the face all 8 plate heat-set bores plus the 4 `neck_heatset`
// pilots press into. Printing it against the bed is the flattest that surface can
// be. And "tree supports under the flange span" only parses if the flange is
// ELEVATED, which rules out the flange's own face as "rear".
//
// One thing to watch, not a reason to change: those 8 Ø4.0 insert bores now open
// at the bed face, so elephant-foot can pinch their mouths. Enable elephant-foot
// compensation. Minor either way -- a heat-set is an interference fit by design
// and melts its own way in.
//
// NB "rear" was never pinned to an axis anywhere; this resolves the PRINT
// question, not the author's original intent.

include <leg_v6_common.scad>

HIP_X     = 39.05;
HORN_Y    = 17.75;             // horn face plane (haa spline-z -> shoulder y)
                                // rev 3 (2026-07-10): 17.2->17.75, caliper
                                // gap fix, matches leg_v6_common HORN_Z1 +
                                // shoulder_plate.scad FACE_Y0.
WHEEL_FACE_Y = -17.75;         // wheel face plane, same rev-3 fix (was -17.7)
REAR_W0   = -32.1;  REAR_W1 = -28.1;  // face 0.5 behind the coax YOKE-ARM
                                       // extreme (-27.6 — the yoke reaches
                                       // 5.4 PAST the coax floor; sweep-gate
                                       // find 2026-07-06). Boss Ø19 x 10.4.
DECK_Z0   = 35;     DECK_Z1 = 41.5;   // 6.5 thick. RAISED from 23.5 (sweep-gate:
                                       // the coax BRIDGE, r24-38 about the haa
                                       // axis, rolls up to z~34 inside the deck
                                       // span at 40deg — 1.0 clearance now)
DECK_Y1   = 17.0;                     // stops 0.75 short of the plate face
                                       // (LA-28 doc fix 2026-07-11: was
                                       // stale at 0.2 pre-rev-3; plate
                                       // FACE_Y0 moved 17.2->17.75)
CHEEK_X1  = 59.4;   // DECK half-width only since rev 5; the wall has WALL_X1.
                     // CHEEK_X0 removed (LA-28, 2026-07-11): dead constant,
                     // grep-confirmed unused anywhere in the repo
FLANGE_Y0 = -77.7;  FLANGE_Y1 = -73.7;
WALL_Z0   = -25;
// ---- REV 5 (2026-12-25): thigh clearance + a trunk joint that can be bolted --
// Found by posing the whole leg (docs/cad-review-2026-12-25.md). The old gates
// rolled haa at hfe 0 only, and the hfe range sweep had no shoulder in it.
//   * the rear wall (was |x| 59.4) stopped the thigh and its servo at ~2 deg of
//     fold toward the trunk; the trot needs 55.2.
//   * the 4 flange screws were blind from both sides, the feet ran into the
//     trunk's end ribs, and the gusset sat on the riser hold-down axis.
// Measured free half-width with >=1 mm to the leg, fold <= 62, haa 12 deg
// inboard..40 deg outboard: wall 50.5, webs 50.5 (z < -10), deck: never touched.
WALL_X1   = 50.4;    // wall AND web outer face
WEB_X0    = 47.2;    // clears the wheel-screw heads (x 44.05 + 3.0)
// Trunk screws, [x, z]: head on the flange, M3x12, plain M3 nut in the trunk.
//   upper: the stock shell's own bore + side-loaded nut slot (trunk z 24)
//   lower: through the trunk's end rib (trunk z 11). The stock z 5 bores are
//          NOT used: the knee arm sweeps that corner.
TRUNK_SCREWS = [[51.75, -14.05], [42.5, -27.05]];
RISER_SCREW  = [40, 29.35];          // riser hold-down, M3x12 into its nut
DRIVE_D      = 6.0;                  // head + hex key channel through web/wall
// Flange bottom corner, [x, z]: swept by the knee arm at fold <= 60 (1 to 1.5 mm gap).
// trunk.scad cuts the same corner off the shell behind it (CORNER_*).
FLANGE_CORNER = [[43.5, -38.1], [43.5, -29.85], [47, -28.45],
                 [49.5, -27.15], [55.1, -24.65], [55.1, -38.1]];
// plate flange bore grid (shared with shoulder_plate.scad)
PLATE_BX  = [27, 51];
// LA-28b (2026-07-11): outer PLATE_BY 15.2->14.0 -- at 15.2 the Ø4.0
// heat-set bore (r2.0) reached y=17.2, 0.2mm past DECK_Y1=17.0 (deck
// front edge), breaching the deck front face (open arc on the insert,
// verified by mesh signed-distance scan: solid receded to y~13.2 instead
// of 17.0 for x in the bore's footprint). At 14.0 the bore edge sits at
// y=16.0, giving >=1.0mm solid wall to DECK_Y1. Clear of the inner pair
// (PLATE_BY[0]=6.2, 3.8mm edge gap), the horn BCD (separate z-band, face
// z 0+-7 vs flange z 41.5-44.7), the LA-8 reinforcement pads (all near
// the flange, y<-70), and the lightening window (x<=16, this bore x>=25).
// MUST match shoulder_plate.scad's PLATE_BY (duplicated constant, LA-5).
PLATE_BY  = [6.2, 14.0];

// ---- SW1 master power switch cutout (#377, 2026-08-15) ---------------------
// FRONT shoulder only (shoulder_sw1.scad); the rear prints plain, which is why
// this module takes a flag instead of the cut being unconditional.
//
// Blue Sea Contura III = Carling V-Series: snap-in, no screws, sprung
// "multi-step mounting wings" that grip a panel 0.81-6.35mm thick through an
// industry-standard 0.830 x 1.450in hole. This wall is 4.0mm -> in band.
// The switch goes in LONG AXIS VERTICAL: `panel_probe.py` found only 8 of 112
// valid placements admit it lying horizontal.
//
// WHY HERE (chassis/panel_probe.py + the section study, both on #368):
//   * the ONLY drop-in site on the whole robot at the measured 37mm depth
//   * the wall's centreline is its QUIETEST station -- section area 570mm2 at
//     x0 vs 1749mm2 at the wheel boss (x39.05). Each boss feeds its haa idler
//     load 35mm straight UP into the deck and OUTBOARD to the shear web at
//     x51..55; neither path comes inboard. 18.0mm of wall survives between the
//     cutout edge and the nearest boss.
//   * shear in the remaining strips is 0.12 MPa at a 3x landing, vs ~80-110
//     MPa for PA6-CF. Strength is not what sizes this wall at the centreline.
SW1_W = 21.08;                  // 0.830in, LATERAL (x)
SW1_H = 36.83;                  // 1.450in, VERTICAL (z)
SW1_X = 1.0;                    // trunk y +1
SW1_Z = 4.95;                   // trunk z 43.0 -- Aiden confirmed 2026-08-15
SW1_R = 1.2;                    // corner radius: print quality, not strength
//: hole-fit allowance per side. MEASURED, not guessed: sw1_coupon.scad was
//: printed in this part's own orientation on 2026-08-16 with a four-rung
//: ladder (0 / 0.10 / 0.20 / 0.30 per side) and Aiden reported the 0.10 rung
//: as a near-perfect fit. So nominal IS slightly tight in PA6-CF, by about
//: 0.1/side -- which is exactly what Carling's "TEST CUT HOLE IN ACTUAL
//: MATERIAL" warns about: their wing geometry assumes ABS/PC compliance.
//: Re-run the coupon if the nozzle, material or profile changes; this number
//: belongs to a printer setup, not to the part.
SW1_FIT = 0.10;
SW1_DEPTH = 37.0;               // MEASURED flange-underside -> terminal ends
//: how far the bezel + rocker stand PROUD of the panel's forward face. Blue Sea's
//: Contura drawing: 2.03 flange, rocker tip ~12.8 (scaled, 2026-12-25).
//: ~~NOT measured~~ 15 is a deliberate over-estimate. It exists because the first
//: version of the chassis gate modelled only the body BEHIND the wall, and the
//: bezel sticks out into the one volume where the coax sweeps to within 0.5mm
//: of this wall's forward face (at the HIP stations; the centreline where the
//: switch actually sits is clear across the whole ROM, measured 2026-08-15).
//: A gate that stops at the panel would never have noticed.
SW1_PROUD = 15.0;

// These are GATES, not comments. The structurally safe band is narrower than
// the one panel_probe.py reports, and the probe cannot see the difference: it
// verifies the wall EXISTS across the cutout, never that the wall can SPARE
// it. Its window tops out at trunk z61; past trunk z~56 the cutout eats the
// wall/deck junction outright. Without this assert a later nudge walks it into
// the deck with every check still green.
assert(SW1_Z + (SW1_H + 2*SW1_FIT)/2 <= DECK_Z0 - 5,
       "SW1 cutout too HIGH: leaves <5mm of wall under the deck at DECK_Z0.");
assert(SW1_Z - (SW1_H + 2*SW1_FIT)/2 >= WALL_Z0 + 5,
       "SW1 cutout too LOW: leaves <5mm of wall above the rear-wall bottom.");
assert(SW1_X + (SW1_W + 2*SW1_FIT)/2 <= HIP_X - WHEEL_BOSS_D/2 - 5,
       "SW1 cutout runs into the wheel-boss load path.");
assert(REAR_W0 - FLANGE_Y1 >= SW1_DEPTH,
       "Not enough clear depth behind the rear wall for the switch body.");

// ---- neck_bracket base-bolt heat-set pilots (backlog #36 + NO-DRILL fix,
// 2026-07-10) --------------------------------------------------------------
// chassis/neck_bracket.scad has 4 M3x8 BOLT_XY bolts (trunk frame) that land
// on the FRONT shoulder's deck top. These are REAL modeled M3x3.8 heat-set
// pockets (not cosmetic dimples, not drill-at-assembly) -- the bracket base
// clearance holes pass through into these pilots, brass inserts pressed in,
// no drilling and no nuts anywhere in the joint.
// Transform: FRONT shoulder placement (preview_assembly.py / chassis/
// check_fit.py) is S2T = [[0,1,0,HIP_FA],[1,0,0,0],[0,0,1,HIP_Z],[0,0,0,1]]
// (end=+1), i.e. world = M @ shoulder-local. Inverting: shoulder-local
// sx = world_y, sy = world_x - HIP_FA(141.2), sz = world_z - HIP_Z(38.05).
// DECK_TOP (neck_bracket.scad, 79.55) - 38.05 = 41.5 = DECK_Z1 exactly,
// confirming the deck top surfaces coincide under this transform.
// neck_bracket BOLT_XY -> shoulder-local (all at DECK_Z1):
//   (117, 20)   -> (20, -24.2)   (117, -20)  -> (-20, -24.2)
//   (146, 19.5) -> (19.5, 4.8)   (146, -19.5)-> (-19.5, 4.8)
// Front pair moved sy -31.2->-24.2 (trunk x110->x117, 7mm more central) to
// get OFF the 22.5mm-tall thin rear-wall rib (REAR_W0..REAR_W1 =
// -32.1..-28.1, no flat landing / no heat-set spot there) and ONTO the flat
// 6.5 thick deck, matching neck_bracket.scad's x110->x117 fix. All 4 clear
// the lightening window (|sx|<=16, |sy| -14..12) and the horn-plate heat-set
// grid (sx=+-27/+-51, sy=6.2/15.2).
NECK_HS_D      = 4.0;    // M3 brass heat-set bore dia (matches HEATSET_D pattern)
NECK_HS_DEPTH  = 4.2;    // blind pocket depth from the deck top (DECK_Z1);
                          // deck is 6.5 thick -> 2.3mm floor remains. Fits
                          // the M3x3.8 SHORT insert (fastener-schedule.md)
                          // + ~0.4mm seat.
NECK_HS_CHAMF  = 0.3;    // mouth chamfer depth, insert start
NECK_HS_D_TOP  = 4.6;    // chamfer mouth dia
NECK_HS_XY = [[20, -24.2], [-20, -24.2], [19.5, 4.8], [-19.5, 4.8]];

module neck_heatset(x, y) {
    translate([x, y, DECK_Z1 - NECK_HS_DEPTH])
        cylinder(d = NECK_HS_D,
                 h = NECK_HS_DEPTH - NECK_HS_CHAMF + EPS);
    translate([x, y, DECK_Z1 - NECK_HS_CHAMF])
        cylinder(d1 = NECK_HS_D, d2 = NECK_HS_D_TOP,
                 h = NECK_HS_CHAMF + EPS);
}

// ---- deck gussets (2026-07-06, moved rev 5) ----------------------------------
// Tie the flange fore face to the deck-extension underside.
// ~~Flange floor FEET, M3x14 CSK up through the trunk floor at (±59.5, ±42)~~
// REMOVED in rev 5: each foot (z 4..8) overlapped the stock trunk's end rib
// (|x| 60..63.5, z 0..15.5) by ~100 mm3 and there was no way in. The gate had
// masked exactly that box as "feet seats". The lower TRUNK_SCREWS pair clamps the
// flange to that same rib instead; load case in docs/load-analysis.md section 1.
// ~~GUSSET_X 40~~: that put a solid gusset on the riser hold-down screw axis.
GUSSET_X  = 32;                    // clears that screw head (x 37.25) and the
GUSSET_Z0 = 10;                    // wheel-screw heads (z 7.95) + SW1 body

// ---- battery-lead notch (AUD-12b, 2026-07-10) --------------------------------
// flange bottom center, x +/-10, z -38.1..-26 — the belly pack's leads (both
// ends: pack->MRBF at the rear, D456 right-angle USB-C at the front, same
// part) rise unsupported from the pack (trunk x~-78) into this notch. It was
// a zero-radius 90deg through-cut in abrasive PA6-CF — chafe risk on every
// vibration cycle. Chamfered on all 4 nominal edges at BOTH flange mouths
// (entry + exit) below; the nominal 20x12.1 opening is untouched in the
// middle, still >> the ~7mm lead-pair bundle. (The notch's own bottom, z=
// -38.1, is 0.1 past the flange's real bottom edge z=-38 — same EPS-overcut
// idiom as the y-direction -0.1 below, not a 4th real material edge; chassis/
// lead_notch_grommet.scad — the TPU liner riding this chamfer — lines the
// genuine 3 edges: left/right (x+/-10) and top (z=-26).)
NOTCH_X0 = -10;    NOTCH_X1 = 10;      // x +/-10 (nominal, matches the cut below)
NOTCH_Z0 = -38.1;  NOTCH_Z1 = -26;     // z -38.1..-26 (trunk z 0..12ish)
NOTCH_CHAMF_Y  = 1.0;    // chamfer depth into the flange, each mouth
NOTCH_CHAMF_XZ = 1.0;    // opening growth (x AND z) at each mouth (~45deg)

module notch_bevel(y_mouth, y_inner, grow) {
    // hull between the nominal-size cross-section (at y_inner, one chamfer
    // depth in from the true flange face) and a GROWN cross-section (at
    // y_mouth, the flange face itself) — kills the 90deg corner on all 4
    // sides without touching the nominal opening beyond the chamfer depth.
    // Same thin-slab hull() idiom as chassis/head.scad's flare().
    hull() {
        translate([NOTCH_X0, y_inner, NOTCH_Z0])
            cube([NOTCH_X1 - NOTCH_X0, EPS, NOTCH_Z1 - NOTCH_Z0]);
        translate([NOTCH_X0 - grow, y_mouth, NOTCH_Z0 - grow])
            cube([NOTCH_X1 - NOTCH_X0 + 2 * grow, EPS,
                  NOTCH_Z1 - NOTCH_Z0 + 2 * grow]);
    }
}

module lead_notch() {
    Y0 = FLANGE_Y0 - 0.1;   // mouth, interior (-y) flange face
    Y1 = FLANGE_Y1 + 0.1;   // mouth, exterior (+y) flange face
    union() {
        notch_bevel(Y0, Y0 + NOTCH_CHAMF_Y, NOTCH_CHAMF_XZ);
        translate([NOTCH_X0, Y0 + NOTCH_CHAMF_Y, NOTCH_Z0])
            cube([NOTCH_X1 - NOTCH_X0,
                  (Y1 - NOTCH_CHAMF_Y) - (Y0 + NOTCH_CHAMF_Y),
                  NOTCH_Z1 - NOTCH_Z0]);
        notch_bevel(Y1, Y1 - NOTCH_CHAMF_Y, NOTCH_CHAMF_XZ);
    }
}

// ---- SW1 fit-test coupon (#377) --------------------------------------------
// Cut FOUR holes at different allowances in one plate, so SW1_FIT is dialled in
// a single print instead of print-measure-reprint. Labelled in hundredths of a
// mm per side: "0" is nominal, "30" is +0.30/side.
//
// It lives HERE, in the same file as the real cutout, so it cannot drift from
// it: same SW1_W / SW1_H / SW1_R, same 4.0mm wall taken from the same
// REAR_W0..REAR_W1 band. A coupon that has its own copy of those numbers is
// testing a different hole.
//
// WHAT MAKES IT A VALID TEST — it must print in the SAME ORIENTATION as
// shoulder_sw1 (+Z FACE DOWN). With the deck top on the bed the build runs
// along -z, so the printer meets each slot at z +23.4, opens 36.8mm of nothing,
// and has to CLOSE it again at z -13.5: a ~21mm unsupported BRIDGE, 4mm deep,
// and that bridged edge is one of the four rims the wings grip. Printed FLAT
// the plate has no bridge at all, every hole snaps in perfectly, and the test
// has proven nothing about the real part. The foot exists to make the upright
// orientation the natural one.
COUPON_FITS   = [0.00, 0.10, 0.20, 0.30];   // per side, mm
COUPON_HRIM   = 7.0;      // material each side of a slot
COUPON_VRIM   = 11.5;     // = the real wall's own margin above/below the cutout
COUPON_FOOT_T = 3.0;      // bed foot: prints FIRST, since +Z faces down
COUPON_FOOT_Y = 18.0;
COUPON_LBL_H  = 5.0;
COUPON_LBL_D  = 0.6;

module sw1_coupon() {
    pitch = SW1_W + 2 * COUPON_HRIM;
    n     = len(COUPON_FITS);
    x0    = -n * pitch / 2;
    ztop  = SW1_Z + SW1_H / 2 + COUPON_VRIM;
    zbot  = SW1_Z - SW1_H / 2 - COUPON_VRIM;
    zlbl  = (SW1_Z + SW1_H / 2 + ztop - COUPON_FOOT_T) / 2;
    ymid  = (REAR_W0 + REAR_W1) / 2;
    difference() {
        union() {
            translate([x0, REAR_W0, zbot])
                cube([n * pitch, REAR_W1 - REAR_W0, ztop - zbot]);
            translate([x0, ymid - COUPON_FOOT_Y / 2, ztop - COUPON_FOOT_T])
                cube([n * pitch, COUPON_FOOT_Y, COUPON_FOOT_T]);
            for (i = [0 : n - 1])
                translate([x0 + (i + 0.5) * pitch,
                           REAR_W1 + COUPON_LBL_D, zlbl])
                    rotate([90, 0, 0])
                        linear_extrude(COUPON_LBL_D)
                            text(str(round(COUPON_FITS[i] * 100)),
                                 size = COUPON_LBL_H,
                                 halign = "center", valign = "center");
        }
        for (i = [0 : n - 1])
            translate([x0 + (i + 0.5) * pitch, REAR_W0 - 1, SW1_Z])
                rotate([-90, 0, 0])
                    linear_extrude(REAR_W1 - REAR_W0 + 2)
                        offset(r = SW1_R)
                            square([SW1_W + 2 * COUPON_FITS[i] - 2 * SW1_R,
                                    SW1_H + 2 * COUPON_FITS[i] - 2 * SW1_R],
                                   center = true);
    }
}

//: sw1 = cut the SW1 panel hole (FRONT shoulder). Default FALSE so
//: `shoulder.stl` stays the part WITHOUT the SW1 hole (since 2026-12-25 it has the fuse
//: bracket's holes, it is the REAR one) that every existing consumer already loads
//: -- the no-hole part is the CONSERVATIVE one for every clearance gate, so a
//: consumer that has not been taught about the split cannot silently pass
//: something it should have failed.
// ---- fuse block + 5 V supply + buzzer, REAR shoulder only (2026-12-25, #369) --
// 4x M3x3.8 inserts through the back wall for chassis/fuse_bracket.scad, pressed from
// behind. Outboard of them 2 pairs of zip-tie slots: the 5 V supply (UBEC)
// straps to the wall's inner face on +y. The -y pair is spare: the balance buzzer was
// there for a few hours, it is on foam tape above the battery leads now. The slots end 1 mm before the wheel
// bosses, and the wall's centre carries no hip load (see the SW1 notes above).
FUSE_XZ   = [[17, -14.05], [17, 23.95]];     // == fuse_bracket.scad SCREW
STRAP_X   = 24;  STRAP_Z = [-22.15, 4.05];   // 25 between ties, below the E-stop's block (trunk z 42 up)
STRAP_W   = 4.2; STRAP_H = 2.2;

module shoulder_v6(sw1 = false, fuse = false) {
    difference() {
        union() {
            // rear wall
            translate([-WALL_X1, REAR_W0, WALL_Z0])
                cube([2*WALL_X1, REAR_W1 - REAR_W0, DECK_Z1 - WALL_Z0]);
            // wheel bosses: extend forward from the wall to the wheel face
            for (sx = [-1, 1])
                translate([sx*HIP_X, REAR_W1 - EPS, 0]) rotate([-90, 0, 0])
                    cylinder(d = WHEEL_BOSS_D,
                             h = (WHEEL_FACE_Y - REAR_W1) + EPS);
            // top deck
            translate([-CHEEK_X1, REAR_W0, DECK_Z0])
                cube([2*CHEEK_X1, DECK_Y1 - REAR_W0, DECK_Z1 - DECK_Z0]);
            // NO outboard cheeks: the coax's femur yoke + bridge extend to
            // part-x 60.25 -> shoulder x ~99 and sweep the whole outboard
            // volume (gate find). The deck alone is provably safe (any
            // point entering its band within |x|<=59.4 needs r<=36; the
            // yoke's r>36 points can't get there inside +/-40 deg).
            // trunk flange
            translate([-55, FLANGE_Y0, -38])
                cube([110, FLANGE_Y1 - FLANGE_Y0, DECK_Z1 + 38]);
            // deck extension rearward to the flange
            translate([-CHEEK_X1, FLANGE_Y0, DECK_Z0])
                cube([2*CHEEK_X1, REAR_W0 - FLANGE_Y0 + EPS,
                      DECK_Z1 - DECK_Z0]);
            // shear webs
            for (sx = [-1, 1])
                translate([min(sx*WEB_X0, sx*WALL_X1), FLANGE_Y0, WALL_Z0])
                    cube([WALL_X1 - WEB_X0, REAR_W0 - FLANGE_Y0 + EPS,
                          DECK_Z1 - WALL_Z0]);
            // deck gussets: flange fore face -> deck-extension underside
            for (sx = [-1, 1])
                translate([sx*GUSSET_X - 3, 0, 0]) rotate([90, 0, 90])
                    linear_extrude(6) polygon([   // #66: 4->6 thick (1.3mm walls)
                        [FLANGE_Y1 - 0.5, GUSSET_Z0], [FLANGE_Y1 - 0.5, DECK_Z0 + 0.5],
                        [FLANGE_Y1 + 29, DECK_Z0 + 0.5]]);
            // REMOVED in rev 5: the lower trunk-bolt insert bosses (no inserts
            // in this joint now) and the 4 D456 insert pads with their bores
            // (that bracket moved to neck_bracket.scad on 2026-07-07).
        }

        // ---- wheel couplings, drilled straight along Y ----
        for (sx = [-1, 1]) {
            for (a = [45 : 90 : 315]) {
                translate([sx*HIP_X + HORN_BCD/2*cos(a), REAR_W0 - 1,
                           HORN_BCD/2*sin(a)])
                    rotate([-90, 0, 0])
                        cylinder(d = M3_CLEAR,
                                 h = (WHEEL_FACE_Y - REAR_W0) + 2);
                translate([sx*HIP_X + HORN_BCD/2*cos(a), REAR_W0 - EPS,
                           HORN_BCD/2*sin(a)])
                    rotate([-90, 0, 0]) cylinder(d = 6.0, h = 1.8);   // M3 head (was 5.2 for M2.5)
            }
            // idler-boss relief (rev 3): the haa wheel has NO retention
            // screw — a black plastic boss (Ø6, ~1-2mm proud, MEASURED)
            // sits proud of the wheel face instead. Blind counterbore from
            // the wheel-seat face (WHEEL_FACE_Y = this boss's own tip)
            // clears it, same treatment as leg_v6_common's wheel_couple_neg.
            translate([sx*HIP_X, WHEEL_FACE_Y - WHEEL_CTR_DEEP, 0])
                rotate([-90, 0, 0])
                    cylinder(d = WHEEL_CTR_D, h = WHEEL_CTR_DEEP + EPS);
        }

        // neck_bracket base-bolt M3x3.8 heat-set pilots (backlog #36,
        // NO-DRILL fix) — FRONT end only in trunk frame, but this is the
        // SAME part both ends, so the rear-mounted copy gets them too
        // (harmless: no rear neck_bracket, and they're on the deck top,
        // clear of everything else there).
        for (xy = NECK_HS_XY)
            neck_heatset(xy[0], xy[1]);

        // plate heat-set bores, down into the deck (4 per side), plus a
        // full-diameter VENT through the remaining floor (insert-audit
        // 2026-07-06: 6.2 bore in the 6.5 deck left a 0.25 floor —
        // guaranteed melt-through mess when setting. The vent lets melt +
        // air escape into the open box below and backs the iron cleanly;
        // same pattern as the riser's through-vented deck bosses.)
        // LA-9 (2026-07-11): vent widened Ø3.0->HEATSET_D(4.0) to match the
        // bore exactly. At Ø3.0 the vent was narrower than the bore, so a
        // 0.5mm-wide x 0.3mm-thick annular shelf (r1.5..r2.0) survived at
        // the bore/vent transition — not a deliberate insert seat (the
        // insert OD 4.6 is already bigger than the bore, so it never rides
        // that ring) and thin enough to crush/crack unpredictably instead
        // of the clean full melt-through the comment above describes.
        // Matching the diameters removes the shelf and makes the whole
        // bore a straight through-hole, exactly the "widen the vent to the
        // counterbore" fix.
        for (sx = [-1, 1], bx = PLATE_BX, by = PLATE_BY) {
            translate([sx*bx, by, DECK_Z1 - HEATSET_L])
                cylinder(d = HEATSET_D, h = HEATSET_L + EPS);
            translate([sx*bx, by, DECK_Z0 - EPS])
                cylinder(d = HEATSET_D, h = DECK_Z1 - DECK_Z0 + 2*EPS);
        }

        // SW1 Contura panel hole (#377) — FRONT shoulder only. Straight
        // through the 4mm rear wall, extruded along +y so it opens on both
        // faces: the switch pushes in from the FORWARD face and its body hangs
        // rearward into the C-box gap (41.6mm clear, wall rear -32.1 to flange
        // front -73.7, against a 37mm switch).
        if (sw1)
            translate([SW1_X, REAR_W0 - 1, SW1_Z])
                rotate([-90, 0, 0])
                    linear_extrude(REAR_W1 - REAR_W0 + 2)
                        offset(r = SW1_R)
                            square([SW1_W + 2*SW1_FIT - 2*SW1_R,
                                    SW1_H + 2*SW1_FIT - 2*SW1_R], center = true);

        if (fuse) for (sx = [-1, 1]) {
            for (q = FUSE_XZ) translate([sx*q[0], REAR_W0 - EPS, q[1]]) rotate([-90, 0, 0])
                cylinder(d = NECK_HS_D, h = REAR_W1 - REAR_W0 + 2*EPS);
            for (z = STRAP_Z) translate([sx*STRAP_X - STRAP_W/2, REAR_W0 - EPS, z - STRAP_H/2])
                cube([STRAP_W, REAR_W1 - REAR_W0 + 2*EPS, STRAP_H]);
        }

        // trunk screws + riser hold-downs: clearance through the flange, then a
        // straight head + hex-key channel out through web and wall. Drive all 6
        // with the legs off.
        for (sx = [-1, 1], s = concat(TRUNK_SCREWS, [RISER_SCREW]))
            translate([sx*s[0], FLANGE_Y0 - 1, s[1]]) rotate([-90, 0, 0]) {
                cylinder(d = 3.4, h = FLANGE_Y1 - FLANGE_Y0 + 2);
                translate([0, 0, FLANGE_Y1 - FLANGE_Y0 + 1])
                    cylinder(d = DRIVE_D, h = REAR_W1 - FLANGE_Y1 + 1);
            }

        // flange bottom corners: the knee arm's sweep
        for (sx = [-1, 1])
            translate([0, FLANGE_Y1 + EPS, 0]) rotate([90, 0, 0])
                linear_extrude(FLANGE_Y1 - FLANGE_Y0 + 2*EPS)
                    polygon([for (q = FLANGE_CORNER) [sx*q[0], q[1]]]);

        // cable grommets
        for (sx = [-1, 1])
            translate([sx*32, FLANGE_Y0 - 1, -26]) rotate([-90, 0, 0])
                cylinder(d = 12, h = FLANGE_Y1 - FLANGE_Y0 + 2);

        // deck lightening/vent window between the hips — ALSO the L2/D456
        // cable pass-through (current route, post-2026-07-07 head
        // re-architecture + AUD-12): neck_bracket.scad's 18x14 cable slot
        // (deck top) drops the bundle through here into the C-box, then out
        // the flange's O12 grommet below. See hardware/wiring/README.md.
        translate([-16, -14, DECK_Z0 - 1])
            cube([32, 26, DECK_Z1 - DECK_Z0 + 2]);

        // ---- riser-bay interface (chassis lane, 2026-07-06) ----
        // center notch: flange + deck-extension strip x +/-26 above z 19.5
        // (trunk z 57.55). Kept on BOTH ends so the shoulder stays ONE part.
        // Horn plates start at x 27 — untouched. Front end: RETIRED
        // 2026-07-07 (head re-architecture) — the D456/USB-C/L2 no longer
        // bolt to or route through the riser front wall (see
        // riser_bay.scad's own RETIRED notes). The head now lives on
        // neck_bracket.scad, forward on this same shoulder's deck; its
        // L2/D456 cable bundle instead drops through the DECK LIGHTENING
        // WINDOW above, not through this notch.
        translate([-26, FLANGE_Y0 - 0.1, 19.5])
            cube([52, REAR_W0 - FLANGE_Y0 + 0.1 + EPS, DECK_Z1 - 19.5 + 0.1]);
        // riser hold-down holes: M3x12 from outside into ~~heat-sets~~ M3 nuts
        // (2026-12-25, riser_bay.scad) in the
        // riser end walls at (x +/-40, z 29.35) = trunk (y +/-40, z 67.4)
        // (CR-8 #1: stack-verified 2026-07-10 — 4mm flange + 2.0mm clear
        // wall zone + 5.7mm insert engagement = 11.7 min, M3x12 fits with
        // 0.3mm spare before the bore bottom; M3x10 under-engages the
        // insert by 1.7mm. Was mis-commented M3x10, matches fastener-schedule.)
        // Cut with the trunk screws above (RISER_SCREW), which adds driver access.
        // battery-lead notch: flange bottom center, x +/-10 up to z -26
        // (trunk z 12). The belly pack's leads rise behind the trunk end
        // and enter here to the MRBF block (battery_pocket.scad); at the
        // FRONT end the D456's right-angle USB-C uses the same notch.
        // Kept on both ends — same part. Chamfered both mouths (AUD-12b,
        // see lead_notch() above) — was a zero-radius 90deg through-cut.
        lead_notch();
    }
}

shoulder_v6(fuse = true);   // the REAR part; the front is shoulder_sw1.scad
