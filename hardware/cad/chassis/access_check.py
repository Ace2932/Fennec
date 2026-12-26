"""Can it be ASSEMBLED: every bolt reachable, no screw bottoms, every cable has a way through.

check_fit.py asks whether parts overlap where they sit. It does not ask whether a driver
gets to the screw, or whether a cable gets out of the box, so all of these shipped green
(docs/cad-review-2026-12-25.md): ear bolts under the ear blade, cradle bolt heads inside
the riser skirt, screws longer than their bores, a cable slot 2 mm wide under the case.

SCREWS: each one is modelled as head + driver + shank and must touch nothing. The shank is
thinner than the bore, so a hit means wrong length, wrong hole or a blocked driver. The
head must find material to sit on, and the grip (thread past the mating face) must be >= 0.8 d.
The driver is drawn as wide as the head: if the screw can go in straight, so can the key.
CABLES: each one is a round path that must touch nothing.
Run:       python access_check.py
Sabotage:  python access_check.py --from DIR   # STLs in DIR replace the shipped ones
"""
import pathlib
import sys

import manifold3d as m3
import numpy as np
import trimesh
from trimesh.transformations import rotation_matrix as RM, translation_matrix as T

HERE = pathlib.Path(__file__).resolve().parent
ALT = pathlib.Path(sys.argv[sys.argv.index('--from') + 1]) if '--from' in sys.argv else None
HFA, HZ = 141.2, 38.05
TOL = 0.05                      # mm3; mesh noise


def solid(name, M=None, sub='.'):
    p = HERE / sub / f'{name}.stl'
    if ALT and (ALT / p.name).exists():
        p = ALT / p.name
        print(f'   (using {p})')
    m = trimesh.load(p)
    m.merge_vertices(digits_vertex=5)
    me = m3.Mesh(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.uint32))
    me.merge()
    s = m3.Manifold(me)
    if s.status() != m3.Error.NoError or s.volume() < 1:     # refuse a check against nothing
        raise SystemExit(f'{p.name}: not a usable solid ({s.status()})')
    return s.transform(np.asarray(M[:3], float)) if M is not None else s


def shoulder(end):
    return np.array([[0, end, 0, end * HFA], [1, 0, 0, 0], [0, 0, 1, HZ], [0, 0, 0, 1.]])


def rod(a, b, r):
    """Cylinder from a to b."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    M = T(a) @ trimesh.geometry.align_vectors([0, 0, 1], b - a)
    return m3.Manifold.cylinder(np.linalg.norm(b - a), r, r, 48).transform(M[:3])


def path(pts, r):
    out = [rod(a, b, r) for a, b in zip(pts, pts[1:])]
    out += [m3.Manifold.sphere(r, 32).translate(p) for p in pts]
    return m3.Manifold.batch_boolean(out, m3.OpType.Add)


print('-- access_check: screws, drivers, cables --')
PARTS = {n: solid(n) for n in ('head', 'head_ear', 'head_ear_L', 'neck_bracket', 'l2_adapter',
                               'riser_bay', 'jetson_case_mount', 'control_pod')}
_b = trimesh.load(HERE / 'jetson_case_ref.stl').bounds
_c = _b.mean(0)
CASE_M = T([-6.85 - _c[0], -_c[1], 71.9 - _b[0][2]])
PARTS['clamp_bar_+y'] = solid('jetson_clamp_bar')
PARTS['clamp_bar_-y'] = PARTS['clamp_bar_+y'].mirror([0, 1, 0])
PARTS['shoulder_F'] = solid('shoulder_sw1', shoulder(1), '../leg_v6')
PARTS['shoulder_R'] = solid('shoulder', shoulder(-1), '../leg_v6')
# reference bodies: the L2 and the case are vendor shells, so their convex hull stands in
# (conservative) except where a cable starts INSIDE the hull; see L2 below.
_case = trimesh.load(HERE / 'jetson_case_ref.stl')
_case.apply_transform(CASE_M)
_lo, _hi = _case.bounds
CASE = m3.Manifold.cube((_hi - _lo).tolist()).translate(_lo.tolist())
_l2 = trimesh.load(HERE / 'l2_ref.stl')
_l2.apply_transform(T([126.5, 0, 133]) @ RM(np.radians(-22), [0, 0, 1]) @ T([-7.7, -14.66, 6.7]))
L2 = m3.Manifold.hull_points(np.asarray(_l2.vertices, np.float32))

bad = []


def hits(body, skip=(), extra=None):
    out = []
    for n, s in {**PARTS, **(extra or {})}.items():
        v = (body ^ s).volume() if n not in skip else 0
        if v > TOL:
            out.append(f'{n} {v:.1f}mm3')
    return out


def screw(name, seat, direction, d, length, clamped, driver=60, skip=(), extra=None):
    """seat = under the head; direction = the way the screw points; clamped = seat to mating face."""
    seat, u = np.asarray(seat, float), np.asarray(direction, float)
    hr, hh = {2: (1.9, 2.0), 3: (2.75, 3.0)}[d]              # ISO 4762 socket head
    g = 0.02
    msgs = []
    for what, body in (('shank', rod(seat + g * u, seat + length * u, d / 2)),
                       ('head/driver', rod(seat - g * u, seat - (hh + driver) * u, hr))):
        msgs += [f'{what} in {h}' for h in hits(body, skip, extra)]
    ring = rod(seat, seat + 0.2 * u, hr) - rod(seat - u, seat + u, 0.6 * d)     # is there a seat?
    on = max((ring ^ s).volume() for s in PARTS.values()) / ring.volume()
    if on < 0.4:
        msgs.append(f'head seats on {on:.0%}')
    grip = length - clamped
    if grip < 0.8 * d:
        msgs.append(f'grip only {grip:.2f}')
    print(f'   {"FAIL" if msgs else "OK  "} {name}: M{d}x{length}, grip {grip:.2f}'
          + ('  ' + '; '.join(msgs) if msgs else ''))
    if msgs:
        bad.append(name)


def cable(name, pts, r, extra=None):
    h = hits(path(pts, r), extra=extra)
    print(f'   {"FAIL" if h else "OK  "} {name}: O{2 * r:g} path' + ('  hits ' + '; '.join(h) if h else ''))
    if h:
        bad.append(name)


# ---- screws -------------------------------------------------------------------------------
# ears go on LAST, so their drivers must also clear the seated L2
for sy, side in ((1, 'R'), (-1, 'L')):
    for x, y in ((74.5, 4), (83.5, 17)):
        screw(f'ear {side} ({x},{sy * y})', (x, sy * y, 135), (0, 0, -1), 3, 8, 4, 100, extra={'L2': L2})
for y in (-9, 9):       # before the ears and the neck go on, from below
    screw(f'L2 adapter rear (114,{y})', (114, y, 123.5), (0, 0, 1), 3, 8, 4.5, 30, skip=('neck_bracket',))
for y in (-10, 10):
    for z in (89, 100):
        screw(f'head to neck ({y},{z})', (115.95, y, z), (1, 0, 0), 3, 10, 5.05, 40)
for y in (-10, 10):
    for z in (61, 66):
        screw(f'control pod ({y},{z})', (-70, y, z), (1, 0, 0), 2, 6, 3.5, 25, skip=('shoulder_R',))
for x, y in ((47.3, 50.35), (47.3, -50.35), (-59, 50.35), (-59, -50.35)):
    # riser upside down on the bench: driver comes up through the open bottom
    screw(f'cradle tie ({x},{y})', (x, y, 67.4), (0, 0, 1), 2, 8, 4.5, 60)
    screw(f'clamp bar ({x},{y})', (x, y, 107.3), (0, 0, -1), 2, 8, 4.5, 60)

# ---- cables -------------------------------------------------------------------------------
# L2 pigtail: from its exit slot in the rear rim, down behind the neck, over the front
# shoulder flange, through the riser's front window into the bay
cable('L2 pigtail', [(97, 12, 130), (97, 12, 67), (80, 5, 62.5), (52, 5, 62.5)], 3)
# Jetson -Y ports: down between the case and the cradle rail (5 mm), turn in under the deck.
# Routed BEFORE the case goes in, so no plug has to pass.
for x in (-21, 0, 21):
    cable(f'Jetson side cable x{x}', [(x, -49.48, 84), (x, -49.48, 66), (x, -48.5, 58), (x, -48.5, 40)],
          2.4, extra={'jetson_case': CASE})

# ---- E-stop slap: the pod's feet must be over solid shoulder, 0.1..0.6 above it -----------
gap = PARTS['control_pod'].min_gap(PARTS['shoulder_R'], 5)
area = (PARTS['control_pod'].translate([0, 0, -1]) ^ PARTS['shoulder_R']).volume()
ok = 0.1 <= gap <= 0.6 and area > 50
print(f'   {"OK  " if ok else "FAIL"} control pod feet: gap to the rear shoulder {gap:.2f}, '
      f'contact after 1 mm of sag {area:.0f} mm3')
if not ok:
    bad.append('control pod feet')

print(f'== {"FAIL: " + ", ".join(bad) if bad else "PASS"}')
sys.exit(bool(bad))
