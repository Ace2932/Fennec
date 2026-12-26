"""Joint limit storage.

Per docs/notes-qol-features.md §3 the limits come from the URDF
`<limit lower upper effort velocity>` tags. Until the URDF exists,
this file provides hand-tuned conservative defaults keyed to the canonical
PER-LEG-SEQUENTIAL bus-ID map (nova_description/config/joint_id_map.yaml,
decided 2026-06-27 — each leg = haa,hfe,kfe in ID order):

  ID%3==1  (1,4,7,10)  = haa  hip abduction (coxa, 30 kg STS3215)
  ID%3==2  (2,5,8,11)  = hfe  thigh flexion (femur, 19 kg)
  ID%3==0  (3,6,9,12)  = kfe  knee (tibia, 19 kg)
  IDs 13..18           = arm (Phase 4 reserved)

WARNING: this was previously type-grouped (1-4 hip / 5-8 thigh / 9-12 knee),
which applied the WRONG joint-type limit to most IDs under the per-leg map
(e.g. ID2 got a ±45° hip limit but is actually a femur). Fixed 2026-06-27.
"""

import math
from dataclasses import dataclass
from typing import Dict, Iterable, Optional

from .derived_signs import DERIVED_HAA_URDF_SIGN


@dataclass
class JointLimit:
    """URDF-style joint limit. Angles in radians, velocity in rad/s,
    effort dimensionless (% of STS3215 stall, 0..1)."""

    lower: float
    upper: float
    velocity: float
    effort: float

    #: position margin inside the URDF limits (~2 deg per notes spec)
    margin: float = math.radians(2.0)

    @property
    def soft_lower(self) -> float:
        return self.lower + self.margin

    @property
    def soft_upper(self) -> float:
        return self.upper - self.margin


# Conservative defaults — REPLACE with URDF-derived values when URDF lands.
# Angles in radians. STS3215 supports ±180° physically but the leg
# kinematics constrain a much smaller range; pick ranges that won't
# crash linkages at first walk.
# Per-haa-ID INBOARD sign in the RAW-COUNT frame: +1 = increasing raw
# counts swing that leg toward the belly, -1 = decreasing does. NOT the
# frame the wrapper or this table's windows are in (URDF radians) — convert
# with confirmed_haa_inboard_urdf(), never use it directly (H1). UNKNOWN until
# homing calibration observes real motion — the config.py search_dirs
# are placeholders and encode "safe stop direction", NOT inboard.
# While a sign is None its haa gets the CONSERVATIVE SYMMETRIC ±15 deg
# (the chassis gate's inboard cap: belly-pack contact from ~18 deg at
# any hfe fold >= 30). Filling the sign unlocks the asymmetric
# 15-inboard / 40-outboard gate ROM. Splay choreography needs >15
# outboard, so fill these AT homing calibration (firmware-limits lane,
# closed 2026-07-06; signs pending hardware).
HAA_INBOARD_SIGN: Dict[int, Optional[int]] = {1: None, 4: None, 7: None, 10: None}


@dataclass(frozen=True)
class HaaSignConfirmation:
    """WHY a haa sign is believed — the observation behind the number (#161).

    A sign is only as good as the assembly it was observed on: a servo swap or
    a re-seat in a mirrored bracket can invert it with nothing to notice. The
    record names the assembly so a stale confirmation is visible rather than
    inferred.
    """

    sign: int  # +1 / -1, INBOARD sign in the RAW-COUNT frame (not URDF)
    observed_utc: str  # ISO-8601 UTC, when the motion was watched
    method: str  # how — e.g. "homing: +200 counts, foot toward belly"
    assembly: str  # which physical leg/servo the observation was made on


#: Bus ID -> the confirmation behind HAA_INBOARD_SIGN[id], or None.
HAA_SIGN_CONFIRMATION: Dict[int, Optional[HaaSignConfirmation]] = {
    jid: None for jid in HAA_INBOARD_SIGN
}


class UnconfirmedSign(RuntimeError):
    """A runtime haa sign is not backed by a recorded observation."""


def record_haa_confirmation(
    joint_id: int,
    *,
    sign: int,
    observed_utc: str,
    method: str,
    assembly: str,
) -> None:
    """Populate one hip's sign TOGETHER WITH the observation behind it.

    The only supported way to fill ``HAA_INBOARD_SIGN``. Filling it unlocks the
    asymmetric 15-inboard / 40-outboard ROM, i.e. 40 deg of travel toward the
    LiPo pack — a value that arrived by someone typing the derived table in
    looks exactly like one that was watched on the robot, and the derivation
    has been wrong before (#163 inverted both rear hips).

    Validates everything BEFORE writing either dict, so a rejected call cannot
    leave a sign without its record.
    """
    if joint_id not in HAA_INBOARD_SIGN:
        raise ValueError(
            f"joint {joint_id} is not a haa joint {sorted(HAA_INBOARD_SIGN)}"
        )
    if sign not in (1, -1):
        raise ValueError(f"joint {joint_id}: sign must be +1 or -1, got {sign!r}")
    fields = {"observed_utc": observed_utc, "method": method, "assembly": assembly}
    for name, value in fields.items():
        if not str(value).strip():
            raise ValueError(
                f"joint {joint_id}: {name} is required — a sign with no recorded "
                "when/how/on-what is not a confirmation"
            )
    HAA_SIGN_CONFIRMATION[joint_id] = HaaSignConfirmation(sign=sign, **fields)
    HAA_INBOARD_SIGN[joint_id] = sign


def clear_haa_confirmation(joint_id: int) -> None:
    """Drop a hip back to unconfirmed — servo swapped, bracket re-seated.

    Takes the SIGN with it: keeping the sign would leave the hip on the wide
    ROM under a record that no longer describes the hardware.
    """
    if joint_id not in HAA_INBOARD_SIGN:
        raise ValueError(
            f"joint {joint_id} is not a haa joint {sorted(HAA_INBOARD_SIGN)}"
        )
    HAA_SIGN_CONFIRMATION[joint_id] = None
    HAA_INBOARD_SIGN[joint_id] = None


def check_haa_sign_provenance() -> None:
    """Raise unless every populated haa sign has a matching confirmation.

    None is fine — that is the conservative symmetric ±15 state. What this
    refuses is a sign with no observation behind it, or one that has drifted
    from the observation it claims.
    """
    for jid, sign in HAA_INBOARD_SIGN.items():
        record = HAA_SIGN_CONFIRMATION.get(jid)
        if sign is None:
            if record is not None:
                raise UnconfirmedSign(
                    f"joint {jid}: has a confirmation but no sign — "
                    "use record_haa_confirmation() / clear_haa_confirmation()"
                )
            continue
        if record is None:
            raise UnconfirmedSign(
                f"joint {jid}: sign {sign:+d} has no recorded confirmation. "
                "Fill it with record_haa_confirmation() at homing — the "
                "derived table is a prediction, not an observation."
            )
        if record.sign != sign:
            raise UnconfirmedSign(
                f"joint {jid}: sign {sign:+d} disagrees with its confirmation "
                f"({record.sign:+d}, {record.observed_utc}, {record.assembly})"
            )


_HAA_INBOARD_CAP = math.radians(15.0)  # chassis-gate inboard cap
_HAA_OUTBOARD_CAP = math.radians(40.0)  # chassis-gate outboard cap


def confirmed_haa_sign(joint_id: int) -> Optional[int]:
    """The sign, but ONLY if a matching observation is on record (#161).

    This is what makes provenance load-bearing instead of decorative: the wide
    ROM is unlocked by the CONFIRMATION, not by the number. A sign typed
    straight into ``HAA_INBOARD_SIGN`` therefore buys nothing — the hip keeps
    the conservative symmetric ±15 window, which is the fail-safe answer for
    "we do not actually know which way this hip swings".
    """
    sign = HAA_INBOARD_SIGN.get(joint_id)
    record = HAA_SIGN_CONFIRMATION.get(joint_id)
    if sign is None or record is None or record.sign != sign:
        return None
    return sign


def confirmed_haa_inboard_urdf(joint_id: int) -> Optional[int]:
    """The confirmed INBOARD sign in the URDF-radian frame, or None.

    FRAME BUG FIXED HERE (H1). ``HAA_INBOARD_SIGN`` / ``confirmed_haa_sign()``
    are in the RAW-COUNT frame — that is what the bench probe observes
    ("+N counts, foot went inboard", derived_signs.DERIVED_HAA_INBOARD_SIGN).
    But every consumer of an inboard DIRECTION — the per-joint window below and
    wrapper._clamp_posture — works on URDF radians, BEFORE the counts adapter,
    and firmware_limits.build_joint_limits_data converts that URDF window to
    counts through urdf_sign. Raw and URDF differ by the haa urdf_sign, which is
    -1 at the FRONT (derived_signs step 4). Applying the raw sign directly
    opened the 40 deg side INBOARD on FL and FR once they were confirmed —
    toward the LiPo, the exact outcome the confirmation exists to prevent.

    The conversion lives HERE, once, so no consumer can pick up the raw sign by
    accident. The result is the model fact it must be — -1 on the left legs, +1
    on the right (+URDF haa moves every foot toward +y,
    test_positive_haa_moves_every_foot_toward_plus_y) — but it is reached
    THROUGH the confirmation, so an unconfirmed hip still gets None.
    """
    sign = confirmed_haa_sign(joint_id)
    if sign is None:
        return None
    # ponytail: uses the DERIVED haa urdf_sign, because it is the only source —
    # haa is excluded from hard-stop homing (#284) so no urdf_sign is ever
    # OBSERVED for it, and confirm_haa_sign() only ever records the derived raw
    # sign. Upgrade when haa gets an observed urdf_sign: take it from the
    # resolved calibration, the same one firmware_limits converts with.
    return sign * DERIVED_HAA_URDF_SIGN[joint_id]


def _hip_abduction(joint_id: int) -> JointLimit:
    sign = confirmed_haa_inboard_urdf(joint_id)
    if sign is None:
        # unknown direction -> both ways get the inboard cap
        lower, upper = -_HAA_INBOARD_CAP, _HAA_INBOARD_CAP
    elif sign > 0:
        lower, upper = -_HAA_OUTBOARD_CAP, _HAA_INBOARD_CAP
    else:
        lower, upper = -_HAA_INBOARD_CAP, _HAA_OUTBOARD_CAP
    return JointLimit(
        lower=lower,
        upper=upper,
        velocity=math.radians(180.0),
        effort=0.70,
    )


def _thigh_flexion(front: bool) -> JointLimit:
    # URDF-derived (nova.urdf.xacro hfe_fold/hfe_ext/hfe_ext_front): fold
    # (+, toward-trunk) caps at +50 deg for ALL four legs (hfe_fold=0.873
    # rad — tibia flank grazes the riser skirt from ~+55).
    # LA-12 FIX 2026-07-11: was a flat -30..+90 placeholder, ~40 deg beyond
    # the true +50 fold cap on every leg and blind to the front/rear split.
    #
    # Away-trunk (-, forward protraction): LA-13 (2026-07-11) introduced a
    # tighter -50 deg FRONT cap (hfe IDs 2=FL, 5=FR) on the theory that a
    # -86 front reach hits the forward integrated head (D456 face / L2
    # crown). #47 (2026-07-11, MEASURED — hardware/cad/chassis/
    # head_cap_sweep.py): a FINE hfe sweep of the front leg vs the REAL
    # head assembly (head.stl, l2_adapter.stl, head_ear.stl/_L.stl, plus
    # convex hulls of the non-watertight l2_ref.stl/d456_ref.stl) found
    # ZERO contact anywhere in the front leg's structurally-reachable hfe
    # range (past leg_v6's own measured ~93deg self-collision mech stop),
    # min clearance ~34mm at legal haa. The -50 cap was set the SAME DAY
    # the head moved forward onto the front-shoulder deck and was never
    # re-validated after that move — stale, not conservative-by-design.
    # FRONT and REAR now share the same real governing constraint (leg
    # self-collision, LA-19: clean to 92.5deg, first contact 93deg) —
    # `front` is kept as a parameter (not collapsed away) so a future
    # head-position change has one obvious place to reintroduce a split.
    # LOOSENED TO MECHANICAL 2026-07-25 — the +50 fold cap moved OUT of this
    # scalar and into the posture-aware gate.
    #
    # +50 is the riser-skirt bound at ONE posture: full outboard splay with the
    # knee fully folded. It is not the bound anywhere else — measured
    # (hardware/cad/chassis/hfe_envelope.py) the front leg reaches +60.7 at
    # haa 0 (2026-12-25, was +70.6 without the shoulder and trunk), which is exactly where trot and crawl run. A per-joint scalar
    # CANNOT express a limit that depends on the other two joints, so holding
    # +50 here clipped every gait to another posture's worst case.
    #
    # The chassis constraint is now enforced upstream, per posture, by
    # nova_ops.safety_envelope.rom_envelope, applied by wrapper.publish().
    # THIS limit is now purely MECHANICAL: leg self-collision is measured at
    # 93 deg (leg_v6 LA-19, clean to 92.5), and 86 deg keeps the same 7 deg
    # margin the away-trunk side already used — so the window is symmetric.
    #
    # ⚠ CONSEQUENCE: this clamp is no longer a backstop against a riser-skirt
    # strike. It only stops a command from exceeding what the LINKAGE can do.
    # A skirt strike is now prevented solely by the posture gate upstream.
    lower = -86.0 if front else -86.0
    return JointLimit(
        lower=math.radians(lower),
        # DECIDED 2026-07-25 (issue #142): this stays MECHANICAL. The host posture
        # gate is the sole chassis protection pre-homing.
        #
        # [Numbers as measured 2026-07-25. Since 2026-12-25 the front cap is flat, 59 deg,
        # to 10 deg inboard; the drop to 14 at 12-15 deg is still there.]
        # A firmware posture rule was evaluated and rejected -- not on effort, on
        # measurement. The chassis tightness is entirely INBOARD (the belly pack: the
        # bound drops from +66.3 at haa 0 to +57.0 at 1 deg inboard, +13.8 at 15),
        # while outboard stays roomy (+66.1 at 1 deg, +46.8 at full 40 splay). The
        # firmware reads /joint_commands in the SERVO frame, where which haa direction
        # is inboard is exactly what HAA_INBOARD_SIGN leaves None until homing. So any
        # firmware rule must key on |haa| and assume the inboard value BOTH ways --
        # capping hfe at +57.0 from 1 deg onward, which clips the trot. A scalar and a
        # sign-agnostic posture rule are forced to the same worst case, so neither can
        # be simultaneously safe and non-clipping. Mechanical is the only option that
        # is neither.
        #
        # ACCEPTED COST: a host-side bug that publishes a deep fold reaches the
        # chassis with nothing beneath it. The Teensy protects the LINKAGE only.
        # REVISIT AT HOMING: once HAA_INBOARD_SIGN is filled the firmware can tell
        # inboard from outboard and a real posture rule becomes worthwhile -- same
        # unlock as #145, do them together.
        #
        # RE-LOOSENED to mechanical once the precondition was actually met:
        # wrapper.publish() now applies rom_envelope.hfe_bounds() per leg BEFORE
        # these per-joint scalars, so the chassis constraint is enforced at the
        # choke point every publisher passes through -- including
        # nova_calibration's servo_homing and actuator_char, which publish
        # /joint_commands directly and never touch nova_locomotion.solve_side.
        # Locked by test_safety_envelope.test_posture_gate_* .
        upper=math.radians(86.0),
        velocity=math.radians(220.0),
        effort=0.70,
    )


def _knee() -> JointLimit:
    # URDF-derived (nova.urdf.xacro kfe_range=1.9 rad = 108.86 deg ~= 109 deg,
    # matching leg_ik.LegParams.kfe_range and the chassis/leg_v6 check_fit
    # sweep gates, which test kfe software limit at +-109 and treat +-118 as
    # the measured mechanical stop). LA-11 FIX 2026-07-11: was 130 deg, above
    # the ~113-115 deg CAD plastic-contact sweep and the 109 sw ROM used
    # everywhere else — would have crashed the knee into its hard stop.
    # Never lock to 0 (lower margin unchanged).
    # SIGN CORRECTED 2026-07-25. This window was [+5, +109] — kfe treated as a
    # positive bend MAGNITUDE. It is not: leg_ik/URDF kfe is SIGNED, and the
    # built TRANSLATED knee config puts every commanded knee NEGATIVE.
    #
    # Nothing converts between them. solve_side() returns physical angles,
    # pose_to_positions() is a pure slot remap, and the node publishes that
    # verbatim — so the envelope was clamping EVERY knee command to the +5 floor:
    #
    #     trot FL kfe commanded -73.1  ->  published +7.0   (soft lower)
    #     trot RL kfe commanded -95.1  ->  published +7.0
    #
    # i.e. the robot would have been commanded to near-straight knees under load
    # on its first stand. Never caught because no test crossed the gait ->
    # publish frame boundary; solve_side, within_limits and limits.py were each
    # tested in isolation. test_end_to_end_gait_survives_the_envelope now does.
    #
    # Everything the robot commands lives in -95.1 .. -71.1 (trot, crawl, all
    # three choreo poses), so [-109, -5] clears it by 11.9 / 64.1 deg. -109 is
    # the URDF kfe_range; -5 keeps the original "never lock the knee straight"
    # intent, now on the correct side of zero.
    return JointLimit(
        lower=math.radians(-109.0),
        upper=math.radians(-5.0),
        velocity=math.radians(240.0),
        effort=0.70,
    )


def _arm_placeholder() -> JointLimit:
    # Phase 4 — wide-open default until arm install
    return JointLimit(
        lower=math.radians(-150.0),
        upper=math.radians(150.0),
        velocity=math.radians(180.0),
        effort=0.60,
    )


class JointLimits:
    """Bus-ID-indexed limit table."""

    def __init__(self, by_id: Dict[int, JointLimit]):
        self.by_id = dict(by_id)

    def get(self, joint_id: int) -> Optional[JointLimit]:
        return self.by_id.get(joint_id)

    def __contains__(self, joint_id: int) -> bool:
        return joint_id in self.by_id

    def ids(self) -> Iterable[int]:
        return self.by_id.keys()


def load_default_limits(include_arm: bool = False) -> JointLimits:
    """Return the v1 active leg limits (IDs 1..12). Pass include_arm=True
    to also populate IDs 13..18 with placeholders (Phase 4)."""
    table: Dict[int, JointLimit] = {}
    # PER-LEG-SEQUENTIAL: each leg = (haa, hfe, kfe) in ID order (FL,FR,RL,RR).
    for leg in range(4):
        base = 1 + leg * 3
        front = leg < 2  # leg 0=FL, 1=FR, 2=RL, 3=RR (joint_id_map.yaml)
        table[base] = _hip_abduction(base)  # haa  (IDs 1,4,7,10)
        table[base + 1] = _thigh_flexion(front)  # hfe  (IDs 2,5,8,11)
        table[base + 2] = _knee()  # kfe  (IDs 3,6,9,12)
    if include_arm:
        for i in range(13, 19):
            table[i] = _arm_placeholder()
    return JointLimits(table)
