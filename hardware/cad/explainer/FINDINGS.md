# What the leg page's check turned up (rear-left leg, leg_v6)

No CAD, STL, URDF or limits file was changed. Nothing here was tried on the real robot.

Labels: **ran** (code executed, number read from its output), **read** (from a repo file),
**calculated** (arithmetic on those). "Builder" wrote the page. "Independent check" is a second pass
with its own placement from the scad files (manifold3d, trimesh signed distance, a fresh OpenSCAD
compile).

## 1. Outward roll has no margin at the URDF limit

A corner of the hip block (40 mm outboard of the roll axis, 16 mm up, radius 43.1) reaches the outer
side face of the shoulder deck (|x| = 59.4 in the trunk frame), along a 32 mm line.

| Roll | Gap, hip block to deck side face |
|---|---|
| 38 deg | 1.320 mm |
| 39 deg | 0.667 mm |
| 39.992 deg (URDF `haa_out` 0.698 rad) | 0.012 mm |
| 40.011 deg | first overlap |

- Sensitivity: 0.66 mm per degree of roll; 1 mm of gap per 1 mm of sideways error in the roll axis
  (deck moved 1 mm either way at 39 deg: 1.623 mm and contact).
- A separate, constant 0.500 mm to the rear wall is designed and holds from 20 to 40 deg. It is not
  this gap.
- The software holds roll to 15 deg today, so it is not reachable now.
- **ran** (builder); contact angle and limit confirmed by the independent check.

### Why the gates do not see it

Both roll sweeps, `chassis/check_fit.py` (LA-22a) and `leg_v6/check_fit.py` (`shoulder_checks`),
count sampled points inside the solid. They report 0 points at +-40 and deliberately discard the hit
at 45 (`abs(ang) <= 40`). Neither has a clearance floor for the deck at 40, the way the coax
rim-to-plate check has one (`>= 0.9` mm). **read** (code); the 0 and 45 deg counts come from the
independent check, the builder did not re-run these gates.

## 2. The URDF inboard roll limit is past the posture table

`haa_in` 0.262 rad is 15.011 deg. The table's column is -15. At -15.011 deg `hfe_bounds` returns
[0, 0] (hip pitch blocked); at -15.000 deg it returns [-14.3, 93.5]. **ran** (builder), confirmed by
the independent check.

## 3. Knee limit: software and URDF differ

Software 109 deg, URDF `kfe_range` 1.90 rad = 108.86 deg. **read** and **calculated** (builder),
confirmed by the independent check.

## 4. Rear feet run on a non-round part of the shoe; front feet do not

The SM3 shoe is round about the foot post to about +-0.05 mm from roughly -60 to +10 deg of shin
pitch as the front feet carry it (designed around -36, `leg_v6/check_shoe.py`). The rear feet carry it
turned fore-aft, so their stance falls outside that band.

| Trot stance, shin pitch -41 to -23 deg | Front | Rear |
|---|---|---|
| Foot post to lowest shoe point | 16.98 to 17.02 mm | 17.12 to 17.98 mm |
| Change over stance | 0.04 mm | 0.857 mm |
| At touchdown | 17.02 mm | 17.98 mm (0.96 mm more than front) |

**ran** (builder, four legs through the robot's own trot and IK). The page and its test cover the
rear-left leg only.

## 5. The servo mesh's drive disc and the calipered face do not agree

`assets/servo.stl` has its drive disc face 0.95 mm above the 17.75 that `leg_v6_common.scad`
(`HORN_Z1`, calipered disc-to-disc 35.5) uses; with the raw mesh it overlaps the knee arm and the
shoulder plate by 134.55 mm3. The page moves the disc to 17.75. **ran** (overlap, mesh), **read**
(caliper value).

Open: `dimensions.md` disagrees with itself. The rev 3 paragraph says face 17.75; line 47 (calipered
2026-08-03) says the disc is at z 16.25..18.65 and matches the mesh. If line 47 is right, the mesh is
right and the arms seat differently. Someone with the servo and calipers should settle it.

## Who checked what

| Finding | Builder | Independent check |
|---|---|---|
| 1 roll margin | ran | confirmed contact angle, limit, gap at the limit; corrected the 39 deg gap |
| 2 inboard limit | ran | confirmed |
| 3 knee limit | read | confirmed |
| 4 shoe | ran | corrected the first wording; numbers re-run by the builder |
| 5 servo disc | ran, read | confirmed |
