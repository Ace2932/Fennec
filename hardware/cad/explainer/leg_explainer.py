"""One explorable page of the rear-left Fennec leg (leg_v6): hover, take apart, click, step.

From the repo root (writes leg.html next to this file, only if the CAD check has no fault):
  uv run --no-project --python 3.12 --with cadquery --with trimesh --with manifold3d \
    --with numpy --with scipy --with networkx python -B hardware/cad/explainer/leg_explainer.py [OUT]
Needs the mechanism-explainer skill (imported, not copied). Test: test_leg_explainer.py.

The check is the skill's own explainer.check(). Its geometry questions (overlap, distance) are
answered by manifold3d, the engine mate_audit.py uses, through MeshShape below: on B-reps
sewn from these STLs, one OCCT distance took 30 s and the page has thousands of pairs.
"""
import math
import pathlib
import sys

import cadquery as cq
import manifold3d as m3
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(pathlib.Path.home() / '.claude/skills/mechanism-explainer')]
import explainer                 # noqa: E402
import leg_geometry as g         # noqa: E402
import leg_motion as mo          # noqa: E402

VIEW = g.R(180, [0, 0, 1])       # the page turns the leg so the camera starts on its outboard side


# ponytail: answers only the calls explainer.py makes today (intersect, Solids, Volume, distance,
# rotate, translate, tessellate, BoundingBox); a new call in the tool gets the two-corner stand-in,
# so read the tool again after it changes, and pass real B-reps if the leg ever has STEP solids
class MeshShape(cq.Shape):
    """A cadquery Shape that is a manifold3d mesh. `wrapped` is only the two bbox corners."""

    def __init__(self, M):
        b = (0.,) * 6 if M.is_empty() else M.bounding_box()
        super().__init__(cq.Compound.makeCompound(
            [cq.Vertex.makeVertex(*b[:3]), cq.Vertex.makeVertex(*b[3:])]).wrapped)
        self.M = M

    def intersect(self, other):
        if isinstance(other, MeshShape):
            return MeshShape(self.M ^ other.M)
        b = other.BoundingBox()                        # build() cuts with an axis-aligned box
        box = m3.Manifold.cube([b.xlen, b.ylen, b.zlen]).translate([b.xmin, b.ymin, b.zmin])
        return MeshShape(self.M ^ box)

    def Solids(self):
        return [] if self.M.is_empty() else [self]

    def Volume(self, tol=None):
        return self.M.volume()

    def distance(self, other):
        """min_gap costs by how far it must look. Boxes more than 2 mm apart answer with the box
        gap (never more than the true one): `clear` passes either way, `touches` fails either way."""
        a, b = np.array(self.M.bounding_box()), np.array(other.M.bounding_box())
        boxes = float(np.linalg.norm(np.maximum(0, np.maximum(a[:3] - b[3:], b[:3] - a[3:]))))
        if boxes > 2:      # ponytail: not the true gap past 2 mm, so a FAULT message can understate it
            return boxes
        if (self.M ^ other.M).volume() > 0:
            return 0.
        for look in (2., 8., 32., 1000.):
            gap = self.M.min_gap(other.M, look)
            if gap < look:
                break
        return gap

    def rotate(self, startVector, endVector, angleDegrees):
        a, b = np.array(startVector.toTuple()), np.array(endVector.toTuple())
        return MeshShape(self.M.transform(g.R(angleDegrees, b - a, a)[:3]))

    def translate(self, vector):
        return MeshShape(self.M.translate(vector.toTuple()))

    def tessellate(self, tolerance, angularTolerance=0.1):
        m = self.M.simplify(tolerance).to_mesh()
        return ([cq.Vector(*map(float, v[:3])) for v in m.vert_properties],
                [tuple(map(int, t)) for t in m.tri_verts])


def as_move(D):
    """a rigid 4x4 that turns about x or y -> the tool's pose (turn about the origin, then slide)"""
    Rm = D[:3, :3]
    for i, axis in enumerate(np.eye(3)):
        if np.allclose(Rm @ axis, axis, atol=1e-9):
            j, k = (i + 1) % 3, (i + 2) % 3
            turn = round(math.degrees(math.atan2(Rm[k, j], Rm[j, j])), 6)
            return dict(turn=turn or 0., about=(0, 0, 0), axis=tuple(int(v) for v in axis),
                        slide=tuple(round(float(v), 6) + 0. for v in D[:3, 3]))
    raise ValueError('a part turns about a tilted axis: the tool cannot show that')


def link_pose(link, q):
    """where the link is at joint angles q, relative to the drawn (standing) pose, on the page"""
    D = g.joints(*q)[link] @ np.linalg.inv(g.joints(*mo.STAND)[link])
    return VIEW @ D @ np.linalg.inv(VIEW)


# ---- the parts -----------------------------------------------------------------------------
PRINT, TPU, BUY = 'You print it (PA6-CF)', 'You print it (soft TPU)', 'You buy it'
GREY, BLUE, ORANGE, GREEN = '#8a8f94', '#4a78b5', '#c2622d', '#6a9a58'
SERVO, DISC, SCREW, BRASS, SOFT, TIE = '#3f444c', '#c9a227', '#c3c8ce', '#a9793a', '#b5566a', '#22262b'
# key -> (name, what it does, get, colour, exploded offset in robot mm: +x forward, +y outboard, +z up)
PARTS = {
    'shoulder': ('Shoulder (end of the body)', 'The end of the robot body. The whole leg hangs from it. It holds the support disc of the roll servo. It is not a part of the leg.', PRINT, GREY, (70, -45, 90)),
    'plate': ('Shoulder plate', 'L-shaped plate. It holds the drive disc of the roll servo, and its top bolts down into the shoulder. Take out its screws and one plug, and the whole leg comes off.', PRINT, GREY, (-85, 0, 45)),
    'grommet': ('Cable grommet', 'Soft ring in the shoulder hole. It stops the printed edge from wearing through the leg cable.', TPU, SOFT, (135, -10, 45)),
    'roll_horn': ('Roll servo drive disc', 'The output disc of the roll servo. It is bolted to the shoulder plate, so it cannot turn. The servo case turns around it and takes the leg with it.', 'Comes with the servo', DISC, (-35, 0, 45)),
    'roll_wheel': ('Roll servo support disc', 'The second disc, on the other side of the servo. It is bolted to the shoulder. It takes side loads so the output shaft does not have to.', 'Comes with the servo', DISC, (35, 0, 45)),
    'sc_plate_deck': ('Screws: plate to shoulder', 'Four M3 screws. They hold the top of the shoulder plate to the shoulder.', BUY, SCREW, (-85, 0, 100)),
    'in_deck': ('Inserts: shoulder', 'Four brass threads melted into the shoulder. The plate screws turn into them.', BUY, BRASS, (20, -10, 135)),
    'sc_roll_horn': ('Screws: plate to drive disc', 'Four M3 screws through the shoulder plate into the drive disc.', BUY, SCREW, (-125, 0, 45)),
    'sc_roll_wheel': ('Screws: shoulder to support disc', 'Four M3 screws through the shoulder into the support disc.', BUY, SCREW, (150, -45, 75)),
    'roll_servo': ('Roll servo', 'Swings the whole leg sideways (hip abduction). A Feetech STS3215 bus servo, ID 7.', BUY, SERVO, (0, 0, 85)),
    'sc_roll_case': ('Screws: roll servo case', 'Four M2 screws through the floor of the hip block into the servo case. They locate the servo.', BUY, SCREW, (40, 0, 55)),
    'hip_block': ('Hip block', 'Holds the roll servo and carries the hip pitch joint. Its inner arm bolts to the drive disc of the hip pitch servo.', PRINT, BLUE, (0, 0, 0)),
    'outer_block': ('Outer hip arm', 'Second arm, bolted onto the hip block. It holds the support disc, so the hip pitch joint is held on both sides.', PRINT, BLUE, (0, 75, 15)),
    'in_block': ('Inserts: hip block', 'Two brass threads melted into the hip block for the outer arm screws.', BUY, BRASS, (0, 40, 45)),
    'sc_block': ('Screws: outer hip arm', 'Two M3 screws. They hold the outer arm to the hip block.', BUY, SCREW, (0, 75, 60)),
    'hip_strap': ('Roll servo strap', 'Backup stop over the tail of the roll servo, held by a zip tie. It does not press on the case: it sits about 1.5 mm off and catches the servo only if it lifts.', PRINT, BLUE, (-80, 0, -25)),
    'hip_clip': ('Hip cable clip', 'Soft clip on the bottom of the hip block, around the hole where the cable leaves. The cable bundle is tied to its tongue.', TPU, SOFT, (15, 0, -45)),
    'ties_hip': ('Zip ties: hip', 'Hold the roll servo strap, the hip cable clip and the cable.', BUY, TIE, (-75, 0, -35)),
    'pitch_horn': ('Hip pitch drive disc', 'Output disc of the hip pitch servo, bolted to the inner arm of the hip block. It stays with the hip while the servo case turns.', 'Comes with the servo', DISC, (35, -35, -30)),
    'pitch_wheel': ('Hip pitch support disc', 'Second disc of the hip pitch servo, bolted to the outer hip arm.', 'Comes with the servo', DISC, (35, 40, -30)),
    'sc_pitch_horn': ('Screws: hip pitch drive disc', 'Four flat-head M3 screws. A driver reaches them through four holes in the far wall of the hip block.', BUY, SCREW, (35, -70, -30)),
    'sc_pitch_wheel': ('Screws: hip pitch support disc', 'Four M3 screws through the outer hip arm into the support disc.', BUY, SCREW, (35, 105, -30)),
    'pitch_servo': ('Hip pitch servo', 'Swings the thigh forward and back: the main walking stroke. ID 8. Its case sits in the thigh and turns around its own discs.', BUY, SERVO, (10, -75, -90)),
    'sc_pitch_case': ('Screws: hip pitch servo case', 'Four M2 screws through the floor of the thigh into the servo case. Two are longer.', BUY, SCREW, (10, 45, -90)),
    'thigh': ('Thigh', 'The upper leg: 106.9 mm from the hip pitch axis to the knee axis. It holds the hip pitch servo and forks around the knee.', PRINT, ORANGE, (-10, 0, -90)),
    'knee_arm': ('Knee arm', 'The inner side of the knee fork. It is a separate part so that the face on the servo disc prints flat and smooth.', PRINT, ORANGE, (-10, -60, -90)),
    'in_thigh': ('Inserts: thigh', 'Four brass threads melted into the thigh for the knee arm screws.', BUY, BRASS, (-55, -20, -80)),
    'sc_arm_thigh': ('Screws: knee arm to thigh', 'Four M3 screws. They hold the knee arm to the thigh.', BUY, SCREW, (-10, -100, -90)),
    'clip_thigh': ('Thigh cable clip', 'Soft clip that holds the cable where it leaves for the knee.', TPU, SOFT, (-60, 40, -80)),
    'ties_thigh': ('Zip ties: thigh', 'One holds the cable in its groove, one holds the cable clip.', BUY, TIE, (-85, 70, -80)),
    'knee_horn': ('Knee drive disc', 'Output disc of the knee servo, bolted to the knee arm. It stays with the thigh while the servo case turns.', 'Comes with the servo', DISC, (-15, -40, -135)),
    'knee_wheel': ('Knee support disc', 'Second disc of the knee servo, bolted to the lower side of the thigh fork.', 'Comes with the servo', DISC, (-15, 40, -135)),
    'sc_knee_horn': ('Screws: knee drive disc', 'Four M3 screws through the knee arm into the drive disc.', BUY, SCREW, (-15, -100, -130)),
    'sc_knee_wheel': ('Screws: knee support disc', 'Four M3 screws through the thigh into the support disc.', BUY, SCREW, (-15, 80, -130)),
    'knee_servo': ('Knee servo', 'Bends the knee. ID 9. It drives the joint directly: no rods and no linkage.', BUY, SERVO, (10, -75, -190)),
    'sc_knee_case': ('Screws: knee servo case', 'Four M2 screws through the floor of the shin into the servo case.', BUY, SCREW, (10, 45, -190)),
    'shin': ('Shin', 'The lower leg: 129 mm from the knee axis to the foot post. It holds the knee servo.', PRINT, GREEN, (0, 0, -190)),
    'knee_strap': ('Knee servo strap', 'Backup stop over the tail of the knee servo, held by a zip tie. It sits about 0.9 mm off the case and catches it only if it lifts.', PRINT, GREEN, (65, -20, -170)),
    'bumper': ('Knee bumper', 'Soft guard around the knee end of the shin. If the robot loses power and folds, this lands first.', TPU, SOFT, (10, 90, -180)),
    'clip_shin': ('Shin cable clip', 'Soft clip that holds the cable where it comes from the thigh.', TPU, SOFT, (-55, 45, -190)),
    'ties_shin': ('Zip ties: shin', 'Hold the knee strap, the cable clip and the cable.', BUY, TIE, (-80, 70, -190)),
    'shoe': ('Foot shoe', 'Soft foot on the post at the end of the shin. It grips the floor and takes the knock of each step.', 'The stock Nova-SM3 shoe', SOFT, (0, 0, -240)),
}
FLOOR = 'Floor (not a part)'
FLOOR_DROP = 90.          # mm the floor goes down before a joint moves alone

N = {k: v[0] for k, v in PARTS.items()}          # key -> name
MOVES_WITH = {'hip': 'Rolls with the whole leg.',
              'thigh': 'Swings with the thigh, and rolls with the whole leg.',
              'shin': 'Swings with the shin, and rolls with the whole leg.'}
HOW = {'roll_servo': 'Its case turns around the two discs that are bolted to the body, and takes the leg with it. The robot model allows 40° out and 15° in.',
       'hip_block': 'Rolls with the roll servo. It does not swing with the thigh.',
       'pitch_servo': 'Its case turns around the two discs that the hip block holds, and takes the thigh with it.',
       'thigh': 'Swings about the hip pitch axis.',
       'knee_servo': 'Its case turns around the two discs that the thigh holds, and takes the shin with it.',
       'shin': 'Swings about the knee axis.'}

# ---- what must meet, what may share space, what the CAD leaves apart ------------------------
# one screwed, pressed or seated joint each: they meet at the end of every step
MATES = [
    ('shoulder', 'plate'), ('shoulder', 'grommet'), ('shoulder', 'in_deck'), ('plate', 'sc_plate_deck'),
    ('plate', 'sc_roll_horn'), ('roll_horn', 'sc_roll_horn'), ('shoulder', 'roll_wheel'),
    ('shoulder', 'sc_roll_wheel'), ('roll_wheel', 'sc_roll_wheel'),
    ('roll_wheel', 'roll_servo'), ('roll_servo', 'sc_roll_case'), ('hip_block', 'outer_block'),
    ('hip_block', 'in_block'), ('outer_block', 'sc_block'), ('hip_block', 'hip_strap'),
    ('hip_block', 'hip_clip'), ('hip_strap', 'ties_hip'), ('hip_clip', 'ties_hip'),
    ('hip_block', 'sc_pitch_horn'), ('pitch_horn', 'sc_pitch_horn'), ('outer_block', 'pitch_wheel'),
    ('outer_block', 'sc_pitch_wheel'), ('pitch_wheel', 'sc_pitch_wheel'),
    ('pitch_wheel', 'pitch_servo'), ('pitch_servo', 'sc_pitch_case'), ('thigh', 'knee_arm'),
    ('thigh', 'in_thigh'), ('knee_arm', 'sc_arm_thigh'), ('thigh', 'clip_thigh'), ('thigh', 'ties_thigh'),
    ('thigh', 'knee_wheel'), ('thigh', 'sc_knee_wheel'), ('knee_wheel', 'sc_knee_wheel'),
    ('knee_arm', 'sc_knee_horn'), ('knee_horn', 'sc_knee_horn'),
    ('knee_wheel', 'knee_servo'), ('knee_servo', 'sc_knee_case'), ('shin', 'clip_shin'), ('shin', 'bumper'),
    ('shin', 'shoe'), ('shin', 'knee_strap'), ('knee_strap', 'ties_shin'), ('shin', 'ties_shin'),
]
# (a, b, most mm3 they may share, why). Parts of one link only, so no row can hide a movement fault
SHARE = [
    ('shoulder', 'grommet', 100, 'soft ring squeezed into its hole'),
    ('shin', 'bumper', 200, 'soft bumper squeezed onto the shin'),
    ('hip_block', 'ties_hip', 1, 'zip tie pulled tight'),
    ('shin', 'ties_shin', 1, 'zip tie pulled tight'),
    ('roll_horn', 'sc_roll_horn', 16, 'screw threads in the disc'),
    ('roll_wheel', 'sc_roll_wheel', 12, 'screw threads in the disc'),
    ('pitch_horn', 'sc_pitch_horn', 18, 'screw threads in the disc'),
    ('pitch_wheel', 'sc_pitch_wheel', 12, 'screw threads in the disc'),
    ('knee_horn', 'sc_knee_horn', 16, 'screw threads in the disc'),
    ('knee_wheel', 'sc_knee_wheel', 12, 'screw threads in the disc'),
    ('roll_servo', 'sc_roll_case', 23, 'screw threads in the servo case'),
    ('pitch_servo', 'sc_pitch_case', 23, 'screw threads in the servo case'),
    ('knee_servo', 'sc_knee_case', 23, 'screw threads in the servo case'),
]
# Air the CAD has on purpose or by size. Each number is checked, so a CAD change stops the build.
HORN_FLOAT = [('roll_horn', 'plate', (-1, 0, 0)), ('pitch_horn', 'hip_block', (0, -1, 0)),
              ('knee_horn', 'knee_arm', (0, -1, 0))]      # .4: the locating recess over the disc face
SEAT_AIR = [('roll_servo', 'hip_block'), ('pitch_servo', 'thigh'), ('knee_servo', 'shin')]     # .1
STRAP_AIR = [('hip_strap', 'roll_servo', 1.55), ('knee_strap', 'knee_servo', .9)]
# Absolute numbers, so a moved part is caught and not only a changed difference.
HIP_X = 141.2 - 129.6      # pitch axis ahead of the roll origin: the corner table in leg_v6/README.md
# mm from the foot post down to the lowest point of the shoe, rear foot, at touchdown and toe-off.
# The shoe is round about the post over about -60..+10 deg of shin pitch as the FRONT feet carry it
# (17.0 mm, check_shoe.py designs it at -36). The rear feet carry it turned fore-aft and stand outside.
SHOE_DEPTH = (17.975, 17.118)
TOE_OFF_AIR = SHOE_DEPTH[0] - SHOE_DEPTH[1]
# The roll stop: the corner of the hip block (40 out, 16 up, radius 43.1) against the outer side
# face of the shoulder deck, |x| 59.4 in the trunk frame, a 32 mm line. Everywhere else on the
# shoulder the rear wall's designed 0.5 mm is nearer from 20 to 39 deg, so only the deck is measured.
DECK_Y = 59.4 - 39.05      # that face, outboard of the roll axis
DECK_GAP = {38.: 1.320, mo.HAA_SHOWN: .667}


def deck_of(shoulder):
    box = m3.Manifold.cube([170, DECK_Y - 10 + 1, 6.7]).translate([-50, 10, 34.9])
    return shoulder ^ box


def rolled_gap(hip_block, other, haa):
    """mm from the hip block, leg rolled to haa degrees, to `other`"""
    D = g.joints(haa, mo.STAND[1], mo.STAND[2])['hip'] @ np.linalg.inv(g.joints(0, 0, 0)['hip'])
    return hip_block.transform(D[:3]).min_gap(other, 10)


def shoe_depth(shoe, q):
    """mm from the foot post down to the lowest point of the shoe at joint angles q"""
    D = g.joints(*q)['shin'] @ np.linalg.inv(g.joints(0, 0, 0)['shin'])
    return (D @ [*g.FOOT, 1])[2] - shoe.transform(D[:3]).bounding_box()[2]


def check_design(raw):
    """raw: leg_geometry.build(). Everything the step checks are not asked to see"""
    assert abs(g.HIP[0] - HIP_X) < .01, f'hip pitch axis is at x {g.HIP[0]:.2f}, the robot has it at {HIP_X:.2f}'
    for k, v in g.mirror_errors(raw).items():
        assert v < .002, f'{k}: the L file at its place differs from the mirrored R part by {v:.2%}'
    for a, b in MATES:
        gap = raw[a][1].min_gap(raw[b][1], 1)
        assert gap <= .05, f'{a} must meet {b}, but {gap:.2f} mm is between them'
        if not any((a, b) == row[:2] for row in SHARE):
            v = (raw[a][1] ^ raw[b][1]).volume()
            assert v <= .05, f'{a} and {b} are in the same space ({v:.2f} mm3)'
    for a, b, most, why in SHARE:
        v = (raw[a][1] ^ raw[b][1]).volume()
        assert raw[a][0] == raw[b][0] and .05 < v <= most, f'{a} and {b} share {v:.2f} mm3, expected {why}, at most {most}'
    for a, b, d in HORN_FLOAT:
        v = g.float_along(raw[a][1], raw[b][1], d)
        assert abs(v - .4) < .02, f'{a} floats {v:.2f} mm under {b}, expected 0.40'
    for a, b, want in [(a, b, .1) for a, b in SEAT_AIR] + STRAP_AIR:
        v = raw[a][1].min_gap(raw[b][1], 10)
        assert abs(v - want) < .02, f'{a} is {v:.2f} mm from {b}, expected {want}'
    deck = deck_of(raw['shoulder'][1])
    face = deck.bounding_box()[4]
    assert abs(face - DECK_Y) < .02, f'the deck side face is at y {face:.2f}, expected {DECK_Y:.2f}'
    v = rolled_gap(raw['hip_block'][1], deck, mo.HAA_OUT)
    assert v < .05, f'at the roll limit the hip block is {v:.3f} mm from the deck: the page says it reaches it'
    for haa, want in DECK_GAP.items():
        v = rolled_gap(raw['hip_block'][1], deck, haa)
        assert abs(v - want) < .02, f'at {haa:.2f} deg the hip block is {v:.3f} mm from the deck, expected {want}'
    for q, want in zip((mo.STAND, mo.MOTION['Stance'](1)), SHOE_DEPTH):
        v = shoe_depth(raw['shoe'][1], q)
        assert abs(v - want) < .02, f'the shoe reaches {v:.3f} mm under the foot post, expected {want}'


def clear(*pairs):
    return [(N[a], N[b]) for a, b in pairs]


KNEE_CLEAR = clear(('shin', 'thigh'), ('shin', 'knee_arm'), ('bumper', 'thigh'), ('bumper', 'knee_arm'),
                   ('clip_shin', 'thigh'), ('clip_shin', 'clip_thigh'))
HIP_CLEAR = clear(('thigh', 'hip_block'), ('thigh', 'outer_block'), ('knee_arm', 'hip_block'),
                  ('clip_thigh', 'hip_block'), ('shin', 'hip_block'), ('thigh', 'shoulder'),
                  ('shin', 'shoulder'))
ROLL_CLEAR = clear(('hip_block', 'plate'), ('hip_block', 'shoulder'), ('roll_servo', 'plate'),
                   ('roll_servo', 'shoulder'), ('thigh', 'plate'), ('thigh', 'shoulder'),
                   ('pitch_servo', 'plate'), ('knee_arm', 'plate'))


def deg(a, b):
    return f'{a:.0f}° to {b:.0f}°'


def step_text():
    """name -> (what happens, source, seconds, lit parts, clear pairs, foot on floor?)"""
    stand, lift, swing, plant = (mo.MOTION[n](1) for n in ('Stance', 'Lift', 'Swing', 'Plant'))
    q0, step = mo.STAND, mo.TROT.step_length * 1000
    slow = 9
    apex = min(mo.MOTION['Swing'](i / 40)[2] for i in range(41))      # deepest knee bend of the swing
    t = 1 / 1.5 * slow                      # controller trot_freq 1.5 strides a second
    return {
        'Standing': ('You see the left rear leg from the outside. The front of the robot is to the left. The foot is where a step begins.', 'calculated', 2, [], KNEE_CLEAR + HIP_CLEAR + ROLL_CLEAR, True),
        'Stance': (f'The foot is on the floor. Seen from the body it slides {step:.0f} mm back; on a real floor the body moves forward instead. Hip pitch {deg(q0[1], stand[1])}. The software keeps the foot post level. The rear feet run on a part of the shoe that is not round about that post (the front feet do not), so in the CAD this shoe ends {TOE_OFF_AIR:.1f} mm above a flat floor. Shown about {slow} times slower than the trot.', 'calculated', t * mo.D, [N['pitch_horn'], N['knee_horn']], KNEE_CLEAR + HIP_CLEAR, False),
        'Lift': (f'The knee folds more and the foot leaves the floor. Knee {deg(stand[2], lift[2])}.', 'calculated', t * mo.S * .25, [], KNEE_CLEAR + HIP_CLEAR + [(N['shoe'], FLOOR)], False),
        'Swing': (f'The foot passes forward, up to {mo.TROT.step_height * 1000:.0f} mm high. Knee {lift[2]:.0f}° at the start, {apex:.0f}° in the middle, {swing[2]:.0f}° at the end.', 'calculated', t * mo.S * .5, [], KNEE_CLEAR + HIP_CLEAR + [(N['shoe'], FLOOR)], False),
        'Plant': (f'The foot comes down {step:.0f} mm ahead of where it left. This is the start of Stance again.', 'calculated', t * mo.S * .25, [], KNEE_CLEAR + HIP_CLEAR, True),
        'Onto a stand': ('The floor drops away, as if the robot stands on a box. Now each joint can move alone.', 'drawn', 1.5, [], [(N['shoe'], FLOOR)], False),
        'Knee folds': (f'Only the knee moves, to the software limit of {mo.KNEE_FOLD:.0f}°. The knee discs stay still; the servo case turns and takes the shin.', 'drawn', 2.5, [N['knee_horn'], N['knee_wheel']], KNEE_CLEAR, False),
        'Knee opens': (f'The knee opens to {mo.KNEE_OPEN:.0f}°. The software never lets it lock straight.', 'drawn', 3, [N['knee_horn'], N['knee_wheel']], KNEE_CLEAR, False),
        'Knee back': ('The knee returns.', 'drawn', 1.5, [], KNEE_CLEAR, False),
        'Thigh forward': (f'Only the hip pitch moves: the thigh swings forward, toward the middle of the body. The safety table stops it at {mo.HFE_IN:.0f}° at this knee angle, a margin short of where the leg would meet the body (not drawn).', 'drawn', 2.5, [N['pitch_horn'], N['pitch_wheel']], HIP_CLEAR, False),
        'Thigh back': (f'The thigh swings back to its limit, {mo.URDF["hfe"][1]:.0f}°.', 'drawn', 3, [N['pitch_horn'], N['pitch_wheel']], HIP_CLEAR, False),
        'Thigh to the middle': ('The thigh returns.', 'drawn', 1.5, [], HIP_CLEAR, False),
        'Leg swings out': (f'Only the roll joint moves: the leg swings {mo.HAA_SHOWN:.0f}° out. The robot model allows {mo.HAA_OUT:.0f}°, but there a corner of the hip block reaches the side face of the shoulder deck, so this page stops at {mo.HAA_SHOWN:.0f}°, {DECK_GAP[mo.HAA_SHOWN]:.2f} mm short of it. That gap changes 0.66 mm per degree, and 1 mm for 1 mm of sideways error in the roll axis. The software holds it to {mo.SOFT["haa"][1]:.0f}° until the servo direction is confirmed.', 'drawn', 2.5, [N['roll_horn'], N['roll_wheel']], ROLL_CLEAR, False),
        'Leg swings in': (f'The leg swings {-mo.HAA_IN:.0f}° in, under the belly. The battery (not drawn) is why this side is smaller.', 'drawn', 3, [N['roll_horn'], N['roll_wheel']], ROLL_CLEAR, False),
        'Leg back': ('The leg returns to standing.', 'drawn', 1.5, [], ROLL_CLEAR, False),
    }


NOTE = ('Left rear leg of Fennec, version 6 (the L-marked printed parts, servo IDs 7, 8, 9). The other three legs are the same design, mirrored or turned around. '
        'Not drawn: wires and plugs, the trunk, the riser, the boards and the battery, so nothing here shows clearance to them. '
        'Screws and inserts are where the repo\'s build order puts them. The servo mesh\'s two discs are moved to the calipered faces (0.95 mm and 0.05 mm). '
        'On the drive-disc side of each joint the CAD leaves 0.4 mm that the screws pull shut. '
        'The check knows shapes only: no forces, bending or print accuracy. Playback is slowed and eased. Nothing on this page was tried on the real robot.')


def floor_solid(shoe):
    """a flat floor under the standing foot"""
    b = shoe.bounding_box()
    return m3.Manifold.cube([200, 90, 3]).translate([(b[0] + b[3]) / 2 - 100, (b[1] + b[4]) / 2 - 45, b[2] - 3])


def design():
    """-> (parts, steps) for explainer.build"""
    raw, stand = g.build(), g.joints(*mo.STAND)
    assert set(raw) == set(PARTS), set(raw) ^ set(PARTS)
    solids = {k: (link, s.transform((VIEW @ stand[link])[:3])) for k, (link, s) in raw.items()}
    floor = floor_solid(solids['shoe'][1])
    check_design(raw)
    text, turn = step_text(), VIEW[:3, :3]
    assert list(text) == list(mo.MOTION)
    moving = {link for link in ('body', 'hip', 'thigh', 'shin')
              for f in mo.MOTION.values()
              if not np.allclose(link_pose(link, f(.5)), np.eye(4)) or not np.allclose(link_pose(link, f(1)), np.eye(4))}
    parts = []
    for k, (name, what, get, color, away) in PARTS.items():
        link = solids[k][0]
        p = dict(name=name, what=what, get=get, color=color, shape=MeshShape(solids[k][1]),
                 away=tuple(float(v) for v in turn @ away))
        if link in moving:
            p['how'] = HOW.get(k, MOVES_WITH[link])
        if k == 'shoulder':
            p['see_through'] = True
        parts.append(p)
    parts.append(dict(name=FLOOR, what='A flat floor at the height where the foot stands. It is not a part of the robot.',
                      how='Drops away before a joint moves alone.', color='#b9b2a3', see_through=True,
                      shape=MeshShape(floor), away=(0., 0., -290.)))
    steps, floor_down = [], False
    for name, f in mo.MOTION.items():
        say, source, seconds, lit, apart, on_floor = text[name]
        moves = {}
        for k, (link, _) in solids.items():
            if any(not np.allclose(link_pose(link, f(i / 4)), link_pose(link, f(0))) for i in range(1, 5)):
                moves[N[k]] = lambda t, link=link, f=f: as_move(link_pose(link, f(t)))
        if name == 'Onto a stand':
            moves[FLOOR], floor_down = dict(slide=(0, 0, -FLOOR_DROP)), True
        touches = [(N[a], N[b]) for a, b in MATES] + ([(N['shoe'], FLOOR)] if on_floor else [])
        steps.append(dict(name=name, say=say, source=source, seconds=round(seconds, 2), moves=moves,
                          show=lit, touches=touches, clear=apart))
    return parts, steps


def overlap_ok():
    return [(N[a], N[b], why) for a, b, _, why in SHARE]


if __name__ == '__main__':
    out = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE / 'leg.html'
    parts, steps = design()
    explainer.build(out, 'Fennec leg, version 6: how it works', parts, steps, note=NOTE,
                    overlap_ok=overlap_ok(), cut='y', cut_at=float((VIEW @ [*g.KNEE, 1])[1]), samples=16)
