"""Can the robot be PUT TOGETHER, one part at a time, with real screws and real tools?

mate_audit.py checks the finished robot: does each part sit right. This one builds it.
Each step brings in one group of parts against only what is already there, then puts in its
screws. All of these passed every other gate: a hip screw behind a 0.3 mm skin, four brass
inserts whose hole the riser deck half covered, three joints with no slack at all
(docs/cad-review-2026-12-25.md).

PATH   the group is pulled back out of its seat along the way written in the step. Any
       overlap beyond what it has when seated = it does not go in that way.
SLACK  sideways play at the seat, both directions added. Under SLACK_MIN, printed parts jam.
SCREW  the whole screw must line up in front of its hole, and a tool must turn it: a straight
       O4 driver with 80 mm behind the head, or a hex key with 60 deg of swing or more.
INSERT a soldering iron must reach the bore of the bare part from one side.
Not in here: real plug sizes, how far rubber stretches (the foot shoe), how true a print
comes out, wires, board standoffs, clamp bar screws (access_check.py has those).
Run:       python assembly_check.py            exit 0 = it can be built in this order
Sabotage:  python assembly_check.py --from DIR  # STLs in DIR replace the shipped ones
"""
import sys

import manifold3d as m3
import numpy as np
from trimesh.geometry import align_vectors

import mate_audit as ma
import parts_model as pm

T, R, S, LG, CH = ma.T, ma.R, ma.solid, ma.LG, ma.CH
I4 = np.eye(4)
TOL = 1.0                 # mm3 of overlap beyond the seated overlap
SLACK_MIN = 0.2           # mm, both directions together
SWING_MIN = 60            # deg; one flat of the hex
AXES = {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}
# hex keys, ISO 2936: size, short arm, long arm. Heads: O, height. C cap, B button, K countersunk
KEY = {'C3': (2.5, 18.5, 58), 'B3': (2, 16, 50), 'K3': (2, 16, 50), 'C2': (1.5, 15.5, 46.5), 'K2': (1.3, 13.5, 41)}
HEAD = {'C3': (5.5, 3.0), 'B3': (5.7, 1.65), 'K3': (5.5, 0), 'C2': (3.8, 2.0), 'K2': (3.8, 0)}
BAD = []
COUNT = {'step': 0, 'screw': 0, 'insert': 0}


def tf(s, M):
    return s.transform(np.asarray(M, float)[:3])


def pt(M, p):
    return (M @ np.r_[np.asarray(p, float), 1.])[:3]


def ax(M, v):
    return M[:3, :3] @ np.asarray(v, float)


def vol(a, b):
    p, q = np.array(a.bounding_box()), np.array(b.bounding_box())
    return 0. if (p[:3] > q[3:]).any() or (q[:3] > p[3:]).any() else (a ^ b).volume()


def along(p, d):
    return T(p) @ align_vectors([0, 0, 1], d)


def rod(a, b, r):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return tf(m3.Manifold.cylinder(float(np.linalg.norm(b - a)), r, r, 24), along(a, b - a))


def say(ok, text):
    print(('  OK    ' if ok else '  FAIL  ') + text)
    if not ok:
        BAD.append(text)


def step(name, mov, obs, path, frame=I4, soft=False):
    """path: waypoints from the seat (mm, in `frame`) to free air. soft = rubber, no slack asked."""
    COUNT['step'] += 1
    seat = {(a, b): vol(m, o) for a, m in mov.items() for b, o in obs.items()}
    pts, worst = [np.zeros(3)] + [np.asarray(p, float) for p in path], (0, '')
    for p, q in zip(pts, pts[1:]):
        n = np.linalg.norm(q - p)
        for t in [x for x in (.25, .5, 1, 2, 3, 4.5) if x < n] + list(np.arange(6, n, 3)) + [n]:
            v = ax(frame, p + (q - p) * t / n)
            for (a, b), v0 in seat.items():
                w = vol(mov[a].translate(v), obs[b]) - v0
                if w > worst[0]:
                    worst = (w, f'{a} hits {b} {np.linalg.norm(v):.0f} mm out, {w:.0f} mm3')
    text = f'{name}: ' + ('goes in' if worst[0] <= TOL else worst[1])
    first = pts[1] / np.linalg.norm(pts[1])
    play = {}
    for k, d in AXES.items():
        if soft or abs(np.dot(first, d)) > .7:
            continue
        play[k] = 0.
        for sign in (1, -1):
            def hits(t):
                v = ax(frame, d) * sign * t
                return any(vol(mov[a].translate(v), obs[b]) > v0 + .5 for (a, b), v0 in seat.items())
            lo, hi = 0., 1.
            if not hits(hi):
                lo = hi
            for _ in range(5 if lo < 1 else 0):
                mid = (lo + hi) / 2
                lo, hi = (lo, mid) if hits(mid) else (mid, hi)
            play[k] += lo
    if play:
        text += ', slack ' + ' '.join(f'{k} {v:.2f}' + ('+' if v >= 1 else '') for k, v in play.items())
    say(worst[0] <= TOL and all(v >= SLACK_MIN for v in play.values()), text)


def clear(seat, out, r, obs, far=200.):
    """how far a straight rod can come out from the seat, and what stops it"""
    M = along(seat, out)
    c, best = tf(m3.Manifold.cylinder(far, r, r, 24).translate([0, 0, .05]), M), (far, '')
    for n, o in obs.items():
        if vol(c, o) > .3:
            z = tf(c ^ o, np.linalg.inv(M)).bounding_box()[2]
            best = min(best, (z, n))
    return best


def swing(seat, out, kind, obs, flip):
    """widest free sweep of a hex key, short arm in the screw (flip: long arm)"""
    af, s, l = KEY[kind]
    r, hh = af / 2 * 1.155 + .1, HEAD[kind][1]
    a, b = (l, s) if flip else (s, l)
    tip = seat + out * (max(hh - af * .6, 0) + a - af / 2)
    big = rod(seat, tip + out * 2, b + 3)
    near = [h for h in (big ^ o for o in obs.values()) if h.volume() > .05]
    if any(vol(rod(seat + out * (hh + .05), tip, r), o) > .2 for o in near):
        return 0
    M = align_vectors([0, 0, 1], out)[:3, :3]
    free = [not any(vol(rod(tip, tip + M @ [np.cos(d), np.sin(d), 0] * (b - af / 2), r), o) > .2 for o in near)
            for d in np.radians(range(0, 360, 10))]
    run = best = 0
    for f in free * 2:
        run = run + 1 if f else 0
        best = max(best, run)
    return 360 if all(free) else max(0, best * 10 - 10)


def screw(name, seats, point, kind, length, obs):
    """point: the way the screw's tip goes. seats: under the head."""
    out, (hd, hh) = -np.asarray(point, float), HEAD[kind]
    for i, q in enumerate(seats):
        COUNT['screw'] += 1
        q = np.asarray(q, float)
        line, who = clear(q, out, hd / 2, obs)
        drv = clear(q + out * (hh + .1), out, 2.1, obs)[0]
        short, long_ = (0, 0) if drv >= 80 else (swing(q, out, kind, obs, f) for f in (0, 1))
        tool = (f'{KEY[kind][0]} mm driver' if drv >= 80 else
                f'{KEY[kind][0]} mm key, {"long" if long_ > short else "short"} arm in, {max(short, long_)} deg a stroke'
                + (f' (or a driver under {drv:.0f} mm)' if drv >= 35 else ''))
        ok = line >= length + hh and (drv >= 80 or max(short, long_) >= SWING_MIN)
        say(ok, f'{name} {i + 1}/{len(seats)} M{kind[1]}x{length}: '
            + (tool if line >= length + hh else f'only {line:.1f} mm in front of the hole, then {who}'))


def heads(name, host, M, length, obs, which=None):
    for k, u, seats in ma.HEADS[host]:
        if which in (None, k):
            screw(name, [pt(M, q) for q in seats], -ax(M, u), k + '3', length[k], obs)


def insert(name, part, spots, into, r=2.0):
    """into: from the screw's side toward the bore. r: bore radius."""
    for i, q in enumerate(spots):
        COUNT['insert'] += 1
        M = along(q, into)
        p = tf(part, np.linalg.inv(M))
        ring = m3.Manifold.cylinder(.2, r + .5, r + .5, 24) - m3.Manifold.cylinder(.2, r + .1, r + .1, 24)
        core = m3.Manifold.cylinder(.2, r - .1, r - .1, 24)
        z = [z for z in np.arange(-3, 25, .25) if vol(core.translate([0, 0, z]), p) < .05 * core.volume()
             and vol(ring.translate([0, 0, z]), p) > .8 * ring.volume()]
        if not z:
            say(False, f'{name} {i + 1}: no O{2 * r:.1f} bore on this axis')
            continue
        end = next((a for a, b in zip(z, z[1:]) if b - a > .3), z[-1])
        iron = [max([d for d in (4, 6, 8) if vol(m3.Manifold.cylinder(60, d / 2, d / 2, 24).translate(
            [0, 0, z[0] - 60.3 if side else end + .5]), p) < .3], default=0) for side in (1, 0)]
        say(max(iron) >= 4, f'insert, {name} {i + 1}/{len(spots)}: '
            + (f'iron up to O{max(iron)} reaches it' if max(iron) >= 4 else 'no iron reaches it from either side'))


def leg(haa=0., mirror=False):
    """one front-right leg, hanging straight, in the hip block's frame; frames of thigh and shin"""
    H = T([33.8, 11.6, -9.5]) @ R(180, [0, 0, 1]) @ R(90, [0, 1, 0])
    K, F, servo = H @ T([106.9, 0, 0]), R(180, [0, 0, 1]) @ T([-12.5, 0, 0]), S(str(ma.asset('servo.stl')))
    P = {'hip block': S(LG + 'coax_R.stl'), 'outer block': S(LG + 'coax_hfe_block.stl'),
         'roll servo': tf(servo, R(-90, [0, 1, 0]) @ R(90, [1, 0, 0]) @ T([-12.5, 0, 0])),
         'thigh': tf(S(LG + 'femur_R.stl'), H), 'hip servo': tf(servo, H @ F),
         'knee arm': tf(S(LG + 'knee_arm.stl'), H @ T([59, 0, 17.75])),
         'shin': tf(S(LG + 'tibia_R.stl'), K), 'knee servo': tf(servo, K @ F),
         'knee bumper': tf(S(LG + 'knee_bumper.stl'), K),
         'knee strap': tf(S(LG + 'strap.stl'), K @ T([31, 0, 17.9])),
         'hip clip': tf(S(LG + 'hip_clip.stl'), T([0, 0, -38.4]) @ R(180, [0, 1, 0])), 'hip ties': ma.hip_ties(),
         'hip strap': tf(S(LG + 'strap.stl'), T([0, -18.55, -31]) @ R(90, [1, 0, 0]) @ R(90, [0, 0, 1]))}
    M = np.diag([-1. if mirror else 1., 1, 1, 1]) @ T([39.05, 0, 0]) @ ma.MY @ R(haa, [0, 1, 0])
    return P, H, K, {('left ' if mirror else 'right ') + k: tf(v, M) for k, v in P.items()}


CASE = [(-8.3, 10.2), (-8.3, -10.2), (-32.8, 10.25), (-32.8, -10.25)]     # servo case screws


def case_screws(name, M, obs, far=-22.2, length=9):
    for xy, z, n in ((CASE[:2], -22.2, 9), (CASE[2:], far, length)):
        screw(name, [pt(M, (x, y, z)) for x, y in xy], ax(M, (0, 0, 1)), 'K2', n, obs)


def build_leg():
    P, H, K, _ = leg()
    FL, on = R(180, [0, 0, 1]), {}

    def pick(*n):
        return {k: P[k] for k in n}

    def add(name, parts, path, frame=I4, soft=False):
        step(name, pick(*parts), on, path, frame, soft)
        on.update(pick(*parts))
    up, down = [(0, 0, 100)], [(0, 0, -100)]
    print('LEG 1. Shin, on the bench')
    insert('hip block', P['hip block'], ma.HEADS['hfe_block'][1][2], (-1, 0, 0), 1.75)
    insert('thigh', P['thigh'], [pt(H @ T([59, 0, 17.75]), q) for q in ma.HEADS['knee_arm'][1][2]], ax(H, (0, 0, -1)))
    on.update(pick('shin'))
    add('knee servo into shin (its cable plugged in first)', ['knee servo'], up, K)
    case_screws('knee servo case', K @ FL, pick('shin'))
    add('knee strap', ['knee strap'], up, K)
    add('knee bumper', ['knee bumper'], down, K, soft=True)
    shin = dict(on)
    print('LEG 2. Thigh, on the bench')
    on.clear()
    on.update(pick('thigh'))
    add('hip servo into thigh (its cable plugged in first)', ['hip servo'], up, H)
    case_screws('hip servo case', H @ FL, pick('thigh'), -26.6, 13)
    print('LEG 3. Shin into thigh')
    step('shin into thigh', shin, on, up, H)
    on.update(shin)
    heads('knee, wheel side', 'femur', H, {'B': 8}, on)
    add('knee arm', ['knee arm'], up, H)
    heads('knee arm to servo', 'knee_arm', H @ T([59, 0, 17.75]), {'B': 6}, on, 'B')
    heads('knee arm to thigh', 'knee_arm', H @ T([59, 0, 17.75]), {'C': 8}, on, 'C')
    print('LEG 4. Thigh into hip block. Hip clip and its ties are already on, roll servo is NOT in')
    thigh = dict(on)
    on.clear()
    on.update(pick('hip block'))
    add('hip clip', ['hip clip'], down)
    on.update(pick('hip ties'))
    step('thigh into hip block', thigh, on, [(100, 0, 0)])
    on.update(thigh)
    heads('hip, servo side (through the 4 holes in the far wall)', 'coax', I4, {'K': 5}, on)
    add('outer block', ['outer block'], [(100, 0, 0)])
    heads('hip, wheel side', 'hfe_block', I4, {'B': 8}, on, 'B')
    heads('outer block to hip block', 'hfe_block', I4, {'C': 16}, on, 'C')
    print('LEG 5. Roll servo last')
    add('roll servo (its cable plugged in first)', ['roll servo'], [(0, -100, 0)])
    case_screws('roll servo case', R(-90, [0, 1, 0]) @ R(90, [1, 0, 0]), {k: v for k, v in on.items() if k != 'roll servo'})
    add('hip strap', ['hip strap'], [(0, -100, 0)])
    for n in ('coax', 'femur', 'tibia'):
        a, b = S(LG + n + '_R.stl'), S(LG + n + '_L.stl')
        d = max((a.mirror(v) ^ b).volume() for v in AXES.values()) / b.volume()
        say(d > .999, f'{n}: left part is the mirror of the right one ({d * 100:.1f}%), so the left leg builds the same way')


def build_robot():
    PL = {n: tf(S(f), M) for n, f, M in ma.place(0, 0, 5) if ':' not in n and not n.startswith('screws')}
    on = {}

    def pick(*n):
        return {k: PL[k] for k in n}

    def add(name, parts, path, frame=I4, soft=False):
        step(name, pick(*parts), on, path, frame, soft)
        on.update(pick(*parts))
    up, down = [(0, 0, 120)], [(0, 0, -120)]
    four = [(x, y) for x in (1, -1) for y in (1, -1)]
    print('BODY 1. Belly')
    on.update(pick('trunk'))
    bat = [(x, y, 5.9) for x in (-35, 0, 40) for y in (27.5, -27.5)]
    insert('battery pocket', PL['battery_pocket'], bat, (0, 0, -1))
    add('floor plate (up 16, forward 2, then out)', ['floor_plate'], [(0, 0, 16), (2, 0, 16), (2, 0, 120)])
    add('battery pocket from below', ['battery_pocket'], down)
    screw('battery pocket', bat, (0, 0, -1), 'K3', 10, on)
    on.update(pick('skid+1', 'skid-1'))
    print('BODY 2. Shoulders: nuts first, then 4 screws an end, one turn loose')
    nut = {(e, k): tf(m3.Manifold.cylinder(h, 5.5 / 3 ** .5, 5.5 / 3 ** .5, 6), T([e * 60, y, z]) @ R(-90 * e, [0, 1, 0]))
           for e in (1, -1) for k, y, z, h in (('plain', 51.75, 24, 2.4), ('nyloc', 42.5, 11, 4.))}
    for (e, k), n in nut.items():
        step(f'{k} nut, {"front" if e > 0 else "rear"}', {'nut': n}, on, [(0, 40, 0)] if k == 'plain' else [(-e * 25, 0, 0), (-e * 25, 0, 60)], soft=True)
    for end, e in (('F', 1), ('R', -1)):
        sh, deck = PL['shoulder_' + end], ((117, 20), (117, -20), (146, 19.5), (146, -19.5))
        insert(f'shoulder {end}, plate', S(LG + 'shoulder.stl' if e < 0 else LG + 'shoulder_sw1.stl'),
               [(k * x, y, z) for k in (1, -1) for x, y, z in ma.HEADS['plate'][1][2]], (0, 0, -1))
        insert(f'shoulder {end}, deck', sh, [(e * x, y, 83.5) for x, y in deck], (0, 0, -1))
        add(f'shoulder {end}', ['shoulder_' + end], [(e * 100, 0, 0)])
        M = np.array([[0, e, 0, e * 141.2], [1, 0, 0, 0], [0, 0, 1, 38.05], [0, 0, 0, 1.]])
        screw(f'shoulder {end} to trunk', [pt(M, q) for q in ma.HEADS['shoulder'][0][2] if q[2] < 0], (-e, 0, 0), 'C3', 12, on)
    print('BODY 3. Boards')
    import power_board_model as pb
    cards = {r: [(x + u, y + v, 9.9) for u, v in h] for r, (_, x, y, _, _, _, h) in pb.BUCKS.items()}
    for r, q in cards.items():
        insert(f'floor plate, buck {r}', PL['floor_plate'], q, (0, 0, -1), 1.5)
        add(f'buck {r}', ['buck_' + r], up)
    for r, q in cards.items():
        screw(f'buck {r}', [(x, y, 11.5) for x, y, _ in q], (0, 0, -1), 'C2', 6, on)
    screw('standoffs, from below BEFORE the battery pocket', [(x, y, .1) for x, y in pm.STANDOFF], (0, 0, 1), 'K3', 10,
          pick('trunk', 'floor_plate', 'standoffs_low'))
    on.update(pick('standoffs_low'))
    # soft: the slack of a board is its O3.2 hole on an M3 stud, not a printed fit
    add('power board', ['power_board'], up, soft=True)
    add('upper standoffs', ['standoffs_up'], up, soft=True)
    add('logic board', ['logic_board'], up, soft=True)
    add('logic board nuts', ['board_nuts'], up, soft=True)
    print('BODY 4. Riser unit on the bench: cradle, 4 glued nuts, control pod, then the E-stop')
    tie = [(x, y, 67.4) for x in (47.3, -59) for y in (50.35, -50.35)]
    pod = [(-70, y, z) for y in (10, -10) for z in (61, 66)]
    insert('Jetson cradle foot', PL['jetson_case_mount'], tie, (0, 0, 1), 1.5)
    insert('riser, control pod', PL['riser_bay'], pod, (1, 0, 0), 1.5)
    bench = pick('riser_bay', 'jetson_case_mount')
    screw('cradle to riser, from below', tie, (0, 0, 1), 'C2', 8, bench)
    for e in (1, -1):
        for y in (40, -40):
            n = tf(m3.Manifold.cylinder(2.4, 5.5 / 3 ** .5, 5.5 / 3 ** .5, 6), T([e * 59.9, y, 67.4]) @ R(-90 * e, [0, 1, 0]))
            step(f'riser nut ({e * 60}, {y}), from below', {'nut': n}, bench, down, soft=True)
            say(vol(n, PL['riser_bay']) < .05 and vol(tf(n, T([e * 59.9, y, 67.4]) @ R(20, [1, 0, 0]) @ T([-e * 59.9, -y, -67.4])),
                PL['riser_bay']) > .5, f'riser nut ({e * 60}, {y}): fits its slot and cannot spin')
    step('control pod to riser', pick('control_pod'), bench, [(-80, 0, 0)])
    bench.update(pick('control_pod'))
    screw('control pod, before the E-stop: its block covers these', pod, (1, 0, 0), 'C2', 6, bench)
    estop = {'E-stop block': m3.Manifold.cube([30, 30, 48], True).translate([-87, 0, 90 - 24])}   # fastener-schedule.md
    step('E-stop block from below', estop, bench, down)
    bench.update(estop)
    print('BODY 5. Riser unit onto the robot. Then tighten the shoulders')
    step('riser unit', bench, on, up)
    on.update(bench)
    for end, e in (('F', 1), ('R', -1)):
        M = np.array([[0, e, 0, e * 141.2], [1, 0, 0, 0], [0, 0, 1, 38.05], [0, 0, 0, 1.]])
        screw(f'shoulder {end} to riser', [pt(M, q) for q in ma.HEADS['shoulder'][0][2] if q[2] > 0], (-e, 0, 0), 'C3', 12, on)
    print('BODY 6. Legs onto the shoulders')
    legs = {}
    for end, e in (('F', 1), ('R', -1)):
        M = np.array([[0, e, 0, e * 141.2], [1, 0, 0, 0], [0, 0, 1, 38.05], [0, 0, 0, 1.]])
        for mir in (False, True):
            L = {f'{end} {k}': tf(v, M) for k, v in leg(mirror=mir)[3].items()}
            side = f'{end}, side {"-" if mir else "+"}y'
            step(f'leg {side}', L, on, [(e * 100, 0, 0)])
            on.update(L)
            legs.update(L)
            seats = [pt(M, q) for q in ma.HEADS['shoulder'][1][2] if (q[0] < 0) == mir]
            screw(f'roll, wheel side, {side}', seats, (e, 0, 0), 'B3', 14, on)
            p = f'plate_{"L" if mir else "R"}_{end}'
            add(f'shoulder plate {side}', [p], [(e * 100, 0, 0)])
            F = M @ np.diag([-1. if mir else 1., 1, 1, 1])
            heads(f'roll, servo side, {side}', 'plate', F, {'B': 6}, on, 'B')
            heads(f'plate to deck, {side}', 'plate', F, {'C': 6}, on, 'C')
    print('BODY 7. Fuse block, 5 V supply on the rear wall; buzzer above the battery leads; SW1; then the rear deck')
    fuse = [pt(pm.FUSE, (a * 17, y, 2.8)) for a in (1, -1) for y in (-17.5, 20.5)]
    insert('rear shoulder, fuse bracket', PL['shoulder_R'], [(-113.1, q[1], q[2]) for q in fuse], (1, 0, 0))
    add('fuse bracket', ['fuse_bracket'], [(-80, 0, 0)])
    screw('fuse bracket', fuse, (1, 0, 0), 'C3', 8, on)
    step('fuse block, its nut already in the slot', pick('fuse_block'), on, [(-80, 0, 0)], soft=True)
    on.update(pick('fuse_block', 'fuse_screw'))
    # 16 to 41 high, |y| < 20: the leg cables come through at y +-32, z 12, and are not in the model
    step('buzzer onto the front flange, up behind the battery pocket, then forward', pick('buzzer'), on, [(-13, 0, 0), (-13, 0, -120)])
    on.update(pick('buzzer'))
    sw1 = m3.Manifold.cube([37, 21.08, 36.83], True).translate([141.2 - 28.1 - 18.5, 1, 43])      # shoulder.scad SW1_*
    step('SW1 switch from the front', {'SW1': sw1}, on, [(80, 0, 0)], soft=True)
    on['SW1'] = sw1
    oled = [(-146, 19.5, 95.55), (-146, -19.5, 95.55), (-117, 20, 95.55), (-117, -20, 95.55)]
    insert('OLED board', PL['oled_tray'], [(-131.5 + 13.05 * a, 11.4 * b, 86) for a, b in four], (0, 0, 1), 1.5)
    bench = pick('oled_tray')
    step('OLED board into its tray', pick('oled'), bench, down)
    bench.update(pick('oled'))
    screw('OLED board', [(-131.5 + 13.05 * a, 11.4 * b, 86.65) for a, b in four], (0, 0, 1), 'C2', 6, bench)
    step('voltmeter into the tray, from below', pick('voltmeter'), bench, down)
    add('OLED tray, screen and voltmeter already in it', ['oled_tray', 'oled', 'voltmeter'], up)
    screw('OLED tray', oled, (0, 0, -1), 'C3', 20, on)
    print('BODY 8. Neck, then the head as one unit')
    add('neck bracket', ['neck_bracket'], up)
    screw('neck to deck (before the head: the camera covers two)', [(117, 20, 83.55), (117, -20, 83.55), (146, 19.5, 83.55), (146, -19.5, 83.55)], (0, 0, -1), 'C3', 8, on)
    neck = [(115.95, y, z) for y in (10, -10) for z in (89, 100)]
    ear = [(x, k * y, 135) for k in (1, -1) for x, y in ((74.5, 4), (83.5, 17))]
    insert('head, neck side', PL['head'], neck, (1, 0, 0))
    insert('head, ears', PL['head'], ear, (0, 0, -1))
    insert('lidar adapter', PL['l2_adapter'], [(114, y, 123.5) for y in (9, -9)], (0, 0, 1))
    head = pick('head')
    screw('lidar to adapter', [(126.5 + 18 * a, 18 * b, 128) for a, b in four], (0, 0, 1), 'K3', 10, pick('l2_adapter'))
    step('lidar on adapter, slid under the front hook', pick('L2', 'l2_adapter'), head, [(-17, 0, 0), (-17, 0, 80)])
    head.update(pick('L2', 'l2_adapter'))
    screw('adapter to head', [(114, y, 123.5) for y in (9, -9)], (0, 0, 1), 'C3', 8, head)
    C = T([143, 0, 111.5]) @ R(27, [0, 1, 0])
    step('camera', pick('D456'), head, [(80, 0, 0)], C)
    head.update(pick('D456'))
    screw('camera', [pt(C, (-5, y, 0)) for y in (47.2, -47.2)], ax(C, (1, 0, 0)), 'C3', 8, head)
    step('ears', pick('head_ear', 'head_ear_L'), head, up)
    head.update(pick('head_ear', 'head_ear_L'))
    screw('ears', ear, (0, 0, -1), 'C3', 8, head)
    step('head unit onto neck', head, on, [(80, 0, 0)])
    on.update(head)
    screw('neck to head, nylon', neck, (1, 0, 0), 'C3', 10, on)
    print('BODY 9. Jetson, and the battery through the rear')
    add('Jetson in its case (up past the cradle, then back from under the ears)', ['jetson_case'], [(0, 0, 60), (-40, 0, 60), (-40, 0, 150)])
    screw('neck to head with the Jetson in (service)', neck, (1, 0, 0), 'C3', 10, on)
    bars = [(x, y, 107.3) for x in (47.3, -59) for y in (50.35, -50.35)]
    insert('Jetson cradle top', PL['jetson_case_mount'], [(x, y, 102.8) for x, y, _ in bars], (0, 0, -1), 1.5)
    on.update(pick('clamp_pads'))
    add('clamp bars', ['jetson_clamp_bar', 'jetson_clamp_bar_-y'], up)
    screw('clamp bars', bars, (0, 0, -1), 'C2', 8, on)
    pack = {'battery': m3.Manifold.cube([155, 46.8, 35], True).translate([0, 0, -18.3])}
    M = np.array([[0, -1, 0, -141.2], [1, 0, 0, 0], [0, 0, 1, 38.05], [0, 0, 0, 1.]])
    obs = {k: v for k, v in on.items() if k not in legs}
    obs.update({k: tf(v, M) for haa, mir in ((-5, False), (-5, True)) for k, v in leg(haa, mir)[3].items()})
    step('battery, rear legs swung out 5 deg', pack, obs, [(-260, 0, 0)])


if __name__ == '__main__':
    build_leg()
    build_robot()
    n = f'{COUNT["step"]} parts brought in, {COUNT["screw"]} screws turned, {COUNT["insert"]} inserts reached'
    if min(COUNT.values()) == 0:
        sys.exit('nothing was checked')
    print(f'\nASSEMBLY OK: {n}' if not BAD else f'\nASSEMBLY: {len(BAD)} FAILURES in {n}\n  ' + '\n  '.join(BAD))
    sys.exit(1 if BAD else 0)
