"""The joint angles of every step on the page, and the limits they must stay in.

Angles are URDF angles of the rear-left leg, in degrees: (haa, hfe, kfe).
haa + = leg swings out. hfe + = thigh swings back. kfe - = knee bent (foot comes forward).
The stride is the robot's own trot (nova_locomotion), solved by its own IK. The limits are read
from the URDF, the software envelope and the chassis table. Nothing here is typed from memory.
"""
import math
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / 'ros2_ws/src/nova_ops'), str(ROOT / 'ros2_ws/src/nova_locomotion')]
from nova_locomotion.gait import trot                                   # noqa: E402
from nova_locomotion.kinematics import leg_ik                           # noqa: E402
from nova_ops.rom_envelope import hfe_bounds                            # noqa: E402
from nova_ops.safety_envelope.limits import load_default_limits         # noqa: E402

LEG, SIDE, SERVO_IDS = 'RL', 'left', (7, 8, 9)       # joint_id_map.yaml


def urdf_limits():
    """{joint: (lower, upper)} in degrees for a left leg, from nova.urdf.xacro"""
    s = (ROOT / 'ros2_ws/src/nova_description/urdf/nova.urdf.xacro').read_text()

    def get(n):
        return math.degrees(float(re.search(r'name="%s"\s+value="([-\d.]+)"' % n, s).group(1)))
    return {'haa': (-get('haa_in'), get('haa_out')), 'hfe': (-get('hfe_ext'), get('hfe_fold')),
            'kfe': (-get('kfe_range'), get('kfe_range'))}


URDF = urdf_limits()
_SOFT = load_default_limits()
SOFT = {j: tuple(math.degrees(v) for v in (_SOFT.get(i).lower, _SOFT.get(i).upper))
        for j, i in zip(('haa', 'hfe', 'kfe'), SERVO_IDS)}


def chassis_hfe(haa, kfe):
    """the robot's own posture table: hip pitch range at this roll and knee angle"""
    return tuple(math.degrees(v) for v in hfe_bounds(LEG, math.radians(haa), math.radians(kfe)))


TROT = trot.TrotParams()


def stride_angles(p):
    """p 0..1 over one stride of this leg: 0 to TROT.duty on the floor, then in the air"""
    foot = trot.foot_target((p - trot.PHASE_OFFSET[LEG]) % 1, LEG, TROT)
    return tuple(math.degrees(a) for a in leg_ik.solve_side(SIDE, foot, leg_ik.LegParams(),
                                                            leg_ik.KNEE_FORWARD[LEG], LEG))


def stride(a, b):
    return lambda k: stride_angles(a + (b - a) * k)


def line(a, b):
    return lambda k: tuple(x + (y - x) * k for x, y in zip(a, b))


def held(q):
    return lambda k: q


STAND = stride_angles(0)          # touchdown: the drawn pose, where the stride starts and ends
HFE_IN = chassis_hfe(0, STAND[2])[0]                  # how far the thigh may come toward the body
KNEE_FOLD, KNEE_OPEN = max(SOFT['kfe'][0], URDF['kfe'][0]), SOFT['kfe'][1]   # URDF -108.86, software -109
HAA_IN, HAA_OUT = max(URDF['haa'][0], SOFT['haa'][0]), URDF['haa'][1]   # URDF -15.01: past the table's -15
HAA_SHOWN = 39.      # at HAA_OUT the hip block is against the shoulder: leg_explainer.check_design


def _at(haa=STAND[0], hfe=STAND[1], kfe=STAND[2]):
    return (haa, hfe, kfe)


D = TROT.duty
S = 1 - D                                             # share of the stride in the air
# name -> angles over the step, k = 0 to 1. The order is the order on the page
MOTION = {
    'Standing': held(STAND),
    'Stance': stride(0, D),
    'Lift': stride(D, D + .25 * S),
    'Swing': stride(D + .25 * S, D + .75 * S),
    'Plant': stride(D + .75 * S, 1),
    'Onto a stand': held(STAND),
    'Knee folds': line(STAND, _at(kfe=KNEE_FOLD)),
    'Knee opens': line(_at(kfe=KNEE_FOLD), _at(kfe=KNEE_OPEN)),
    'Knee back': line(_at(kfe=KNEE_OPEN), STAND),
    'Thigh forward': line(STAND, _at(hfe=HFE_IN)),
    'Thigh back': line(_at(hfe=HFE_IN), _at(hfe=URDF['hfe'][1])),
    'Thigh to the middle': line(_at(hfe=URDF['hfe'][1]), STAND),
    'Leg swings out': line(STAND, _at(haa=HAA_SHOWN)),
    'Leg swings in': line(_at(haa=HAA_SHOWN), _at(haa=HAA_IN)),
    'Leg back': line(_at(haa=HAA_IN), STAND),
}
