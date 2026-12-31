"""The rear-left leg as solids, placed with the repo's own assembly maths. No page text here.

Page frame, mm: origin on the hip roll axis, +x = robot forward, +y = robot left (outboard
for this leg), +z = up. The same orientation as the URDF, so the angles here are URDF angles.

Every placement comes from mate_audit.place() / assembly_check.leg(), which build the right
leg in the coax frame. The left leg is its mirror: page = swap(x, y) of that frame. The
L-named STLs are used, moved rigidly (their own mirror cancels the swap).
"""
import pathlib
import sys

import manifold3d as m3
import numpy as np
from trimesh.transformations import rotation_matrix
from trimesh.transformations import translation_matrix as T

CAD = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CAD))
import mate_audit as ma          # noqa: E402  (it also changes directory to hardware/cad)
import parts_model as pm         # noqa: E402
from cad_assets import asset     # noqa: E402

LG = CAD / 'leg_v6'


def R(deg, axis, point=None):
    return rotation_matrix(np.radians(deg), axis, point)


def mirror(axis):
    M = np.eye(4)
    M['xyz'.index(axis), 'xyz'.index(axis)] = -1
    return M


# ---- frames (all as in mate_audit.place / assembly_check.leg) ---------------------------
P = np.array([[0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.]])       # coax frame -> page
H0 = T([33.8, 11.6, -9.5]) @ R(180, [0, 0, 1]) @ R(90, [0, 1, 0])             # thigh frame, hanging straight
K0 = H0 @ T([106.9, 0, 0])                                                    # shin frame, knee straight
FRAME = {'I': np.eye(4), 'H': H0, 'K': K0}
HIP = (P @ H0)[:3, 3]            # a point on the hip pitch axis (axis = page y)
KNEE = (P @ K0)[:3, 3]           # a point on the knee axis (axis = page y)
FOOT = (P @ K0 @ [129, 0, -30.5, 1])[:3]          # the toe post centre: what leg_ik calls the foot
ROLL_ORIGIN = np.array([-141.2, 39.05, 38.05])    # hip roll axis, rear left, in the trunk frame
TRUNK = T(-ROLL_ORIGIN)                           # trunk frame -> page
SHOULDER = TRUNK @ np.array([[0, -1, 0, -141.2], [1, 0, 0, 0], [0, 0, 1, 38.05], [0, 0, 0, 1.]])


def joints(haa, hfe, kfe):
    """{link: 4x4} from the straight leg, for URDF joint angles in degrees (rear-left leg)"""
    hip = R(haa, [1, 0, 0])
    thigh = hip @ R(hfe, [0, 1, 0], HIP)
    return {'body': np.eye(4), 'hip': hip, 'thigh': thigh, 'shin': thigh @ R(kfe, [0, 1, 0], KNEE)}


# ---- solids, all placed with the leg hanging straight ------------------------------------
def stl(path, M):
    return ma.solid(str(path)).transform(M[:3])


def union(*s):
    return m3.Manifold.batch_boolean(list(s), m3.OpType.Add)


def servo(M):
    """-> (case, horn disc, wheel disc) of assets/servo.stl, spline on the frame's z axis.
    The mesh's horn face is at z 18.7; the calipered face is 17.75 (leg_v6_common.scad HORN_Z1),
    and the wheel face is -17.75 (mesh -17.7). Both discs are moved to the caliper numbers."""
    whole = stl(asset('servo.stl'), T([-12.5, 0, 0]))
    horn, wheel, case = [], [], []
    for c in whole.decompose():
        z0, z1 = c.bounding_box()[2], c.bounding_box()[5]
        (horn if z0 > 10 and z1 > 19 else wheel if z1 < -15 else case).append(c)   # horn: with its spline
    assert horn and wheel and case, 'servo.stl no longer splits into case, horn and wheel'
    case, horn, wheel = union(*case), union(*horn), union(*wheel)
    drop = horn.bounding_box()[5] - 1.5 - 17.75          # the centre screw head stands 1.5 proud
    assert .5 < drop < 1.2, drop
    horn = horn.translate([0, 0, -drop]) - case           # its spline stays inside the case
    wheel = wheel.translate([0, 0, -17.75 - wheel.bounding_box()[2]])
    return tuple(s.transform(M[:3]) for s in (case, horn, wheel))


def screws(name, what='leg'):
    """fasteners recorded from the build order (parts_model), placed at their seats"""
    if what == 'leg':
        frame = dict((n, f) for n, f, *_ in pm.names('leg'))[name]
        return pm.solid('leg', name).transform((P @ FRAME[frame])[:3])
    return pm.solid('trunk', name).transform(TRUNK[:3])


def ties(*names):
    return union(*(screws(n) for n in names))


def build():
    """{key: (link, manifold)}. link: which joint chain carries it: body, hip, thigh or shin."""
    flip, mx, my = R(180, [0, 0, 1]), mirror('x'), mirror('y')
    roll = servo(P @ R(-90, [0, 1, 0]) @ R(90, [1, 0, 0]) @ my)     # my: the servo mesh is y-symmetric,
    pitch = servo(P @ H0 @ flip @ my)                               # so this is a real turn of the real
    knee = servo(P @ K0 @ flip @ my)                                # servo, not a mirrored one
    plate_side = [c for c in screws('insert shoulder R, plate', 'trunk').decompose()
                  if c.bounding_box()[1] + ROLL_ORIGIN[1] > 0]
    assert len(plate_side) == 4, len(plate_side)
    clip = {k: T(ma.CLIPS[k]) @ R(180, [1, 0, 0]) for k in ('femur', 'tibia')}
    out = {
        # body: does not move when the leg moves
        'shoulder': ('body', stl(LG / 'shoulder.stl', SHOULDER)),
        'plate': ('body', stl(LG / 'shoulder_plate.stl', SHOULDER)),
        'grommet': ('body', stl(LG / 'grommet_insert.stl', SHOULDER @ T([32, -72.5, -26]) @ R(90, [1, 0, 0]))),
        'roll_horn': ('body', roll[1]),
        'roll_wheel': ('body', roll[2]),
        'sc_plate_deck': ('body', screws('screw plate to deck, R, side +y', 'trunk')),
        'in_deck': ('body', union(*plate_side)),
        'sc_roll_horn': ('body', screws('screw roll, servo side, R, side +y', 'trunk')),
        'sc_roll_wheel': ('body', screws('screw roll, wheel side, R, side +y', 'trunk')),
        # hip: rolls with the hip roll joint
        'roll_servo': ('hip', roll[0]),
        'sc_roll_case': ('hip', screws('screw roll servo case')),
        'hip_block': ('hip', stl(LG / 'coax_L.stl', P @ mx)),
        'outer_block': ('hip', stl(LG / 'coax_hfe_block_L.stl', P @ mx)),
        'in_block': ('hip', screws('insert hip block')),
        'sc_block': ('hip', screws('screw outer block to hip block')),
        'hip_strap': ('hip', stl(LG / 'strap.stl', P @ T([0, -18.55, -31]) @ R(90, [1, 0, 0]) @ R(90, [0, 0, 1]) @ my)),
        'hip_clip': ('hip', stl(LG / 'hip_clip.stl', P @ T([0, 0, -38.4]) @ R(180, [0, 1, 0]) @ mx)),
        'ties_hip': ('hip', union(ties('tie_strap_coax'), ma.hip_ties().transform(P[:3]))),
        'pitch_horn': ('hip', pitch[1]),
        'pitch_wheel': ('hip', pitch[2]),
        'sc_pitch_horn': ('hip', screws('screw hip, servo side')),
        'sc_pitch_wheel': ('hip', screws('screw hip, wheel side')),
        # thigh: swings with the hip pitch joint
        'pitch_servo': ('thigh', pitch[0]),
        'sc_pitch_case': ('thigh', screws('screw hip servo case')),
        'thigh': ('thigh', stl(LG / 'femur_L.stl', P @ H0 @ mirror('z'))),
        'knee_arm': ('thigh', stl(LG / 'knee_arm.stl', P @ H0 @ T([59, 0, 17.75]) @ my)),
        'in_thigh': ('thigh', screws('insert thigh')),
        'sc_arm_thigh': ('thigh', screws('screw knee arm to thigh')),
        'clip_thigh': ('thigh', stl(LG / 'cable_clip.stl', P @ H0 @ clip['femur'] @ my)),
        'ties_thigh': ('thigh', ties('tie_femur', 'tie_clip_femur')),
        'knee_horn': ('thigh', knee[1]),
        'knee_wheel': ('thigh', knee[2]),
        'sc_knee_horn': ('thigh', screws('screw knee arm to servo')),
        'sc_knee_wheel': ('thigh', screws('screw knee, wheel side')),
        # shin: swings with the knee joint
        'knee_servo': ('shin', knee[0]),
        'sc_knee_case': ('shin', screws('screw knee servo case')),
        'shin': ('shin', stl(LG / 'tibia_L.stl', P @ K0 @ mirror('z'))),
        'knee_strap': ('shin', stl(LG / 'strap.stl', P @ K0 @ T([31, 0, 17.9]) @ my)),
        'bumper': ('shin', stl(LG / 'knee_bumper.stl', P @ K0 @ my)),
        'clip_shin': ('shin', stl(LG / 'cable_clip.stl', P @ K0 @ clip['tibia'] @ my)),
        'ties_shin': ('shin', ties('tie_strap_tib', 'tie_tibia', 'tie_clip_tibia')),
        'shoe': ('shin', stl(asset('SM3_Foot.stl'),
                             P @ K0 @ T([129, 0, -30.5]) @ R(54, [0, 0, 1]) @ T([0, -7., 0]) @ mirror('z'))),
    }
    hulls = [h for h in ma.HULL if 'chassis' not in str(h[0])]     # the trunk's boards and lidar are not here
    assert not hulls, f'a convex hull stood in for a real mesh: {hulls}'
    empty = [k for k, (_, s) in out.items() if s.is_empty() or s.volume() <= 0]
    assert not empty, empty
    return out


def float_along(a, b, d, hi=3.0):
    """mm that solid a can move along unit vector d before it goes (further) into solid b"""
    def overlap(t):
        return (a.translate(tuple(t * np.asarray(d, float))) ^ b).volume()
    base, lo = overlap(0), 0.
    assert overlap(hi) > base + .01, 'nothing is in the way'
    for _ in range(12):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if overlap(mid) > base + .01 else (mid, hi)
    return lo


def mirror_errors(solids):
    """the L-STL placements against the mirrored R placements of mate_audit: share of volume that differs"""
    R_parts = {'hip_block': ('coax_R.stl', np.eye(4)), 'outer_block': ('coax_hfe_block.stl', np.eye(4)),
               'thigh': ('femur_R.stl', H0), 'shin': ('tibia_R.stl', K0)}
    out = {}
    for key, (f, M) in R_parts.items():
        a, b = solids[key][1], stl(LG / f, P @ M)
        out[key] = ((a - b).volume() + (b - a).volume()) / b.volume()
    return out
