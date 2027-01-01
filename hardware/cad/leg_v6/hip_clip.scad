// =============================================================================
// V6 HIP CABLE CLIP (TPU 95A - 4 INSTALLED: 1 per leg. Same part left and right.)
//
// Sits on the bottom face of the coax, around the cable tunnel exit, where the
// hip loop leaves (haa + hfe flex). cable_clip does not fit there: the coax has
// no +/-5 hole pair, its two O3.2 holes run sideways through the side walls.
// Do NOT run one tie through both: it crosses the middle of the 5 mm slot and
// leaves 1.7 mm on each side of it for a O5 bundle.
//
// Install:
//   1. cable through the clip's slot, clip against the bottom face
//   2. BEFORE the hip servo goes in, one 2.5 mm tie per SIDE WALL: in through the
//      O3.2 hole, down through the end of the slot, around the clip in its groove,
//      back up the outside in the coax's groove. Head of the tie UNDER the clip.
//      Snug, not hard: the wall is 0.8 mm thick below the hole.
//   3. bundle on the tongue, one tie around both, in the tongue's notches.
//      Fold the hip to both ends first, so the loop stays slack.
// The tongue is thin in y, so it bends with hfe (the big swing) and the bend is
// spread over its length instead of sitting at the edge of the slot.
//
// Print: TPU 95A, base down, tongue up, no supports, 100% infill, ~2 g each.
// Frame: z 0 = the face on the coax, +z = away from it; x, y as in coax_R.
// =============================================================================
$fn = 48;
EPS = 0.05;

W    = 32;                      // = coax bottom face
Y0   = 6;    Y1 = 22;
T    = 4;
SLOT = [19, 5.8];               // tunnel exit, measured on coax_R.stl at z -38.3
SLOT_Y = 16.85;                 // its centre
FLARE  = 2.5;                   // mouth widens this much over the plate thickness
TIE_W  = 3.2;                   // 2.5 mm tie
TG_W = 12;   TG_T = 2.4;   TG_L = 15;   // tongue; TG_L beyond the plate

module hip_clip() {
    difference() {
        union() {
            translate([-W/2, Y0, 0]) cube([W, Y1 - Y0, T]);
            // tongue on the hip-axis side of the slot, with a root wedge behind it
            hull() {
                translate([-TG_W/2, SLOT_Y - SLOT[1]/2 - TG_T, 0]) cube([TG_W, TG_T, T + 5]);
                translate([-TG_W/2, Y0 + 1, 0]) cube([TG_W, 1, T]);
            }
            translate([-TG_W/2, SLOT_Y - SLOT[1]/2 - TG_T, 0]) cube([TG_W, TG_T, T + TG_L]);
        }
        // cable slot, straight on the tongue side, flared on the other three
        hull() {
            translate([-SLOT[0]/2, SLOT_Y - SLOT[1]/2, -EPS]) cube([SLOT[0], SLOT[1], 1]);
            translate([-SLOT[0]/2 - FLARE, SLOT_Y - SLOT[1]/2, T]) cube([SLOT[0] + 2*FLARE, SLOT[1] + FLARE - 0.6, EPS]);
        }
        // tie grooves around both ends
        for (sx = [-1, 1])
            translate([sx > 0 ? SLOT[0]/2 : -W/2 - EPS, SLOT_Y - TIE_W/2, T - 1.2])
                cube([W/2 - SLOT[0]/2 + EPS, TIE_W, 1.2 + EPS]);
        for (sx = [-1, 1])
            translate([sx > 0 ? W/2 - 1.2 : -W/2 - EPS, SLOT_Y - TIE_W/2, -EPS])
                cube([1.2 + EPS, TIE_W, T + 2*EPS]);
        // tongue notches: the tie cannot slide off
        for (sx = [-1, 1])
            translate([sx * TG_W/2 - 1, SLOT_Y - 8, T + 9]) cube([2, 8, TIE_W]);
    }
}

hip_clip();
