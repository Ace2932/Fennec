"""Everything on the robot that is NOT one of our printed STLs, as simple solids at its seat.

Bought parts, brass, screws, nuts, zip ties, straps, pads. mate_audit.place() adds them all, so
the overlap gate, the gait gate and the 3D views see the whole robot, not just the prints.
Until 2026-12-25 they were in no assembly: a buck drawn half its size and a fuse with no seat
passed every check (docs/cad-review-2026-12-25.md).

Screws, nuts and inserts are not typed here. They are recorded from the build order in
assembly_check.py, so a screw that gate turns is the screw drawn.

`how` says what a size rests on: measured (caliper), sheet (maker's drawing or listing),
NOT BOUGHT (room reserved, there is no part to size yet), ASSUMED (nobody has checked: do not
trust a clearance to it). Loose wires are not drawn.
List them all:  python parts_model.py
"""
import functools
import sys

import manifold3d as m3
import numpy as np
from trimesh.geometry import align_vectors
from trimesh.transformations import rotation_matrix, translation_matrix as T

sys.path.insert(0, 'chassis')


def R(d, a):
    return rotation_matrix(np.radians(d), a)


def box(x0, x1, y0, y1, z0, z1):
    return m3.Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def cyl(d, z0, z1, x=0., y=0., n=32):
    return m3.Manifold.cylinder(z1 - z0, d / 2, d / 2, n).translate([x, y, z0])


def put(s, M):
    return s.transform(np.asarray(M, float)[:3])


def add(*s):
    return m3.Manifold.batch_boolean(list(s), m3.OpType.Add)


def tie(w, h, head=0, t=1.2, b=2.5):
    """closed zip tie round a w x h opening centred on 0, band in the xy plane; head on +y (or -y)"""
    ring = box(-w / 2 - t, w / 2 + t, -h / 2 - t, h / 2 + t, -b / 2, b / 2) - box(-w / 2, w / 2, -h / 2, h / 2, -b, b)
    y0, y1 = (h / 2, h / 2 + 3.5) if head >= 0 else (-h / 2 - 3.5, -h / 2)
    return add(ring, box(-2.5, 2.5, y0, y1, -2.25, 2.25))


def tie_yz(x, y, z0, z1, head=0, b=2.5):
    """a tie across a leg link: through the two holes at +-y, from z0 to z1 (inside faces)"""
    M = np.array([[0, 0, 1, x], [1, 0, 0, 0], [0, 1, 0, (z0 + z1) / 2], [0, 0, 0, 1.]])
    return put(tie(2 * y - 1.2, z1 - z0, head, b=b), M)


# ---- the four buck cards ------------------------------------------------------------------
def buck(ref):
    import power_board_model as b
    _, x, y, w, d, h, holes = b.BUCKS[ref]
    z = b.FLOOR_TOP_Z - .1 + b.BUCK_POST_H
    s = add(box(-w / 2, w / 2, -d / 2, d / 2, 0, 1.6), box(-w / 2 + 1, w / 2 - 1, -d / 2 + 1, d / 2 - 1, 1.6, h))
    for u, v in holes:
        s -= cyl(2.18, -1, 3, u, v)
        s -= cyl(5, 1.6, h + 1, u, v)          # no part stands beside a hole
    return s.translate([x, y, z])


HEX = 5.5 / 3 ** .5
STANDOFF = [(x, y) for x in (-40.5, 33.5) for y in (-33, 33)]


def standoffs(z):
    """one storey of M3x20 brass hex, 5.5 across flats, its stud up through the board"""
    return add(*(add(m3.Manifold.cylinder(20, HEX, HEX, 6).translate([x, y, z]) - cyl(3, z - 1, z + 21, x, y),
                     cyl(3, z + 20, z + 24, x, y)) for x, y in STANDOFF))


def board_nuts():
    return add(*(m3.Manifold.cylinder(2.4, HEX, HEX, 6).translate([x, y, 49.22]) - cyl(3, 48, 52, x, y) for x, y in STANDOFF))


def ribbon():
    """2x6 ribbon, power J20 to logic J20, round the logic board's -y edge"""
    return add(box(-.5, 15.5, -43, -28, 41, 42), box(-3.5, 12, -43, -42, 41, 60), box(-11.5, 4.5, -43, -28, 59, 60))


# ---- fuse block, 5 V supply, buzzer: the rear shoulder's back wall ------------------------------
FUSE = np.array([[0, 0, -1, -113.1], [-1, 0, 0, 0], [0, 1, 0, 41.5], [0, 0, 0, 1.]])     # fuse_bracket.scad


FOOT_HOLE = 12.       # from the foot's end: scaled off Blue Sea's 5191 drawing, +-0.5


def fuse_block():
    y = -30.8
    foot = box(-10, 10, y, y + 33, 6, 8.5) - cyl(11.1, 0, 20, 0, y + FOOT_HOLE)
    fuse = box(-10, 10, y + 37, y + 61.6, 17, 44.5)              # fuse, ring lug, nut and boot: an envelope
    return put(add(foot, box(-10, 10, y + 32.6, y + 61.6, 6, 17), fuse, cyl(7.8, 44.5, 52.5, 0, y + 47.1)), FUSE)


def fuse_screw():
    y = -30.8 + FOOT_HOLE
    nut = m3.Manifold.cylinder(2.4, 5.5 / 3 ** .5, 5.5 / 3 ** .5, 6).rotate([0, 0, 30]).translate([0, y, 1.7]) - cyl(3, 0, 9, 0, y)
    return put(add(cyl(15, 8.5, 9.7, 0, y), cyl(5.5, 9.7, 12.7, 0, y), cyl(2.95, 1.7, 9.8, 0, y), nut), FUSE)


def wall_tie(y, x1):
    M = np.array([[1, 0, 0, (x1 - 113.7) / 2], [0, 0, 1, y], [0, 1, 0, 29], [0, 0, 0, 1.]])
    return put(tie(x1 + 113.1 + .6, 25, 0).mirror([0, 1, 0]), M @ np.diag([1, 1, -1, 1]))


def belly_strap():
    x = (-76.5, -67.8)
    ring = box(*x, -28.7, 28.7, -36.95, .95) - box(x[0] - 1, x[1] + 1, -27.4, 27.4, -35.85, -.15)
    return ring


def oled():
    s = box(-15.3, 15.3, -13.65, 13.65, 0, 1.6)
    for a in (1, -1):
        for b in (1, -1):
            s -= cyl(2.5, -1, 3, 13.05 * a, 11.4 * b)
    return add(s, box(-12, 12, -9.5, 9.5, 1.6, 3.4)).translate([-131.5, 0, 86.65])


def voltmeter():
    """flat behind the screen, digits up through the tray, ears against its underside"""
    return add(box(-162.7, -151.7, -16.5, 16.5, 88.45, 90.05), box(-162.4, -152, -11.4, 11.4, 90.05, 95.45))


def sw1_front():
    """2.0 flange, then the rocker 48.5 x 24.4, 12.8 proud"""
    return add(box(113.1, 115.13, -11.2, 13.2, 18.75, 67.25), box(115.13, 125.9, -11.2, 13.2, 18.45, 67.55))


def pixels(side):
    """2 loose WS2812B on their round boards, on the skirt"""
    s = add(*(cyl(10, 55, 58).rotate([-90, 0, 0]).translate([x, 0, 47]) for x in (-40, 40)))
    return s if side > 0 else s.mirror([0, 1, 0])


def antenna(side):
    M = T([80, 10, 0]) @ R(45, [0, 0, 1]) @ T([-80, -10, 0]) @ T([71, 50, 0])
    s = put(add(cyl(6.2, 200, 217), cyl(9, 213, 215.5, n=6), cyl(9, 217, 325)), M)
    return s if side > 0 else s.mirror([0, 1, 0])


def plugs():
    """right-angle plugs on the -y port face, turned down into the three deck bays"""
    return add(*(box(x - w / 2, x + w / 2, -60, -47.3, 77, 90) + box(x - 3.5, x + 3.5, -51.6, -47.3, 60, 77)
                 for x, w in ((-21, 12), (0, 15), (21, 12))))


# name -> (group, how, solid in the trunk frame)
TRUNK = {
    'buck_U1': ('elec', 'sheet: Pololu D42V110F7, leg 7.5 V', lambda: buck('U1')),
    'buck_U2': ('elec', 'sheet: Pololu D42V110F12, hip 12 V', lambda: buck('U2')),
    'buck_U3': ('elec', 'sheet: Pololu D24V22F12, lidar 12 V', lambda: buck('U3')),
    'buck_U4': ('elec', 'sheet: Pololu D42V55F12, Jetson 12 V', lambda: buck('U4')),
    'standoffs_low': ('screw', 'sheet: 4 x M3x20 brass', lambda: standoffs(6.)),
    'standoffs_up': ('screw', 'sheet: 4 x M3x20 brass', lambda: standoffs(27.62)),
    'board_nuts': ('screw', '4 x M3', board_nuts),
    'ribbon_J20': ('elec', 'ASSUMED path', ribbon),
    'fuse_block': ('elec', 'measured outside; sheet: Blue Sea 5191 drawing, foot hole and stud', fuse_block),
    'fuse_screw': ('screw', 'M3x8, O15 washer, nut', fuse_screw),
    'tie_fuse': ('soft', 'zip tie', lambda: put(tie(2 * 12.9 + .8, 44.7, 0), FUSE @ T([0, 9, 23.85]) @ R(90, [1, 0, 0]))),
    'ubec_5V': ('elec', 'sheet: SoloGood listing, 43 x 21 x 8', lambda: box(-107.6, -99.6, 2.5, 45.5, 18.5, 39.5)),
    'ubec_pad': ('soft', '1.5 mm foam tape', lambda: box(-109.1, -107.6, 21, 36, 20, 28)),
    'tie_ubec': ('soft', 'zip tie', lambda: wall_tie(24, -99.5)),
    'buzzer': ('elec', 'sheet: 1-8S buzzer listings, 40 x 25 x 11 (some say 46 x 33 x 18)', lambda: box(-107.6, -96.6, -44, -4, 16.5, 41.5)),
    'buzzer_pad': ('soft', '1.5 mm foam tape', lambda: box(-109.1, -107.6, -36, -21, 20, 28)),
    'tie_buzzer': ('soft', 'zip tie', lambda: wall_tie(-24, -96.5)),
    'battery_strap': ('soft', 'NOT BOUGHT: hook and loop, cut to 9 x 1.2; slots are 16 wide', belly_strap),
    'estop_cap': ('elec', 'sheet: Mxuteuk listing, cap O40, 77 long',
                  lambda: add(cyl(21.8, 90, 98, -87), cyl(30, 95, 98, -87), cyl(40, 98, 119, -87))),
    'sw1_bezel': ('elec', 'sheet: Blue Sea Contura drawing', sw1_front),
    'oled': ('elec', 'measured', oled),
    'voltmeter': ('elec', 'sheet: diymore listing, 33 x 11 x 7, hole 23 x 10.5', voltmeter),
    'antenna_+y': ('elec', 'NOT BOUGHT: room for a 108 whip', lambda: antenna(1)),
    'antenna_-y': ('elec', 'NOT BOUGHT: room for a 108 whip', lambda: antenna(-1)),
    'led_+y': ('elec', 'sheet: 2 pixels, O10 x 3; ASSUMED place on the skirt', lambda: pixels(1)),
    'led_-y': ('elec', 'sheet: 2 pixels, O10 x 3; ASSUMED place on the skirt', lambda: pixels(-1)),
    'jetson_plugs': ('elec', 'NOT BOUGHT: the room there is, 12.7 out from the case', plugs),
    'ties_deck': ('soft', '2 zip ties, Jetson cables on the deck ribs',
                  lambda: add(*(put(tie(3, 9.4, -1), T([x, -56.4, 60])) for x in (-10.5, 10.5)))),
    'clamp_pads': ('soft', '4 rubber or foam pads, 2 thick, cut by hand',
                   lambda: add(*(box(x - 6, x + 6, *sorted((s * 41.6, s * 46.5)), 101.2, 102.8)
                                 for x in (-18.85, 5.15) for s in (1, -1)))),
}
# name -> (link frame, group, how, solid in that frame). Frames: I hip block, H thigh, K shin
LEG = {
    'tie_strap_coax': ('I', 'soft', 'zip tie', lambda: put(tie(30, 43.25, -1), T([0, .575, -31]))),
    'tie_strap_tib': ('K', 'soft', 'zip tie', lambda: tie_yz(31, 15.6, -22.2, 20.4, 1)),
    'tie_clip_femur': ('H', 'soft', 'zip tie', lambda: tie_yz(84, 5, -33, -22.6, -1)),
    'tie_clip_tibia': ('K', 'soft', 'zip tie', lambda: tie_yz(58, 5, -28.6, 14.3, -1)),
    'tie_femur': ('H', 'soft', 'zip tie', lambda: tie_yz(44, 5, -23, 14.7, -1)),
    'tie_tibia': ('K', 'soft', 'zip tie', lambda: tie_yz(44, 5, -23, 14.7, -1)),
}
# who carries each fastener that assembly_check.build_leg() turns
FRAME = {'knee servo case': 'K', 'thigh': 'H', 'hip servo case': 'H', 'knee, wheel side': 'H',
         'knee arm to servo': 'H', 'knee arm to thigh': 'H'}
RECORDING = False


def screw_body(seat, point, kind, length):
    d = int(kind[1])
    hd, hh = {'C3': (5.5, 3.), 'B3': (5.7, 1.65), 'K3': (5.5, 1.25), 'C2': (3.8, 2.), 'K2': (3.8, .9)}[kind]
    head = (m3.Manifold.cylinder(hh, hd / 2, d / 2, 24) if kind[0] == 'K' else cyl(hd, -hh, 0, n=24))
    return put(add(head, cyl(d - .05, 0, length, n=16)), T(seat) @ align_vectors([0, 0, 1], point))


def bore(part, q, into, r):
    """depths along `into` at which the part has a bore of radius r (same test as assembly_check.insert)"""
    p = put(part, np.linalg.inv(T(q) @ align_vectors([0, 0, 1], into)))
    ring, core = cyl(2 * r + 1, 0, .2) - cyl(2 * r + .2, 0, .2), cyl(2 * r - .2, 0, .2)
    z = [z for z in np.arange(-3, 25, .25) if (core.translate([0, 0, z]) ^ p).volume() < .05 * core.volume()
         and (ring.translate([0, 0, z]) ^ p).volume() > .8 * ring.volume()]
    if not z:
        raise SystemExit(f'FAIL: no O{2 * r} insert bore at {np.round(q, 2).tolist()}: hole and screw positions disagree')
    end = next((a for a, b in zip(z, z[1:]) if b - a > .3), z[-1])
    return z[0], end + .2


@functools.lru_cache(None)
def fasteners():
    """{'trunk': {name: solid}, 'leg': {name: (frame, solid)}} recorded from the build order"""
    global RECORDING
    import assembly_check as ac
    got, keep = {}, {k: getattr(ac, k) for k in ('step', 'say', 'screw', 'insert')}

    def screw(name, seats, point, kind, length, obs):
        name = name.split(' (')[0].split(': ')[0]
        got.setdefault('screw ' + name, {}).update(
            {tuple(np.round(q, 2)): screw_body(q, point, kind, length) for q in seats})

    def insert(name, part, spots, into, r=2.):
        for q in spots:
            z0, z1 = bore(part, q, into, r)
            deep = min(z1 - z0, 4. if r < 1.7 else 5.7 if z1 - z0 > 5 else 3.8)
            s = cyl(2 * r, z0, z0 + deep) - cyl(2 if r < 1.7 else 3, z0 - 1, z0 + 9)
            M = T(q) @ align_vectors([0, 0, 1], into)
            if name in ('shoulder F, plate', 'shoulder R, plate'):       # given in the shoulder's own frame
                e = 1 if ' F' in name else -1
                M = np.array([[0, e, 0, e * 141.2], [1, 0, 0, 0], [0, 0, 1, 38.05], [0, 0, 0, 1.]]) @ M
            got.setdefault('insert ' + name, {})[tuple(np.round(q, 2))] = put(s, M)

    def step(name, mov, *a, **k):
        for n, s in mov.items():
            if n == 'nut':
                got[name.split(', from')[0]] = {0: s}
            elif n in ('SW1', 'battery', 'E-stop block'):
                got[n] = {0: s}
    ac.step, ac.say, ac.screw, ac.insert, RECORDING = step, lambda *a: None, screw, insert, True
    try:
        ac.build_leg()
        leg, got = got, {}
        ac.build_robot()
    finally:
        RECORDING = False
        for k, v in keep.items():
            setattr(ac, k, v)
    _, H, K, _ = ac.leg()
    inv = {'I': np.eye(4), 'H': np.linalg.inv(H), 'K': np.linalg.inv(K)}
    out = {}
    for n, d in leg.items():
        f = FRAME.get(n.split(' ', 1)[1], 'I')
        out[n] = (f, put(add(*d.values()), inv[f]))
    trunk = {n: add(*d.values()) for n, d in got.items() if 'Jetson in' not in n}
    bolts = add(*(s for n, s in trunk.items() if n.startswith('screw')))
    trunk.update({n: s - bolts for n, s in trunk.items() if ' nut' in n})
    assert len(trunk) > 25 and len(leg) > 10, (len(trunk), len(leg))
    return {'trunk': trunk, 'leg': out}


def names(what):
    """[(name, frame, group, how)] for 'trunk' or 'leg'"""
    d = TRUNK if what == 'trunk' else LEG
    out = [(n, 'T') + v[:2] if what == 'trunk' else (n, v[0]) + v[1:3] for n, v in d.items()]
    if RECORDING:
        return out
    for n, v in fasteners()[what].items():
        g, h = ('elec', 'measured') if n in ('SW1', 'battery', 'E-stop block') else ('screw', 'assembly_check.py')
        out.append((n, 'T' if what == 'trunk' else v[0], g, h))
    return out


@functools.lru_cache(None)
def solid(what, name):
    d = TRUNK if what == 'trunk' else LEG
    if name in d:
        return d[name][-1]()
    v = fasteners()[what][name]
    return v if what == 'trunk' else v[1]


if __name__ == '__main__':
    for what in ('trunk', 'leg'):
        print(f'\n{"ON THE BODY" if what == "trunk" else "ON EVERY LEG"}')
        for n, f, g, h in names(what):
            b = np.array(solid(what, n).bounding_box()).round(1)
            print(f'  {g:6}{n:46}{f}  {str((b[3:] - b[:3]).round(1).tolist()):24}{h}')
