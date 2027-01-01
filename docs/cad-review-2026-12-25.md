# CAD review by mating every part, 2026-12-25

All shipped STLs at `0919a29` were placed at their mates (77 instances, `hardware/cad/mate_audit.py`), and each bolted joint was measured. All existing CAD gates pass at this commit. **Nothing was checked on real parts.** No geometry was changed.

**Update, same day: the 9 blockers are fixed in the CAD, see "What was done" below.** The tables here describe `0919a29`, before the fixes.

Labels: **2x** = measured with two separate scripts. **1x** = one reviewer measured it, not repeated.

## Blockers: does not go together or does not move

| # | Problem | Measured | Smallest fix | Why the gate is green |
|---|---|---|---|---|
| 1 | **Thigh hits the shoulder rear wall** when it folds toward the trunk (2x) | Contact between 2 and 4 deg at haa 0 and at all inboard roll. The range table allows about 57 deg, and the trot asks for ~~59.4~~ 55.2 (measured from `trot.py`; the trunk corner stops it too, from about 53) | Trim the wall ends below the deck from \|x\| 59.4 to 54: 50 deg at haa 0, but still 30 / 16 / 2 deg at 5 / 10 / 15 deg inboard. Then add the shoulder to `hfe_envelope.py` and regenerate the table | Shoulder sweep rolls haa at hfe 0 only. The range sweep has no shoulder |
| 2 | **Shoulder feet run into the trunk end ribs**, 4 of 4 (2x) | Rib \|x\| 60 to 63.5, z 0 to 15.5. About 100 mm3 overlap per foot | Cut 4 windows in the trunk ribs, with room for the nut | `check_fit.py` case 3b drops this box as "feet seats" |
| 3 | **The 8 shoulder-to-trunk screws have no way in** (2x) | Trunk bore is blind at x 48.8 (front) and -50.0 (rear). The shoulder bore is blind from the other side | Lower pair: through hole and M3x16 into the stock nut slot. Upper pair: the web is in the way, needs a design decision | Case 13 looks at x 57.5 to 63 only |
| 4 | **The 4 riser hold-down screws are blocked by the gusset** (2x) | Gusset is solid on the screw axis, x 68.5 to 90.4 | Move `GUSSET_X` from 40 to about 47 | No driver access check |
| 5 | **Hip roll servo does not drop in past the thigh screw heads** (2x) | 0.45 mm of room for a 1.65 mm button head. Two heads overlap by 30 mm3 each | Counterbore and an ultra low head. Check the strength of the thin arm | Heads are never tested against the servo |
| 6 | **Coax rubs on the shoulder plate** (2x) | 0.00 mm gap. Bolts pull it 0.4 mm into overlap | Cut the coax front rim back about 1.35 mm | Touching faces are not "inside" |
| 7 | **Ear bolts are under the ear blade**, 4 of 4 (2x) | Solid from z 135.15 to 141.7 / 148.7 above the holes. M3x10 is also 1.8 mm too long | Move the holes clear of the blade, use M3x8 | Case 15 stops at the foot top |
| 8 | **L2 cable has no path** (2x) | `l2_adapter` covers the whole opening in the crown | Notch the adapter, extend the slot in the neck bracket | Checks clash, not passage |
| 9 | **Jetson side cables have no path** (2x) | Slot is y -49 to -40, case side is at y -46.95: about 2 mm open | Move the slot outboard, change the skirt | Same |

## What was done (2026-12-25)

| # | Fix | Checked by |
|---|---|---|
| 1 | Shoulder wall in to \|x\| 50.4, corners cut off shoulder and trunk. Thigh folds to 60 deg | `leg_fold_checks`, and exact solids over trot, crawl, lie, crouch, stand |
| 2 | Feet removed | the mask that hid them is gone from case 3b |
| 3, 4 | 4x M3x12 per end, driven from the shoulder side into nuts behind the trunk ribs. 2 riser screws the same way | `shoulder_joint_checks`: way in, seat, bore, real hex nut |
| 5 | Thigh horn screws are countersunk M3x5 | `horn_bolt_checks` |
| 6 | Coax rim 1.35 mm back, left alone at the zip tie pads | rim gap check in `shoulder_checks` |
| 7 | Ear bolts moved out from under the blade, M3x8 | `access_check.py` |
| 8, 9 | Open notches: a cable is laid in, no plug has to pass | `access_check.py` |

Also done: cradle screw heads, pod column, knee bumper, screws that bottomed, viewer.

**Found on the way: the range table was read with the front knees bent the wrong way.** The table's knee angle is in the CAD leg frame, the robot's is not. `nova_ops.rom_envelope` converted the hip but not the knee, so each front leg used the row of a knee bent forward. The table also had no shoulder and no trunk in it. Both are fixed, and `hfe_envelope.frame_check()` compares the CAD foot with the kinematic foot on every rebuild.

**Still open:** servo case screw length, clamp bar gap, real Jetson plug sizes (all need a caliper; the servo plugs were already measured, 9.8 x 4.6, and fit), and the list under "Not finished".

## Does a gate catch each one now?

All gates were green while the 9 blockers were in the CAD. So each gate below was run again with the **old part** (`0919a29`) put back, one part at a time, and had to fail on that fault. All of them run in CI.

`mate_audit.py --check` is new as a gate (before, it only printed). It places every part, tests every pair with exact solids, standing and over the trot and crawl, with the leg joint screw heads as bodies (44 different seats, each checked for a seat under it). Overlaps that are meant to be there are listed in `KNOWN` with a limit and a reason; a new one, a bigger one, or a row that no longer matches fails.

| Issue | Gate | With the old part |
|---|---|---|
| 1 thigh on shoulder | `leg_fold_checks`, `mate_audit` | red, 110 mm3 on the trot |
| 1 thigh on trunk corner | `leg_fold_checks`, `mate_audit` | red, 9 mm3 on the trot only |
| 2 feet in the ribs | `mate_audit` | red, 157 mm3 |
| 3, 4 no way in for screws | `shoulder_joint_checks` | red, 12 of 12 |
| 5 screw heads in the servo | `horn_bolt_checks`, `mate_audit` | red, 8 heads. With button heads in the new part: 46 mm3 in the servo |
| 6 coax rubs | rim gap in `shoulder_checks` | red, 0.00 mm. `mate_audit` does **not** see this: touching is not overlapping |
| 7 ear bolts | `access_check` | red, 4 of 4 |
| 8 L2 cable | `access_check` | red, for the old head and for the old riser |
| 9 Jetson cables | `access_check` | red, 3 of 3 |
| Front knee sign | `frame_check`, unit test | red |
| Knee bumper in the tibia | `mate_audit` | red, 725 mm3 (now 192, the squeeze fit) |
| Screws that bottom | `access_check` | red with M3x12 and with M2x8 |
| Cradle screw heads | `access_check` | red, 4 of 4 |
| Pod not supported | feet check in `access_check` | red |
| Cable clips, hip clip | seat and cable-way check in `mate_audit` | red at femur x44; red with the hip clip 3 mm off. The ties are bodies in the gate too: red on the coax without the groove |
| Viewer, rear hips | assert in `gen_viewer.py` | red. Knee direction was only looked at, **no gate** |
| Servo case screws too short | **none** | needs a measured servo |
| Clamp bar gap | **none** | needs a measured Jetson case |

### Putting it together, one part at a time (2026-12-25, later the same day)

Everything above looks at the finished robot. `assembly_check.py` builds it: 45 parts brought in past
only what is already there, 136 screws each with a tool that turns, 58 inserts each with room for an
iron. It found six more problems that every gate above had passed:

| Problem | Fix | With the old part |
|---|---|---|
| **The 4 riser end inserts could not be pressed in.** The deck covered half of the bore mouth, the outer hole is O3.4 | plain M3 nuts in slots, from below | red |
| One hip horn screw a leg sat behind a 0.3 mm skin. This is the screw that failed on the bench on 2026-08-11; that relief stopped too early | relief goes through | red |
| The other hip horn screws turned only 60 to 80 degrees a stroke with an L-key | 4 driver holes in the far wall | passed, at the limit |
| No side gap: riser tabs to the trunk wall (0.02 mm a side), OLED tray legs to the shoulder plates (0.00), head hook to the lidar adapter (0.06) | 0.45 a side | red, 3 of 3 |
| The E-stop block covers the 4 control pod screws | order: pod onto the riser on the bench, then the E-stop | red in the old order |
| The battery touches the hip clips by 0.35 mm a side on the way out | swing the rear legs out 5 degrees | red with the legs straight down |

The order and the tools: `docs/checklists/build-order.md`.

`check_hole_breakout.py` had a bug of its own: it dropped a mirror or move at the first closing brace, so
106 cuts in 10 parts (mostly the left ones) were measured in the wrong place. Fixed. The 43 openings it
then reported were looked at one by one: 13 are the new nut slots and driver holes, the rest are twins of
holes that were already accepted on the right side, screw heads that open into the servo pocket, and the
far case screws of the thigh (79 to 85 percent of the head seat is backed). None needs a change.

No gate covers strength, real plug sizes, or how a part really prints. `mate_audit` uses the R leg parts mirrored for the L legs.

### Every bought part in the assembly (2026-12-25, evening)

The assembly had only printed parts and a few boxes. `parts_model.py` adds the rest: both circuit boards with
their real components (`board_solids.py`, from KiCad), 4 buck cards, fuse block, 5 V supply, buzzer, SW1, E-stop,
screen, voltmeter, antennas, 4 light pixels, straps, pads, all zip ties, and every screw, nut and brass insert. The screws are
recorded from the build order, not typed again. 257 parts, each against each, standing and walking. It found:

| Problem | Fix | With the fault put back |
|---|---|---|
| **The board model was a mirror image.** KiCad's y points down. All connectors were on the wrong side of the robot | sign, and real solids | red, 1942 mm3 in a buck card |
| **The Arduino Nano's programming pins stand 2.4 mm into the riser deck** | window in the deck | red |
| **The buck cards had no mount**, and U3 and U4 were swapped | 13 posts on the floor plate | red |
| **The standoff holes were too small** (O2.5) for a screw into a brass standoff, and two of those screws are under the battery pocket | O3.4, countersunk from below, first step of the build | build order |
| **The fuse block had no place**, nor the 5 V supply or the buzzer | `fuse_bracket.scad`, tie slots | red with a hole moved |
| **The strap's zip tie runs where the knee bumper sits** | slot in the bumper | red, 146 mm3 on each leg |
| Hip clip ties touch the new fuse bracket with a rear hip rolled in | corners cut off | red, it was found that way |
| Floor plate lay on the foot of the "F" arrow in the trunk (0.9 high) | front edge 0.7 back | red |

**Open: the plugs of the buck wires.** A mated XT30U pair is 20.1 long (maker's drawing). On the power board it
ends at about z 45 to 48, the logic board's underside is at z 47.6. Eight plugs sit under that board, and there is
no room for the wire to bend up. **Calculated.** Plug one in, measure from the board to the top of the plug.

~~Sizes nobody measured: 5 V supply, buzzer, E-stop cap, SW1 bezel, antenna, Jetson plugs, where the fuse block's
foot hole sits. Not in the model: the panel voltmeter (#370).~~ Looked up the same evening. **From drawings and
listings, not from the parts in hand:**

| Part | Size (mm) | Source |
|---|---|---|
| SW1, Blue Sea 8282 | front 24.4 x 48.5, flange 2.0, rocker 12.8 proud (scaled) | maker's drawing |
| Fuse block, Blue Sea 5191 | foot hole 12 from the end (scaled), stud 14.5 from the other end | maker's drawing |
| 5 V supply, SoloGood | 43 x 21 x 8 | listing |
| Voltmeter, diymore 0.28 in | 33 x 11 x 7, panel hole 23 x 10.5 | maker's page |
| E-stop, HB2-ES544 | cap O40, hole O22 | listing |
| Balance buzzer, 1-8S | 40 x 25 x 11. Some listings of the same 5-pack say 46 x 33 x 18 | listings |
| Light pixels, ALITOVE 100 pc | O10 x 3, loose boards, not a strip | listings, thickness from another seller |

What that changed: the voltmeter has a seat, flat behind the screen (`oled_tray.scad`, 15.5 mm longer). ~~The buzzer's
tie slots are 1 mm lower, clear of the E-stop's block.~~ The buzzer is now by the battery's balance plug: foam tape on
the inside of the rear shoulder's front flange, right above the lead notch. A 46 x 33 x 18 one does not fit there. The fuse block's zip tie is 2 mm lower, clear of the stud.
**Still no size, because nothing is bought:** antennas, right-angle Jetson plugs, battery strap. The model holds
room for them. **Not in the model:** loose wires.

## Should fix

| Problem | Detail | Fix |
|---|---|---|
| Servo case screws are too short (1x, gap 2x) | About 4.2 mm air between floor and screw boss in `servo.stl` is not in the length. M2x9 gets 3 to 4 mm of thread, not 6.9 | **Measure the real servo first** (bay face to pilot mouth). Then about M2x12 near, M2x16 far |
| Knee bumper sits 1.5 mm inside the tibia (2x) | Base top was raised into the arm zone across the full width | Raise only outside \|y\| 16.05. Pare the 5 printed ones |
| Screws bottom before they clamp (1x) | Head to neck M3x12, control pod M2x8 | M3x10, M2x6 |
| Cradle screw heads hit the skirt (1x) | 0.45 mm, rear pair also the end wall | Relief pockets |
| E-stop pod column is not braced (1x) | Gussets miss it by 3 mm. About 33 MPa at 100 N, calculated | Join them before the first print |
| Clamp bars do not touch the Jetson case (1x) | 1.2 to 2.8 mm gap over most of it | Measure the case, add a TPU pad |
| ~~4 of 5~~ 3 of 5 cable clip places do not fit the clip (measured again 2026-12-25: femur x84 and tibia x58 do fit) | Coax has no hole pair, the femur groove came after the clip | Done: new part `hip_clip.scad` (TPU, 1 per leg) at the coax tunnel exit, bare ties at the other 2. No tie could pass between the coax wall and the hip servo (0.8 mm), so the coax got a tie groove |
| 3D viewer shows the rear legs wrong (2x) | `gen_viewer.py` moves them, it must yaw them. Hip axis drawn at x -152.8, correct is -129.6 | Same fix as `preview_assembly.py` |

## Not finished

- ~~Buck cards (#366), fuse block (#369),~~ (done, see above) voltmeter (#370): no mount in the CAD.
- D456 screws: no length, and the thread is not confirmed. The holes in `d456_ref.stl` are 4.2 mm.
- ~~Trunk floor: 4 mezzanine holes still need a drill.~~ Printed in, together with the rear slab trim for the boards (2026-12-25, for the trunk reprint).
- `oled_tray`, straps, grommets, cable clips and SW1 are missing from the preview or the viewer.
- No fastener rows for shoulder to trunk, OLED tray, D456 and mezzanine.

## Wrong documents (1x), corrected 2026-12-25

- **`BOM.md:173` still orders M2x22 / M2x25 screws.** `docs/fastener-schedule.md` says that these wreck servos.
- `BOM.md:179-181`: retired mast screws and drill notes. `fastener-schedule.md:25,28,32-33,155`: ear length, battery pattern, deleted OLED bracket.
- `chassis/README.md`: battery pattern, head print side, neck bracket bolts, service steps.
- 8 insert pads for the old D456 mount are still in the two shoulders and in the insert count.

## Checks with the printed parts

A shoulder, a trunk and two shoulder plates are recorded as printed.

1. ~~Offer the shoulder to the trunk. Do the feet stop at the ribs? (2)~~ The printed shoulder is superseded.
2. Trunk: does an M3 nut go into the 4 end slots, and how far? (3)
3. ~~Look along the riser holes. Is there room for a driver? (4)~~
4. Measure the servo: bay face to screw pilot. (screw length)

~~Hold the prints of `shoulder`, `shoulder_sw1`, `coax`, `head_ear`, `l2_adapter` and `control_pod` until these are settled.~~ Reprint list: `docs/checklists/print-batch.md` 1c.

## Not checked

Strength of the fixes, real cable and plug sizes, sliced output, L meshes against the L poses (mirrored R parts were used, volumes match). `trunk.stl` is not watertight; clashes there were also confirmed with ray casts.
