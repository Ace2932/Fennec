// =============================================================================
// FUSE BRACKET: Blue Sea 5191 fuse block on the REAR shoulder's back wall
// =============================================================================
// PRINT: PETG, back face down, zero supports
// Plain PETG on purpose, NOT PETG-CF: the block's foot and its screw are battery
// positive BEFORE the fuse, and carbon-filled plastic conducts a little.
//
// Aiden's disposition on #369 (2026-08-14): a printed bracket near the battery-lead
// entry. The free place is the channel between the two rear hips: the block stands
// upright, foot against this plate, stud facing backward.
//
// Local frame: back face z 0 on the shoulder wall, +y up, +x = robot -y.
// Trunk frame: x = -113.1 - z, y = -x, z = y + 41.5 (mate_audit.py place()).
//
// The block: 61.6 x 20.0 x 46.5, foot hole O11.1 (calipered 2026-07-07). Blue
// Sea's 5191 drawing puts the hole 12 from the lower end (scaled, +-0.5). The M3 nut
// slides in a slot that takes 8 to 22. M3x8 + a washer of O15 or more over the
// O11.1 hole. The cheeks stop the block turning, a zip tie holds its upper half.
// Cover the stud and the foot screw with a rubber boot: both are live.
$fn = 48;
EPS = 0.05;

BLOCK_L = 61.6;  BLOCK_W = 20.0;     // calipered
FIT     = 0.3;                       // per side
T       = 6.0;                       // plate
PLATE_W = 43;    PLATE_Y0 = -27;  PLATE_Y1 = 29.5;
CHEEK_T = 2.4;   CHEEK_H = 14;       // above the plate
SCREW   = [[17, -17.5], [17, 20.5]]; // +-x; trunk z 24 and 62; == shoulder.scad FUSE_XZ
FOOT_Y0 = -BLOCK_L/2 + 8;  FOOT_Y1 = -BLOCK_L/2 + 22;
NUT_AF  = 5.8;   NUT_H = 2.8;  BACK = 1.6;
TIE_Y   = 9;     TIE_W = 5;         // 11 put the tie's head on the stud
CORNER  = 5;                         // cut off: square lower corners met the hip clip's zip
                                     // ties with a rear hip rolled in (mate_audit.py)

module fuse_bracket() {
    cx = BLOCK_W/2 + FIT;
    difference() {
        union() {
            translate([-PLATE_W/2, PLATE_Y0, 0]) cube([PLATE_W, PLATE_Y1 - PLATE_Y0, T]);
            for (s = [-1, 1])
                translate([s > 0 ? cx : -cx - CHEEK_T, PLATE_Y0, 0])
                    cube([CHEEK_T, PLATE_Y1 - PLATE_Y0, T + CHEEK_H]);
        }
        for (s = [-1, 1]) translate([s*PLATE_W/2, PLATE_Y0, T/2]) rotate([0, 0, 45])
            cube([CORNER*sqrt(2), CORNER*sqrt(2), T + 1], center = true);
        // to the shoulder: M3x8 into 4x M3x3.8 inserts, heads sunk
        for (s = [-1, 1], q = SCREW) translate([s*q[0], q[1], 0]) {
            translate([0, 0, -EPS]) cylinder(d = 3.4, h = T + 2*EPS);
            translate([0, 0, T - 3.2]) cylinder(d = 6.4, h = 3.2 + EPS);
        }
        // foot screw slot and the nut's channel, open at the bottom edge
        hull() for (y = [FOOT_Y0, FOOT_Y1]) translate([0, y, BACK]) cylinder(d = 3.4, h = T);
        translate([-NUT_AF/2, PLATE_Y0 - EPS, BACK])
            cube([NUT_AF, FOOT_Y1 + 3.2 - PLATE_Y0, NUT_H]);
        // zip tie round block and cheeks: two slots and a groove behind the plate
        for (s = [-1, 1])
            translate([s > 0 ? cx + CHEEK_T : -cx - CHEEK_T - 2, TIE_Y - TIE_W/2, -EPS])
                cube([2, TIE_W, T + 2*EPS]);
        translate([-cx - CHEEK_T - 2, TIE_Y - TIE_W/2, -EPS])
            cube([2*(cx + CHEEK_T + 2), TIE_W, 1.6]);
    }
}
fuse_bracket();
