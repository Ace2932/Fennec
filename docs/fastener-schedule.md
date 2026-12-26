# Fastener Schedule — chassis / head / electronics (audit 2026-07-08)

Every screwed connection with the **standard hardware** it takes + the verification
that the hole/boss actually works for it. Standards used: metric socket-cap (SHCS)
unless noted; **clearance** Ø — M2 2.3, M2.5 2.9, M3 3.4; **Ruthex heat-set** bore
Ø4.0 (M3, OD 4.6, len 5.7 — the "M3×5.7"; short "M3×3.8" where a part is thin),
Ø3.0 (M2, OD 3.2, len 4.0). Boss wall must be **≥1.5mm** (M3) / **≥1.0mm** (M2)
around the insert — verified by ring-in-mesh test.

## Why this audit happened
Bosses were originally sized ~Ø5–6 → 0.3–0.7mm insert walls (M3 heat-sets split
below ~0.75mm). Fixed: widened/relocated the M3 bosses where structural; switched
the LIGHT, pinched mounts (cradle clamps + deck-ties, control-pod) to **M2**
(1.0–1.4mm wall in the 6mm posts, huge load margin); short M3×3.8 inserts where a
part is <6mm. All insert walls now pass.

## Schedule

| Connection | Screw (std) | Hole / insert | Engage | Wall | Status |
|---|---|---|---|---|---|
| **head → neck bracket** ×4 | **NYLON M3×10** (#42 breakaway) 🔴 *was M3×12: 2026-12-25, seat x115.95 + 12 = 127.95, bore ends x127.2, so it bottoms by 0.75 before it clamps* | rear c'bore Ø6.5×3 + wall clear Ø3.4; **M3×5.7 insert** in the head boss (HM_Y=10, centered bore↔edge) | ~~5.7~~ 4.95 | 1.7–2.2 | ✅ (AUD-12 fix 2026-07-10: the old USB-C column channel ran straight through the boss and voided the +y pair of inserts — **0.0mm floor/wall measured at both** (2 of 4 bolts). `head.scad`'s channel rerouted to share the L2 cable bore below the boss top instead of cutting new boss material; all 4 boss floors now probe-verified SOLID (was 0.0 → now solid at every axis). `check_fit.py` case 14 gates this axis going forward; nylon breakaway fuse function unaffected — no bolt/insert position moved) |
| **neck bracket → deck** ×4 | M3×8 SHCS | base clear Ø3.4; **M3×3.8 SHORT insert** pressed into the shoulder deck (`leg_v6/shoulder.scad` `neck_heatset` pockets — printed pilots, no drilling, no nuts) | 3.8 | 2.3 floor | ✅ (NO-DRILL fix 2026-07-10: was drill-at-assembly Ø3.4 + nyloc below. Front pair relocated trunk x110→x117 off the shoulder's 22.5mm rear-wall rib onto the flat deck; probe-verified 2.3mm floor under all 4 pilots) |
| **L2 → l2_adapter** ×4 | M3×10 **CSK** (90° flat) | adapter CSK Ø6.2→3.4; into the **Unitree L2 base M3 threads** | ~5 | n/a | ✅ ⚠ confirm L2 base is M3-threaded at bench |
| **l2_adapter → crown** ×2 | M3×8 SHCS (from below) | crown clear Ø3.4; **M3×3.8 SHORT insert** in the 5mm adapter (L2 sits on top, can't boss up) | 3.8 | ≥1.5 | ✅ (relocated 114,±9 clear of the L2 CSK) |
| **ears → head pad** ×4 (2/ear) | **M3×8 SHCS** *was M3×10* | ear-foot clear Ø3.4; **M3×3.8 SHORT insert** *was M3×5.7; the bore has been the short one since #70* in the pad, 4.7 deep | 4.0 | ≥1.5 | 🔴→✅ **CORRECTED 2026-12-25**: the M3×10 was 1.8 too long, and the ear blade stood over all 4 bolts (yaw of 2026-07-13). Moved to (74.5, ±4) and (83.5, ±17), one each side of the blade. **Ears go on AFTER the L2 and come off BEFORE it.** Gated: `access_check.py` |
| **riser → shoulder flange** ×4 | M3×12 SHCS | flange clear; ~~**M3×5.7 insert** in the riser end-wall pad (pressed inner)~~ **plain M3 nut** in a slot, from below, glued (2026-12-25: the deck covered half of the insert's way in, no insert could be pressed) | ~~5.7~~ nut 2.4 | ok | ✅ (pre-audited 2026-07-06; CR-8 #1 stack-verified 2026-07-10 — reconciled shoulder.scad/design-outline.md off M3×10) |
| ~~**shoulder flange feet → trunk floor** ×4, M3×14 CSK + nyloc~~ **GONE 2026-12-25** | — | the feet ran into the trunk end ribs, and at the front they stood in the swing of the folded thigh | — | — | replaced by the row below |
| **shoulder → trunk end rib** ×8 (4/end) (`shoulder.scad` `TRUNK_SCREWS`) | **M3×12 SHCS** + M3 nut: upper pair **plain hex** (sits in the stock slot, 3.1 wide, a nyloc does not fit), lower pair **nyloc** (the 4 bought for the feet) | head on the 4.0 flange, driven straight from the shoulder side through the Ø6.0 channels; trunk rib 3.5 | nut | grip 7.5 → 4.5 for the nut (plain 2.4, nyloc 4.0); the tip needs 8.0 behind the flange, open | ✅ **gated 2026-12-25** (`shoulder_joint_checks`: way in, seat, bore, real hex nut). Threadlocker on the plain nuts. The old 8 screws had no way in from either side |
| **battery pocket → floor (top-flange)** ×6 | **M3×10 CSK** (from above) | `floor_plate.scad` Ø3.4 clear + 90° csk (top z5.9) + stock trunk floor Ø3.4 (printed in, `trunk_build.py`); into a **M3×3.8 SHORT insert**, vertical, mouth-up, in the `battery_pocket.scad` rim-flange pad at (x ~~−40~~ **−35**/0/+40, y ±27.5; −35 since #68, row corrected 2026-12-25) | 3.8 | ≥1.5 | ✅ (AUD-11 fix 2026-07-10 — supersedes the AUD-1 side-loaded M3 nut trap, which cut a **0.0mm wall breach into the LiPo cavity** at all 6 mounts, the confirmed defect this closes. Bolt/insert axis BOSS_Y 26.5→27.5 seals a ring-verified 1.5mm wall; pad OUTER edge pinned at y=30.75, unchanged, so leg-sweep clearance is identical to the AUD-1 build — check_fit.py exits 0, no leg-sweep regressions) |
| **board standoffs → trunk** ×4 (2026-12-25, had no row; the holes were Ø2.5 self-tap pilots, too small for a screw into brass) | **M3×10 CSK** (from below, **before the battery pocket**) | trunk floor Ø3.4 + 90° csk, `floor_plate` Ø3.4; brass M3×20 standoff | 4.1 | — | ✅ |
| **buck cards → floor plate** ×13 (2026-12-25) | **M2×6** SHCS | card hole Ø2.18; **M2×4 insert** in a 4 high post | 4.4 | 0.4 bore + 2 plate | ✅ |
| **fuse bracket → rear shoulder wall** ×4 (2026-12-25) | **M3×8** SHCS, head sunk | bracket Ø3.4, 2.8 grip; **M3×3.8 insert** in the wall | 3.8 | — | ✅ |
| **fuse block → bracket** ×1 (2026-12-25) | **M3×8** + washer Ø15 or more + M3 nut in a slot | block foot hole Ø11.1 | nut | — | ⚠ live before the fuse: cover it. Slot takes a hole 8 to 22 from the end, not measured |
| **control_pod → riser** ×4 | **M2×6** SHCS 🔴 *was M2×8: 3.5 column + 4.05 bore = 7.55, bottoms by 0.45 (2026-12-25)* | pod column clear Ø2.3; **M2×4 insert** in the riser pocket-pad (pad y widened ±14) | ~~4.0~~ 2.5 | ≥1.0 | ✅ (light mount; pinched pad → M2). 2026-12-25: 2 feet on the pod now land on the rear shoulder deck, so the slap does not go through these |
| **cradle → deck (tie)** ×4 | **M2×8** SHCS (from below) | riser deck clear Ø2.3; **M2×4 insert** in the upright base | ~~4.0~~ 3.5 | 1.4 | ✅ (6mm post → M2; huge margin). 2026-12-25: the Ø3.8 heads ran into the riser skirt (all 4) and end wall (rear 2); riser now has a groove for each, and a 0.5 seat pad so ×8 cannot bottom. ⚠ the PRINTED cradle has a 0.9 mm sliver in both +y insert bores (see `jetson_case_mount.scad`) |
| **clamp bar → upright** ×4 (2/bar) | **M2×8** SHCS | bar clear Ø2.3; **M2×4 insert** in the upright top; bar underside bears the case corner columns (z102.8) | ~~4.0~~ 3.5 | 1.4 | ✅ (#44: 2 bars replaced the 4 clamps). 2026-12-25: bar 4.0 → 4.5 thick so ×8 cannot bottom. ⚠ "bears the case" is NOT shown: the model has 1.2–2.8 mm of air there, shim after measuring |
| ~~**OLED bracket → pod deck** ×2~~ **GONE** (bracket deleted 2026-08-10, #35; row struck 2026-12-25). Now **`oled_tray` → rear shoulder deck** ×4, M3×20 SHCS into M3×3.8, see `master-bom.md` | **M2×8** SHCS (down) | bracket foot clear Ø2.3; **M2×4 insert** in the pod deck +y edge (x-96/-71, y23) | 4.0 | 1.5 | ✅ (#40: OLED split off pod) |
| **SSD1331 → ~~OLED bracket~~ `oled_tray`** ×4 (2026-12-25: the nut and panel text here described the deleted bracket; see `oled_tray.scad`) | M2×6 SHCS ~~+ **M2 nut**~~ into M2×4 insert | bracket panel clear Ø2.3; PCB behind, nut on the +x side | nut | n/a | ✅ |
| **E-stop** ×1 | mxuteuk 22mm 2NC **Ø22 barrel + supplied nut** | Ø22.6 deck hole; Ø40 mushroom; 77mm total; **panel max 6mm** (deck 5 ✓); ~30×30×48 block below (pod gussets flank it y±17) | — | — | ✅ verified vs the Amazon part 2026-07-08 |

leg_v6 fasteners (coax/femur/tibia/shoulder/horn/wheel/foot) were audited
2026-07-06 (memory: heat-set insert notes) — M3/M2.5/M2 clearances + Ruthex M3
bores, all standard; not re-listed here.

## leg_v6 STS3215 servo screws — MEASURED 2026-07-11

Every servo (HAA in `coax`, HFE in `femur`, KFE in `tibia`) takes 3 fastener
families: 4× **M2 case-mount** (replaces the stock self-tap columns — see
`leg_v6_common.scad:24` — **too short stock**, already known), 4× **M3
horn** (driven-side yoke arm → the servo's OUTPUT horn), 4× **M3 wheel**
(idler-side yoke arm/boss → the BOTTOM WHEEL, **no center screw** — the wheel
disc carries only a plastic idler boss there, `WHEEL_CTR_D` relief, not a
thread). All 3 joints take the SAME 12 screws/servo, but **lengths differ by
joint** — measured via `trimesh` ray-casts on freshly-rendered STLs
(`coax_R`/`femur_R`/`tibia_R`/`shoulder`/`shoulder_plate`/`knee_arm`), not
assumed from the SCAD constants. A driven-side **stock retention screw**
(Ø5.4 head × ~1.5mm proud, factory-installed with the horn) is NOT sourced —
only its clearance counterbore (`HORN_CTR_D`/`HORN_CTR_DEEP`) is a design
concern.

| Connection | Screw (std) | Hole / stack | Engage | Grip | Status |
|---|---|---|---|---|---|
| **case → HAA (coax)** ×4, **case → KFE (tibia)** ×4, **case → HFE (femur) NEAR pair** ×2 (`COL_PTS` x=−8.3) | **M2×9 self-tap, CSK** 🔴 *was M2×22* | `M2_CLEAR` 2.3 clear + Ø4.6→2.3 countersink through the printed floor | into servo case column, **7.0 mm blind (MEASURED)** | **floor 2.125mm MEASURED** (ray-cast, all 3 parts agree exactly; ~0.4mm under the nominal `FLOOR`=2.5 comment — real bay-cavity-cut boundary sits at z=−20.075, not the `FLOOR_TOP` reference) | 🔴 **CORRECTED 2026-08-02 — the "≥22 baseline" this row used to confirm was itself back-solved from an ASSUMED 19.9 mm column.** Real column is **7.0 mm blind, measured**: floor 2.125 + 7.0 = **9.1 mm max**, so M2×9. An M2×22 drives ~13 mm past the bottom of a blind hole. See the CASE SCREWS block below |
| **case → HFE (femur) FAR pair** ×2 (`COL_PTS` x=−32.8, under the LA-6/`SUB_FLOOR` underside ramp) | **M2×13 self-tap, CSK** 🔴 *was M2×25* | same, but floor is ramped **4.4mm deeper** here (femur-local x=32.8) | into servo case column, **7.0 mm blind (MEASURED)** | **floor 6.525mm MEASURED** (+4.4mm vs the near pair — exact match to the ramp's own "rise 4.4" design note) | 🔴 **CORRECTED 2026-08-02.** floor 6.525 + **7.0 measured** column = **13.5mm MAX** before bottoming → **M2×13** (M2×14 bottoms by 0.5). The old row's whole chain was built on a column depth *back-solved from the 22mm baseline* — the 22 was never independently measured, so it confirmed itself. That is the circular-self-confirmation trap |
| **horn → HAA** ×4 (`shoulder_plate.scad`), **horn → KFE** ×4 (`knee_arm.scad`) | **M3×6** 🔴 *was M2.5×6* | `M3_CLEAR` **3.4** clear through `ARM_THK`=4.0, no head c'bore | into horn disc — **2.40 mm CALIPERED 2026-08-03**; BCD holes are **THROUGH** with **1.90 mm of air behind** (4.30 total). 🔴 *was "~3.05" — that is the raised central HUB, not the plate at R=7; see `dimensions.md`* | **grip 3.6mm MEASURED** (4.0 − 0.4mm `HORN_OD` locating-recess that spans the whole horn footprint) | ✅ M3×6 → **2.40 mm engagement = 100% of the 2.40 plate, tip exactly flush.** Cannot bottom — the hole is through with 1.90 mm behind. 💡 **The servo's own STOCK screw is M3×6**, so this position needs no purchase. 🔴 **THREAD CORRECTED TO M3 2026-08-02 (#263)** — the FEETECH STS3215 spec gives the disc threads as M3. Length math is unchanged (grip is geometry, not thread), but `M25_CLEAR` is **deleted** from `leg_v6_common.scad` |
| **HFE block → coax (retention)** ×2 (`coax_hfe_block.scad`, #226 option C) | **M3×16 SHCS** | `M3_CLEAR` 3.4 through the tenon + Ø6.0 head c'bore on the block's outboard face | **SLIM M3 heat-set: 4.0 mm OD × 6.0 long** — ✅ **SOURCED 2026-08-03: uxcell `B07R9SP532`** ("M3 x 6mm(L) x 4mm(OD)", M3×0.5, 50 pcs). ⚠️ **4.0 OD is NON-STANDARD for M3** (the industry table is hole 4.0 / OD 4.6 / wall 0.95) and **OD 4.0 is the M2.5 row**, so *check the thread on arrival, not just the OD* — a substituted part at this OD is most likely M2.5, which an M3×16 will not enter. In a **Ø3.5 × 6.5** bore at the mortise blind end (x 46.35 → 39.85). ⚠️ **NOT the 4.6 mm OD insert used everywhere else** | **RE-MEASURED 2026-08-02: head seat x=57.0, pocket bottom x=39.85 → 17.2 mm span; M3×16 engages 5.2 mm of the 6.0 insert (1.73×D) and stops 0.8 mm clear of the bottom. Pull-out π·4.0·6.0 = 75.4 mm² → SF 2.4–3.4, now gated.** Bolt axis moved z 11.5 → **11.7** to sit centred in the slot | ✅ **Why a different insert:** the insert must TRAVEL ~10 mm down the mortise to reach its bore, and that slot was **4.00 mm** against a 4.6 mm insert — undeliverable at any print accuracy, a valid seat with no path, the same failure that retired this joint's cap. Growing the slot to 5.0 for a 4.6 insert puts the roof at exactly 1.50 mm (`MIN_SECTION_MM`, no margin) and more forces `GROW_Z1` up, which **hits the shoulder at haa −40**. Pull-out goes as π·D·L, so 4.0×6.0 = **75 mm²** vs 4.6×5.7 = 82 mm² — **92 % of the strength for a 0.4 mm slot growth instead of 1.0**. `MORT_Z1` 13.5 → 13.9; roof 1.95 mm, floor 1.95 mm, both gated. Retention only — the tenon carries the moment in bearing (66 N/bolt cyclic vs ~160–225 N wet pull-out at this area, SF ≈ 2.4–3.4). `insert_path_checks()` now sweeps the insert's DIAMETER down its delivery path |
| **knee_arm → femur shelf** ×4/leg = 16 (`knee_arm.scad`) | **M3×8 SHCS** ⚠️ *corrected from M3×10 the same day* | 2× Ø3.1 dowel-fit + 2× Ø3.4 clear through the 4.0 plate, head on top (no c'bore) | **M3×5.7 insert** in the femur shelf | **MEASURED by `engagement_checks()`: grip 2.18 mm** — the plate is 4.0 thick but carries a **Ø6.4 × 1.8 head counterbore**, so the seat is 1.8 below the top face. M3×8 → **5.82 mm into the 6.2 bore (1.94×D)**. ⚠️ **My first derivation said M3×10 and was wrong**: it took the head seat from the part's bbox top and missed the counterbore. M3×10 leaves 7.82 mm against a 6.2 bore — **it bottoms** | ⚠️ **THIS ROW DID NOT EXIST until 2026-08-02.** The joint is in `leg_v6/README.md` and in the CAD, but no length was recorded anywhere — the same gap that let the HFE block ship an M3×22 that bottoms out |
| **shoulder_plate → shoulder deck** ×4/plate = 16 (`shoulder_plate.scad`) | **M3×6 SHCS** ⚠️ *corrected from M3×8 the same day* | flange clear Ø3.4, head on top | **M3×5.7 insert** in the deck (`PLATE_BX`×`PLATE_BY`, bored from `DECK_Z1`=41.5) | **MEASURED by `engagement_checks()`: grip 1.38 mm** — same **Ø6.4 × 1.8 counterbore** as knee_arm. M3×6 → **4.62 mm into the 6.2 bore (1.54×D)**. ⚠️ **My first derivation said M3×8 and was wrong** for the same reason (bbox top ≠ head seat); M3×8 leaves 6.62 mm against 6.2 — **it bottoms by 0.42 mm** | ⚠️ Row did not exist until 2026-08-02 |
| **horn → HFE** ×4 (`coax.scad` inboard arm) | **M3×5** 🔴 *was M2.5×5* | same (`M3_CLEAR` **3.4**), but arm backs onto the HAA pocket cavity, so the head sinks into a **90° countersink, COUNTERSUNK screw (ISO 10642), 2026-12-25** (LA-7: 3.2mm local budget, not the full 4.0mm `ARM_THK`) | into horn disc | **grip 2.8mm MEASURED** (3.2 local budget − 0.4mm recess; `ctr_deep=1.65` override on the center relief only) | ✅ M3×5 → **2.20 mm = 92% of the 2.40 plate.** 💡 Stock **M3×6 also works here**: 3.20 mm protrudes 0.80 mm past the plate into the 1.90 mm gap, it does NOT bottom. *(I earlier said a ×6 bottoms by 0.15 — computed against the wrong 3.05 figure AND a blind-hole assumption, both since disproved.)* |
| **wheel → HFE** ×4 (`coax_hfe_block.scad` arm+boss — moved off `coax.scad` in #226 option C), **wheel → KFE** ×4 (`femur.scad` own bottom arm+boss) | **M3×8** 🔴 *was M2.5×8* | `M3_CLEAR` **3.4** clear + **Ø6.0** head c'bore (**1.6mm real depth**, measured — the shared `wheel_couple_neg()` cylinder is nominally 2.6 but 1.0mm of that is overcut margin below the true exterior) | into wheel disc (~2.1mm MEASURED directly off `servo.stl`, matches the ~2.15 doc figure) | **grip 6.44mm MEASURED after the 2026-08-02 counterbore fix** (was 7.25). `WHEEL_HEAD_CB_DEEP` 1.6 → **2.4** in the shared `wheel_couple_neg()`, which only HFE and KFE use — **engagement 0.76 → 1.56mm, same ×8 screw**. ⚠️ **×D ratios RESTATED for M3 (#263):** 1.56/3.0 = **0.52×D** (was quoted 0.62×D against the wrong D of 2.5); the pre-fix 0.76mm is **0.25×D**, not 0.30. The absolute millimetres are measured and unchanged — only the ratio's denominator was wrong. Length could never fix this: a longer screw bottoms in the ~2.1mm disc. Engagement = length − GRIP, and the counterbore is what sets grip. ⚠️ Deliberately +0.8 not +1.0: the 2.1mm disc is measured off `servo.stl` and its TAPPED depth is unknown, so 0.54mm of anti-bottoming margin is kept. **FIRST-ARTICLE: measure the disc's real thread depth** — if the holes are through, +1.2 is available. ⚠️ The HAA wheel is cut separately in `shoulder.scad` (its own 1.8 c'bore, 1.40mm engagement) and must NOT be deepened: 2.4mm into a 2.1mm disc bottoms | ✅ 7.25+~1.7 target=8.95 → round DOWN to 8 (**thin: only ~0.75mm real engagement into the 2.1mm disc — tightest joint in this table**) |
| **wheel → HAA** ×4 (`shoulder.scad` wheel boss, long rear-wall→wheel-face reach) | **M3×14** 🔴 *was M2.5×14* | **Ø6.0** head c'bore (**1.75mm measured**, code says 1.8) at the rear-wall exterior | into wheel disc | **grip 12.6mm MEASURED** (boss reaches 14.35mm total, far longer than the leg's own 4.85mm boss) | ✅ 12.6+~1.7 target=14.3 → round DOWN to 14 |
| **stock retention screw** (driven side only — HAA/HFE/KFE horns, NOT wheels) ×1/servo | **STOCK** (Ø5.4 head × ~1.5mm proud, factory-installed with the horn) | printed clearance only: `HORN_CTR_D` Ø6.5 blind c'bore, `HORN_CTR_DEEP` 2.5mm generic. 🔴 **The "1.65mm at coax's inboard arm" figure in this row was WRONG — the built mesh measures 2.55mm** (probed on `coax_R.stl` 2026-08-03 along −X from the horn seat face x=16.05: solid starts x=13.50 across r 0..3, i.e. the full Ø6.5 pocket). The Ø20 disc locating recess measures 0.40–0.45 at r≥3.25, matching the documented 0.4. ⚠️ **The doc understated the margin, which is the safe direction but still wrong** — it had this joint looking like a 0.15mm squeak when the part has 0.55mm. **CLEARANCE CONFIRMED: hub stands 2.00mm proud** (CALIPERED 2026-08-03: disc 2.40, disc-bottom-to-hub-top 4.40) **against a 2.55 pocket → 0.55mm clear.** LA-7's first-article check is satisfied | n/a | n/a | ✅ NOT sourced — comes with the servo/horn kit |

**Horn disc thickness note:** the wheel disc (~2.1mm) was confirmed by direct
ray-cast on `feetech_servo_models/converted_stl/servo.stl` (clean, unambiguous
flat face). The horn disc resisted the same clean read — cross-section slicing
showed a 4-lobed registration ring (r 5.75–10) rather than a simple flat disc,
so the horn engagement bound above uses the project's own CALIPERED figure
(~3.05mm, from the 35.5mm real disc-to-disc measurement, `leg_v6_common.scad`
rev-3) rather than a shakier mesh read of that specific feature.

**Stock vs source:** case screws are confirmed too short stock (already
documented). No verified stock M3 horn/wheel screw length was found in this
repo to compare against — every position above adds a 3.6–12.6mm printed
yoke arm/boss between the screw head and the disc that a stock (thin-arm,
direct-mount) screw isn't sized for; **source all 4 M3 lengths (5/6/8/14mm)
explicitly**, don't assume the servo kit's screws cover any of them. The servos
*do* ship disc screws, but they are sized for direct thin-arm mounting and are
too short for every position in the table above.

**~~Open finding~~ CLOSED (re-checked 2026-07-26):** the phantom 5th "center
(wheel is M2.5)" clearance hole in the shared `wheel_couple_neg()` was already
removed under **#51 (2026-07-11)** — the module now cuts only the 4 BCD screws
plus the blind `WHEEL_CTR_D` idler-boss relief, so nothing is latent in
`coax.scad`'s HFE or `femur.scad`'s KFE wheel coupling. This paragraph was
stale, not the code. ✅ `design-outline.md:95` ("4× M2.5 + ctr") **also fixed
2026-08-02** — it repeated both retired assumptions (the phantom centre screw
*and* the M2.5 thread).

**Head protrusion at the wheel BCD (noted 2026-07-26, first-article check):**
the counterbore (**now Ø6.0**, #263) is **1.6 mm deep** (above) while an M3 SHCS
head is Ø5.5 × ~3.0 mm tall, so each of those 8 heads per leg stands **~1.4 mm
proud** of the yoke bottom-arm / coax outboard-arm exterior — worse than the
~0.9 mm this paragraph recorded for M2.5. Both faces look into free air (femur
underside at the knee, coax outboard flank) and the sweep gates are run against
the STLs, which do not model heads — so this is a snag/scuff item, not an
interference one. **Use M3 BUTTON head** (ISO 7380, Ø5.7 × 1.65 tall): it drops
the protrusion to ~0.05 mm, effectively flush, and Ø5.7 still clears the 6.0
c'bore. That is why the 6.0 figure was chosen over the 5.5 an SHCS alone needs.

🔴 **SUPERSEDED FOR horn → HFE, 2026-12-25: that position takes a COUNTERSUNK M3×5.**
Measured with solids: the HAA servo case sits 0.45 mm off the arm, a button head is
1.65 tall, and all four overlapped the servo by 4.6 to 30.5 mm³. `coax.scad` now has
the cone and the gate checks it. M3×6 countersunk fits too: it passes the disc by 0.8
into the 1.9 of air. HAA and KFE stay button.

🔴 **BUTTON IS MANDATORY AT THE HORN POSITIONS, AND FOR A DIFFERENT REASON —
BENCH-FOUND 2026-08-07.** Everything above is about the WHEEL counterbores and
concludes "snag/scuff, not interference". That reasoning does not carry to the
horn side, and reading it as if it did is the trap:

* the horn positions have **NO head counterbore at all** (`horn_couple_neg()`
  cuts `M3_CLEAR` straight through `ARM_THK`), so the *entire* head height
  projects off the arm face — 1.65 mm for a button, **3.00 mm for a socket cap**;
* at **horn → HFE** that face is the coax INBOARD arm, and the volume the head
  projects into is the **HAA servo pocket**. The HAA servo drops into that same
  space afterwards (README "Assembly order": bolt femur↔coax first, *through the
  empty haa pocket*, then plug and drop the haa servo). So a head that is
  merely "proud" here is not scuffing air — it is eating the servo's seat.

Aiden hit this with real parts: cap heads "take a ton of space" in the pocket the
second servo has to fit. **Use M3 BUTTON (ISO 7380) at all three horn positions.**
The servo's own stock M3×6 screws are button-profile and are the correct screw
for horn → HAA and horn → KFE, which is 32 of the 96 disc screws already in the
servo boxes; horn → HFE takes M3×5 (`B08H2FN2FP`, ordered 2026-08-03).

⚠️ An attempt to measure the remaining gap against the placed servo mesh on
2026-08-07 did **not** produce a trustworthy number — three probes each latched
onto the wrong feature (a pocket rib, then the deepest solid rather than the
arm's inboard face, then a seat plane that is not at x 16.05 in `coax_R.stl`).
The constraint is recorded here on the strength of the physical fit, not a
model measurement. **FIRST-ARTICLE: caliper the arm-face-to-servo-body gap once
the HAA servo is seated**, and put the number in this note.

**cowl → upright ×2 (M2×10 SHCS + M2×4 insert, Ø5.5 c'bore)** — REMOVED
2026-07-10 (backlog #41): `jetson_cowl.scad` retired in place, superseded by
right-angle plug adapters (`BOM.md`). No cowl bolts/inserts to source.

### ⚠️ Open on every screw that threads into a servo disc

`engagement_checks()` compares thread engagement against the **disc thickness**
(2.1 mm wheel, 3.05 mm horn), both taken from `servo.stl` / calipers. **The
TAPPED depth inside those discs is not known.** If a disc's thread is shallower
than the engagement figure, that screw bottoms — and a bottomed screw has no
preload at all, which is the same failure as the M3×22 found on 2026-08-02.

Current engagements against the assumed depths: wheel HFE/KFE **1.56 / 2.1**,
wheel HAA **1.40 / 2.1**, horn HFE **2.20 / 3.05**, horn KFE **2.42 / 3.05**,
horn HAA **2.40 / 3.05**. The horn screws use 72–79 % of the assumed depth.

**FIRST-ARTICLE: measure the real thread depth in one horn disc and one wheel
disc.** It resolves five joints at once, and it is the only number standing
between "measured" and "assumed" in this whole table.

## Purchase summary (chassis/head/electronics)
- **M3 SHCS**: ×4 **NYLON** ~~M3×12~~ **M3×10** (head→bracket, breakaway; 2026-12-25), ×4 M3×12 (riser→flange), **×8 M3×12 (shoulder→trunk, 2026-12-25)**, ×4 **M3×8** (bracket→deck — ⚠ **CORRECTED 2026-08-02, this said M3×16**, contradicting both the row-23 detail above and `neck_bracket.scad` lines 28/61, which say M3×8 with `BASE_T = 4`. 4 mm base + 3.8 mm insert = 7.8 mm of usable depth; an M3×16 bottoms on the 2.3 mm deck floor or splits it), ×2 M3×8 (adapter→crown), ×4 ~~M3×10~~ **M3×8** (ears; 2026-12-25)
- **M3 CSK**: ×4 M3×10 (L2→adapter), ~~×4 M3×14 (shoulder flange feet → trunk floor, CR-8 #2)~~, **×16 M3×5** (horn → HFE, 2026-12-25), ×6 M3×10 (battery pocket → floor, AUD-11 heat-set fix — was ×6 M3×8 + M3 hex nut under AUD-1)
- **M3 nyloc**: ×4 (~~shoulder flange feet, w/ washer~~ shoulder → trunk, lower pair, 2026-12-25). **M3 plain nut**: ~~×4 (upper pair)~~ **×8** (upper pair 4, riser 4; 2026-12-25). ⚠ **The ×4 for bracket→deck was removed 2026-08-02 — obsolete.** The NO-DRILL fix of 2026-07-10 (row 23) replaced drill-at-assembly + nyloc-below with pressed M3×3.8 heat-sets; this line had not followed.
- **M2 SHCS** (corrected 2026-12-25): **×8 M2×8** (deck-tie 4, clamp bar 4), ~~×8~~ **×21 M2×6** (pod 4, SSD1331 4, buck cards 13; 2026-12-25). ~~×4 M2×8 (pod), ×2 M2×8 (OLED bracket foot)~~
- ~~**M2 nut**: ×4 (SSD1331)~~ inserts in `oled_tray` instead
- ⚠️ **INSERT COUNT WAS CHASSIS-ONLY — corrected 2026-08-02.** The line below covered head/ears/riser and omitted every leg and shoulder insert. Counted off the CAD: **coax→block 8** (slim 4.0 OD, see the row above) · **femur→knee_arm 16** · **shoulder deck→plate 16** · **shoulder→trunk 16** · chassis 12 = **~68 M3 total**, against a documented 16.
- ✅ **ORDERED 2026-08-02:** M3 × 4.6 OD × 5.7 (ruthex `B08BCRZZS3`) **×100** · M3 short
  RX-M3Sx4.0 (`B09ZHSGHXD`) ×100 · M2 × 4 (`B088QJG676`) ×70.
- ✅ **ALL FOUR RESOLVED — corrected again 2026-08-24, this line was stale in the OTHER
  direction.** It was fixed on 2026-08-02 from a wrong "ON ORDER" to "NOT ORDERED",
  explicitly to avoid the failure where *"you read 'ordered' and never place it"*. The order
  then went out on **2026-08-03**, the parts arrived, and nobody came back to un-correct it.
  For three weeks the buy list has said you are missing parts you own — which stalls an
  assembly you could already do, and invites a duplicate order. Per `master-bom.md`, which
  carries the part codes and dates:
  - M3 × **4.0 OD × 6.0** slim (HFE block only) — ✅ **RECEIVED 2026-08-08**, uxcell
    `B07R9SP532` ×50. ⬜ still thread-check on first use: 4.0 OD is the standard *M2.5* OD.
  - **M3×16 SHCS** — ✅ **ORDERED 2026-08-03**, iexcell `B089MDDJMZ` ×100 socket cap
    (⚠️ not the flat-head `B0CR6FZBYB`; the block seat is a Ø6.0 flat-bottomed c'bore).
  - **M3×8 SHCS** (knee_arm, 16 needed) — ✅ **COVERED** by the owned kit.
  - **M3×6 SHCS** (shoulder_plate, 16 needed) — ✅ **COVERED**, owned kit has 35.
  The slim insert **did not exist** until #255 merged, which was the same day the order
  went out — so it could not have been on it. The three screw lengths were never placed.
  ⚠️ Two of these gate the next assembly: `coax_R` + `coax_hfe_block` are the next parts
  to print, and that joint needs the slim insert **and** M3×16. Lengths corrected the same
  day after `engagement_checks()` measured the head seat instead of the bbox top — the
  first pass said ×10 and ×8, and both bottom out.
- 🔴 **SUPERSEDED — the M2.5 family does not fit and must not be used.** Received 2026-08-02
  (order 111-2168015-0136233, $37.26): ×100 M2.5×5, ×105 M2.5×6, ×100 M2.5×8, ×100 M2.5×14.
  ✅ **The discs are TAPPED M3 — confirmed on the bench 2026-08-03.** An M3 threads in, and
  the screws the servo ships with are M3 machine screws, which only work in a tapped hole.
  The vendor's *"Self-tapping screws: PA30X5"* therefore belong to some other feature, not
  these discs. Closes the machine-screw-vs-thread-former question (#271, #262).
  💡 **Stock M3×6 is the EXACT length for horn→HAA and horn→KFE (32 of the 96 disc screws)**
  — count the servo bags before ordering. It is **not** usable at horn→HFE: grip there is
  2.8 mm, so a ×6 drives 3.2 mm into a ~3.05 mm disc and bottoms by 0.15. M2.5 was this
  project's own unsourced inference. A 2.5 mm screw in an M3 thread does not engage at all. The
  lengths (5/6/8/14) were right and carry straight over to M3; only the thread was wrong.
  ✅ **RETURNED 2026-08-03** — the whole M2.5 family went back and the $37 is recovered, so there
  is no leftover stock to mistake for build hardware. **Button head is still
  the right head** for the same reason it was before: 1.5 mm tall clears the wheel c'bore's 1.6 mm
  real depth flush, where an SHCS head stands proud. ⚠️ Also outstanding from the same BOM line:
  the servo case-mount self-tappers, now **M2×9 ×40 + M2×13 ×8** (not ×22/×25 — see below).
- **Ruthex inserts**: M3×5.7 ×~~16~~ ~~12~~ 8 (head 4, ~~ears 4, riser flange 4,~~ + spares), M3×3.8 ×~~8~~ 12 (adapter 2, battery pocket 6 — AUD-11 fix, **ears 4**; plus the shoulder decks), M2×4 ×~~14~~ 16 (pod 4, deck-tie 4, clamp bar 4, ~~OLED-bracket-in-pod-deck 2~~ `oled_tray` 4, **buck cards 13 → 29 in all**) — 2026-12-25. Fuse bracket: +4 M3×3.8, +5 M3×8, +1 M3 nut, 1 washer Ø15. Boards: +4 M3×10 CSK, +4 M3 nut
- **E-stop**: HB2-ES544 (Ø22, owned)

## 🔴 CASE SCREWS — M2×22/M2×25 WAS WRONG AND WOULD WRECK SERVOS (measured 2026-08-02)

The stock screw and its column were finally measured. Every number below is off a
real STS3215, not back-solved:

| | measured |
|---|---|
| stock screw | **PA ~2.0 self-tapping**, **PAN head Ø3.2**, **7 mm** under-head |
| pitch | **~1.2 mm** (6 crests over 7 mm) — coarse, plastic-forming |
| **case column depth** | **7.0 mm — BLIND** |

**The column is 7 mm, not the 19.9 mm this document assumed.** That 19.9 was
back-solved from the 22 mm baseline, and the 22 was never derived from anything —
`leg_v6/README.md` has always said *"measure stock length at first article, spec ≈
stock + 3 mm"*, which gives **10 mm**. Circular, and nobody measured until now.

🔴 **An M2×22 drives ~13 mm past the bottom of a blind hole in plastic**, with the
gear train and encoder above it. 4 per servo × 12 servos. Do not fit one.

### Correct lengths — `floor + column`, and they must not bottom

| pair | printed floor | max under-head | use | engagement |
|---|---|---|---|---|
| near — HAA `coax`, KFE `tibia`, HFE-near `femur` | 2.125 | **9.125** | **M2×9** (M2×8 safe fallback) | 6.9 mm (8 → 5.9) |
| far — HFE-far `femur` (LA-6 ramp) | 6.525 | **13.525** | **M2×13** (M2×12 safe fallback) | 6.5 mm (12 → 5.5) |

M2×10 bottoms the near pair by 0.9 mm; M2×14 bottoms the far pair by 0.5 mm.
Bottoming in a blind plastic column means no preload, then a stripped or split boss.

### ⚠️ Buy COUNTERSUNK, not pan like the stock screw

The printed floor has a **cone, Ø4.6 → Ø2.3 over 1.4 mm**, and `README.md` specs these
"countersunk" — the intent was always CSK. A **pan head cannot seat in a cone**: it makes
line contact where the cone equals the head Ø (0.85 mm down for Ø3.2), sits ~0.5 mm
proud, and wedges the ~1.15 mm wall around the hole. **The factory screws cannot be
reused in the printed part.** A 90° CSK head (~Ø3.8) contacts near the cone mouth and
seats slightly recessed — the good case, and no CAD change needed.

### They MOUNT THE BODY — they do not hold the servo case shut

Corrected 2026-08-03 (user, at the bench). The version of this block merged in #264 said the
screw "clamps the case shut AND bolts the servo to the leg". **It does not.** These four are
blind mounting columns in the servo's bottom face; the case is held together by its own
hardware. Two consequences, both in the reassuring direction:

- **There is no "case unclamped" window during assembly.** Pulling all four does not open
  the servo. #264's warning to keep it bottom-face-down and not invert it was wrong —
  disregard it. Nothing about the gear train or encoder is exposed.
- **The load is SHEAR, not tension.** The servo reacts its own output torque against these
  four. `COL_PTS` = (−8.3, ±10.2) and (−32.8, ±10.25), so the centroid radius is
  `√(12.25² + 10.2²) ≈ 15.9 mm`; stall is 19.5 kg·cm = 1.91 N·m, giving
  **F ≈ 1.91 / (4 × 0.0159) ≈ 30 N per screw in shear.** Shear capacity is nearly
  independent of engagement depth past the first few threads.

So 5.5–6.9 mm of engagement against the factory's 7 mm is **not a meaningful reduction for
this joint**, and the kit lengths (M2×8 / M2×12, ≈4.0–4.4 mm of thread) are comfortably
adequate rather than a compromise. These screws are also one of four retention features —
pocket walls at 0.45/side, the platform seat, the bay seat, and the printed tail strap — and
per the connection map their real duty is **positional**: "the 4 screws, ±0.15 → THE servo
locator".

⚠️ `leg_v6_common.scad:23` calls these "CASE-SCREW COLUMNS", which is what invited the wrong
reading. The same comment correctly adds "the REAL mounting". Read it as body-mount.


## Purchase summary (leg_v6 STRUCTURAL screws + ALL heat-set inserts) — ADDED 2026-08-02

The two summaries either side of this one leave a hole. The chassis one is scoped
"(chassis/head/electronics)"; line 38 says leg fasteners are "not re-listed here"; and the leg one
below covers **servo screws only**. So the leg's own structural M3s and — more seriously — **every
heat-set insert in the leg** appeared in no buy list anywhere, while the leg is what prints first.
Counted from the CAD loops, not from a summary.

**Heat-set inserts, whole robot:**

| Insert | Leg | Chassis/head | Total | Buy |
|---|---|---|---|---|
| **M3×5.7** | ~~56~~ **40** (2026-12-25) — `shoulder.scad` ~~16~~ 8/part ×2 (plate bores `sx×PLATE_BX×PLATE_BY`=8; ~~trunk-flange 4, D456 pads 4~~) · `femur.scad` 4/part ×4 (`hx[65,75]×hy[±8]`) · `coax.scad` 2/part ×4 (`BOLT_YS`) | ~~16~~ 4 (head; 2026-12-25) | ~~72~~ ~~56~~ **44** | **100** |
| **M3×3.8** | 8 — shoulder `NECK_HS_XY` 4/part ×2 | 8 — l2_adapter 2, battery pocket 6; **+4 fuse bracket, in the rear shoulder** (2026-12-25) | ~~**16**~~ **20** | **25** |
| **M2×4** | 0 | ~~14~~ 29 | ~~**14**~~ **29** (buck posts 13, 2026-12-25; 70 were bought) | ~~**25**~~ 50 |

A botched press wrecks the insert and sometimes the part, so buy 50-packs; spares are not optional.

**Leg structural M3 (lengths computed 2026-08-02 — no length existed anywhere before):**

| Screw | Qty | Stack |
|---|---|---|
| **M3×8 SHCS** | 16 | `knee_arm`→femur shelf ×16 (4/leg): `ARM_THK` 4.0 − 1.8 c'bore = **2.2 grip** + 5.7 insert = 7.9 → 8. `shoulder_plate`→shoulder deck is **M3×6, not M3×8** — measured off the mesh 2026-08-02, an M3×8 **bottoms by 0.42 mm**. My 7.1 → 8 above was arithmetic on constants; the measurement wins |
| **M3×16 SHCS** | 10 | coax option-C block retention, 2/leg (#226). ⚠️ **This row said M3×22 until 2026-08-02 — that BOTTOMS OUT.** #235 moved `MORT_X0` 43.8 → 46.4 and the insert pocket rides it, so usable span is **16.8 mm, not 19.5**; M3×22 bottoms 5.2 mm early and M3×20 3.2 mm early, in a **blind** pocket. Now gated by `fastener_span_checks()` |

Both are first-article-verifiable: seat a screw and check it neither bottoms nor stands proud.

## Purchase summary (leg_v6 servo screws, MEASURED 2026-07-11 — 12 active servos: 4 HAA + 4 HFE + 4 KFE)
- **M2 self-tap (case-mount), COUNTERSUNK**: ×40 **M2×9** (HAA×16 + KFE×16 + HFE-near×8), ×8 **M2×13** (HFE-far pair only, ramped floor). ⚠️ **This line read M2×22 / M2×25 until 2026-08-02** — the column is **7 mm blind, measured**, not the 19.9 mm assumed, so a ×22 goes 13 mm into the servo. See the CASE SCREWS block above.
- **M3 (horn, driven side)**: ×32 **M3×6** (HAA×16 + KFE×16), ×16 **M3×5 COUNTERSUNK** (HFE, 2026-12-25; ~~button~~). 🔴 **BUTTON HEAD, not socket cap** — there is no counterbore at any horn position, so the whole head height projects off the arm, and at horn → HFE it projects into the HAA servo's own pocket (bench-found 2026-08-07, see the head-protrusion note above)
- **M3 (wheel, idler side, NO center screw)**: ×32 **M3×8** (HFE×16 + KFE×16), ×16 **M3×14** (HAA, long boss reach)
- 🔴 **These two lines read M2.5 until 2026-08-02 (#263).** The FEETECH STS3215 spec gives the
  disc threads as **M3**; the M2.5 figure was this project's own inference, never sourced. Holes
  went 2.9 → **3.4** and the disc-facing head c'bores 5.2 → **6.0** in `leg_v6_common.scad`, and
  `M25_CLEAR` was **deleted** rather than redefined. **Lengths did not change** — grip is set by
  printed geometry, not by thread diameter. ⚠️ **The M2.5 family was already bought and received**
  (order 111-2168015-0136233, $37.26) and is now **scrap for this purpose** — do not re-derive the
  build from it. M3 replacements ordered 2026-08-03.
- Total 144 screws = 12/servo × 12 servos, self-consistent. Stock retention screw (×12, one per horn) is NOT sourced — factory-installed.
- Add ~10% spares per length given self-tap/plastic-thread wear risk (case) and the thin HFE/KFE wheel engagement margin.
