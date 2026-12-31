"""The check for the page: joint limits, the joint axes against the IK, and the design guards.

From the repo root (pytest also finds the tests; needs the mechanism-explainer skill, takes about a minute):
  uv run --no-project --python 3.12 --with cadquery --with trimesh --with manifold3d --with numpy \
    --with scipy --with networkx python -B hardware/cad/explainer/test_leg_explainer.py
"""
import functools
import math
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import leg_explainer as le        # noqa: E402
import leg_geometry as g          # noqa: E402
import leg_motion as mo          # noqa: E402

TOL = .05                        # degrees: the URDF writes its limits as radians to 3 places
WALKING = ('Standing', 'Stance', 'Lift', 'Swing', 'Plant')


def test_every_step_stays_inside_the_joint_limits():
    for name, f in mo.MOTION.items():
        for k in np.linspace(0, 1, 401):
            q = f(float(k))
            limits = [('URDF', j, v, mo.URDF[j]) for j, v in zip(('haa', 'hfe', 'kfe'), q)]
            limits += [('software', j, v, mo.SOFT[j]) for j, v in zip(('haa', 'hfe', 'kfe'), q)
                       if name in WALKING or j != 'haa']   # the roll steps show the model's range, past the homing hold
            limits.append(('chassis table', 'hfe', q[1], mo.chassis_hfe(q[0], q[2])))
            for which, joint, v, (lo, hi) in limits:
                assert lo - TOL <= v <= hi + TOL, f'{name}: {joint} {v:.2f} is outside the {which} limit {lo:.2f} to {hi:.2f}'


def test_the_cad_axes_put_the_foot_where_the_robots_ik_does():
    p = mo.leg_ik.LegParams()
    home = np.linalg.inv(g.joints(0, 0, 0)['shin'])
    for q in ((0, 0, 0), mo.STAND, (20, 30, -70), (-15, -40, -109), (39, 60, -20)):
        cad = (g.joints(*q)['shin'] @ home @ [*g.FOOT, 1])[:3] - [le.HIP_X, 0, 0]   # IK x=0 is under the pitch axis
        ik = 1000 * np.array(mo.leg_ik.forward_kinematics([math.radians(a) for a in q], p))
        assert np.allclose(cad, ik, atol=.05), f'at {np.round(q, 1)} the CAD foot is at {cad.round(2)}, the IK says {ik.round(2)}'


@functools.lru_cache(None)
def raw():
    return g.build()


def test_the_design_guards_pass():
    le.check_design(raw())


def test_the_design_guards_can_fail():
    """a check_design that looks at nothing would pass the test above"""
    link, shoulder = raw()['shoulder']
    try:
        le.check_design({**raw(), 'shoulder': (link, shoulder.translate([0, 1, 0]))})
    except AssertionError:
        return
    raise AssertionError('check_design passed a shoulder moved 1 mm')


if __name__ == '__main__':
    for name, f in list(globals().items()):
        if name.startswith('test_'):
            f()
            print('ok', name)
