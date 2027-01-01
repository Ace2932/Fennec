# Wiring Diagrams

Power rail map and signal/data wiring for the as-built robot. Refer to BOM v3.4 + `hardware/pcb-mods/README.md` (PCB v6 spec) + `docs/power-budget.md` (current math) for source-of-truth values.

## Power chain (4S LiPo → 4 active rails + 1 reserved)

```
                              ┌─── MRBF-30 terminal fuse (Blue Sea 5191 block, 30A / 58V DC)
                              │
4S LiPo 14.8V (12.8-16.8V) ──┼── MOSFET reverse-polarity protection
   (Ovonic 6000 mAh × 2)     │
                              ├── E-stop NC (Mxuteuk HB2-ES544, 22 mm latching)
                              │        │ kills leg + hip + L2 + arm EN (EN_BUCKS)
                              │        │ Jetson rail stays live for debug
                              │        │ 2nd NC contact block → J21 → SafetyFSM (below)
                              │
                              ├── SW1 master rocker (Blue Sea 8282 Contura, ~18 A,
                              │        front-shoulder panel — VBAT → VBAT_PROTECTED;
                              │        LIT: lamp on the LOAD side, ground via SW2.1)
                              │
                              ├── MOSFET hard-cutoff @ ~12.56V measured (comparator-driven)
                              │        → corrected 2026-09-25 (#432): 12.42 V falling /
                              │          12.70 V rising, expected; 12.56 is the no-hyst midpoint
                              │
                              └─┬─ Pololu D42V110F7  → 7.5V/10A → leg rail
                                │                                 (8× STS3215 19kg femur/tibia)
                                │                                 ★ 4× XT30 star injection
                                │                                 1000 µF / 25V bulk cap at each
                                │                                 2× SMBJ8.5A TVS across injections
                                │
                                ├─ Pololu D42V110F12 → 12V/9A   → hip rail
                                │                                 (4× STS3215 30kg ONLY)
                                │                                 XT30 injection at chassis floor
                                │                                 SMBJ13A TVS across injection
                                │
                                ├─ Pololu D24V22F12  → 12V/2.6A → L2 LiDAR (dedicated)
                                │                                 LC filter on output:
                                │                                 22 µH choke + 470 µF / 25V cap
                                │
                                ├─ Pololu D42V55F12  → 12V/~3A  → Jetson barrel jack (5.5 × 2.5)
                                │
                                ├─ [reserved D42V55F7] → 7.5V → arm rail (Phase 4 unstuffed)
                                │
                                └─ UBEC 5V/5A        → V5_AUX 5V → the ENTIRE safety chain
                                                                  (LM393s + trip VREFs), logic
                                                                  board, OLED/LED, M1 voltmeter,
                                                                  SW1 lamp — see the 🔴 below
```

⚠️ **The tree understates two things.** (1) The E-stop and the hard-cutoff are NOT series
elements in the battery feed — both act by pulling buck **EN** pins low (`EN_BUCKS`/`EN_JET`);
the feed itself is only ever broken by the fuse, Q1 and SW1. (2) **The UBEC is deliberately
NOT killed by either** — it has no EN, so `V5_AUX` stays up through a hardcut, which is what
keeps the comparators latched. The one thing that kills it is SW1 (or the pack). ⚠ superseded by ../../docs/power-chain-fmea.md#pc-07 (not latched: 0.28 V hysteresis only)

### Regen TVS clamps (harness parts — not on either PCB)

E-stop pressed mid-gait disables the bucks (output high-Z, can no longer sink regen to the
battery) while the legs keep coasting and generating — the only sink left is the bulk caps,
and 1 J into ~5000 µF from the 7.5 V leg rail works out to roughly 21 V against 25 V-rated
caps. Normal-operation regen is already safe (the Pololu bucks are synchronous and sink
current back to the battery while enabled); the clamp only matters during the disable/e-stop
window. Order source: `docs/order-list.md:33,58-59,249-256`.

| Injection | TVS part | Qty | Standoff / clamp (datasheet) |
|---|---|---|---|
| V7V5_LEG XT30s (leg rail) | SMBJ8.5A | 2 | 8.5 V standoff, 14.4 V max clamping voltage (`V_C` at rated `I_PPM`) |
| V12_HIP XT30 (hip rail) | SMBJ13A | 1 | 13 V standoff, 21.5 V max clamping voltage |
| V12_L2 XT30 (optional) | SMBJ13A | 1 (optional) | same as above |

These clamps protect the 25 V bulk caps only — they do not protect the STS3215 servos: the
leg-rail STS3215s (7.4 V variant, 19 kg) have an absolute max of 8.4 V (`docs/setup-servos.md:92`,
`BOM.md:64`), and the SMBJ8.5A's 14.4 V max clamping voltage is well above that, so servo
exposure during an e-stop regen event is unquantified and needs a scope capture (same
instrument gap as #244).

Numbers above are from the Vishay `SMBJ5.0A thru SMBJ188A` TransZorb datasheet (doc #88392,
rev 09-Jan-2024), electrical characteristics table: SMBJ8.5A row (V_BR 9.44–10.4 V, V_C
14.4 V), SMBJ13A row (V_BR 14.4–15.9 V, V_C 21.5 V). Both standoff voltages sit above their
rail's nominal voltage (8.5 V > 7.5 V leg rail, 13 V > 12 V hip rail — required so the TVS
doesn't conduct in normal operation), and both clamping voltages land safely under the 25 V
cap rating, which is the point of installing them.

**Install (per injection pigtail, unidirectional, all parts):** solder across the XT30
pigtail on the **servo side** of the connector (downstream of the injection point, closest to
what's generating), **cathode (banded end) to +, anode to GND**. Heat-shrink over the joint —
same idiom as every other XT/fuse joint (`docs/master-bom.md` harness-consumables table).

## Safety chain trip points (highest pack voltage first)

| Trip | Pack V | Cell V | Action |
|------|--------|--------|--------|
| 1 | 13.2 V | 3.30 V/cell | 608AC charger LVC alarm (user-facing beep) |
| 2 | ~~13.0 V~~ ~~**13.03 V measured-parts**~~ **12.96 V falling / 13.06 V rising (expected, #432)** | ~~3.26~~ 3.24 V/cell falling | LM393 comparator → Teensy GPIO **pin 4** → `/battery_low` Bool → Jetson `systemctl poweroff` (clean SD unmount). ~30-60 s window. |
| 3 | ~~12.4 V~~ ~~**12.56 V measured-parts**~~ **12.42 V falling / 12.70 V rising (expected, #432)** | ~~3.14~~ 3.10 V/cell falling | Second LM393 stage → **BSS138 (Q2) pulls EN_BUCKS low → all bucks off** (leg/hip/L2/arm); Q4 also kills Jetson EN. Autonomous backstop. (Q1 IRLB3034 = reverse-polarity protection, separate — does NOT break the battery feed.) |
| — | — | — | E-stop (manual, SW2 NC) — pulls EN_BUCKS low via Q3 → kills leg + hip + L2 + **arm** buck EN. Jetson stays alive. **Needs `V5_AUX` up** (#430 — see below). |
| — | — | — | E-stop (manual, J21 2nd NC) — same button press, tells software: contact opens → Teensy pin 5 reads HIGH (fail-safe) → `SafetyFSM` latches e-stop state, which is what preflight's estop check reads. Does not itself de-energize anything. |

⚠️ **The HB2-ES544 needs TWO separate NC contact blocks** — one per path above. SW2 is the
hardware kill (button → Q3 → EN_BUCKS, de-energizes the bucks ~~regardless of firmware~~ **→ corrected
2026-09-25, #430: independent of firmware, but only while `V5_AUX` is up.** Pressing SW2 lets
`R13` 10k pull Q3's gate up to `V5_AUX`, and R13 is the only pull-up on that gate (board file).
With the UBEC dead or unplugged, Q3 stays off and the bucks keep running with the button
pressed. Bench step: the E-stop section of "As-built switch wiring" below, and
`docs/pre-power-on-validation.md` §3 step 5. v7 fix in `hardware/pcb-mods/BUILD_PLAN.md` §8); J21 is
the software sense (button → Teensy → `SafetyFSM`, no power path). They are electrically
independent so either one failing doesn't silently take out the other, but that also means
both must be wired and both must change state on the same press — see harness row below and
the continuity check in `docs/pre-power-on-validation.md`.

⚠️ **Rows 2–3 carry the MEASURED-parts predictions (2026-08-08): 13.03 / 12.56 V** — the
fitted divider is 0.1794 (R2 99.7k / R3 21.8k) against the UBEC's measured 4.98 V.
`pre-power-on-validation.md` §2 states it outright: *expect 13.03 / 12.56, NOT 13.0 / 12.4* —
metering against the old nominals at bring-up would flag a correct board. The nominals are
struck, not deleted, per house style.
**→ corrected 2026-09-25, #432:** 13.03 / 12.56 is the no-hysteresis midpoint. In normal running
both comparator outputs are LOW, so `R15` 1M and `R14` 470k pull the references down. The trips
a discharging pack actually crosses are **12.96 V (`BATT_LOW`) and 12.42 V (`HARDCUT`)**. They
release on the way back up at **13.06 / 12.70 V**. All four are expected values, pending the
two-direction sweep in `pre-power-on-validation.md` §2, where the arithmetic is.

### 🔴 The whole low-voltage cutoff dies with `V5_AUX` — and that is what the buzzer is for

Every element of the table above is powered from **`V5_AUX`, the 5 V UBEC**. If it fails:

- both LM393 comparators are unpowered,
- the pull-ups on `BATT_LOW` / `HARDCUT` go with it, and
- **both references disappear** — `VREF_G` and `VREF_H` are divided down *from `V5_AUX`*
  (`R4` 11.3k / `R6` 12.1k), so there is nothing left to compare against.

Result: **no 13.0 V warning, no 12.4 V hard cut, and the pack over-discharges with nothing
in the robot able to stop it.** Single point of failure for the entire electrical
protection chain, and it fails silently — a dead UBEC looks like "the aux rail is down",
not like "the battery is now unprotected".

**The mitigation already exists and is already owned:** the FLY-RC balance-plug buzzer
(3.3 V/cell, `master-bom.md`). It is powered from the balance leads, so it is genuinely
independent of `V5_AUX`, the board, and the firmware.

⚠️ **Keep it plugged in whenever the pack is in the robot.** `order-list.md:222` calls it
"an independent last line" without saying what it is independent *of* — this is what.
Treating it as optional belt-and-braces removes the only remaining protection in exactly
the failure case it exists for.

*Source: 2026-06-17 safety-chain circuit-logic review. The review lived on branch
`docs/status-b1-done` and never reached main; recovered 2026-08-15.*

## Feetech TTL bus (single-ended half-duplex, 1 Mbps default)

```
Teensy 4.1                    SN74LVC125A (quad tri-state buffer)         Bus pad
  Serial1 TX (pin 1) ─────────► gate1 input                           ┐
  Serial1 RX (pin 0) ◄───────── gate2 output                          │
  OE̅_TX (pin 2, active-LOW) ──► gate1 enable (LOW = drive TX → bus)    │
  OE̅_RX (pin 3, active-LOW) ──► gate2 enable (LOW = listen bus → RX)   ▼
                                                       12× STS3215 daisy chain
                                                       PER-LEG SEQ (ID = chain order):
                                                       FL 1-3 · FR 4-6 · RL 7-9 · RR 10-12
                                                       leg = haa,hfe,kfe — haa(1,4,7,10)=12V,
                                                       hfe/kfe=7.5V (see joint_id_map.yaml)
                                                       IDs 13-18 reserved (Phase 4 arm)

JP_BUS_MASTER — ~~solder bridge~~ a 3-pin header + SPC02SYAN shorting shunt
(the "solder bridge" wording predates the fitted part):
  2–3 = B (Teensy → SN74LVC125A → bus) — **FITTED and verified 2026-08-09**
  1–2 = A (FE-URT-1 → bus, for ID assignment + bench debug)
```
> Source of truth for these pins = `firmware/teensy/firmware/src/main.cpp` (Serial1 0/1, OE̅ 2/3) + the `nova_pcb_v6_logic` netlist.

**Bus integrity footprints on PCB v6 (populate per measured error rate):**
- Series R (22 Ω, R1 0603) + ferrite (FB1) at SN74LVC125A output — slope rate-limiting / EMI
- Ferrite bead at each servo entry — common-mode noise rejection
- Star-ground reference — **implemented by the solid GND.Cu inner plane** (single low-Z return; the plane supersedes a literal star for this single-ended TTL bus — no separate star wiring at FE-URT-1)
- **NOT** 120 Ω differential termination — Feetech bus is single-ended TTL, not RS-485

**Cable plan:** Feetech daisy-chain cables (ordered), one ferrite bead per servo entry (footprint on PCB), GND-plane reference (the GND.Cu plane is the single low-Z return — see above). If errors persist after populating: drop baud 1M → 500k → 250k.

**⚠️ DUAL-VOLTAGE BUS — VCC-isolated boundary links (FRY-CRITICAL, added 2026-06-22):**
ONE shared signal, TWO power voltages. Under the per-leg-sequential ID map, **each haa (hip) = 12V (IDs 1,4,7,10); each hfe/kfe = 7.5V**. The chain runs haa→hfe→kfe per leg, so 12V↔7.5V transitions occur BOTH within a leg (haa→hfe) AND between legs (kfe→next leg's haa). A stock 3-wire Feetech cable carries GND+VCC+Signal — daisy a 12V servo straight to a 7.5V servo and the VCC wire bridges 12V↔7.5V → short / fried servo.

Required harness:
- **Power injected per voltage segment:** 12V to hips (V12_HIP), 7.5V to femur/tibia (V7V5_LEG star injection). Every servo's VCC pin must see its correct rail.
- **At every 12V↔7.5V transition** — haa→hfe WITHIN each leg (×4) AND kfe→next-haa BETWEEN legs (×3) = **7 boundaries** (the earlier "4 hip→femur" undercounted the 3 between-leg ones): use a **SIGNAL+GND-only link (VCC pin pulled/cut)**. Simplest + safest: make **ALL inter-servo cables signal+GND-only** and inject each servo's VCC locally from its rail — then there's no boundary to miscount. NO stock 3-wire cable across a voltage boundary.
- **Meter-verify every servo VCC = its correct rail (7.5 vs 12V) BEFORE the chain sees power.** #1 fry path on the build (pre-power-on §1c).

**Per-link build recipe (how a servo gets power when no cable carries VCC servo-to-servo):**
The STS3215's two 3-pin ports are internally paralleled (all 3 pins bussed straight through), and
the servo doesn't know where each wire came from — power and signal merge **in the connector**, not
on the servo. Each servo-side plug is assembled from three sources:

| pin | comes from |
|---|---|
| VCC | spur off the servo's **local XT30 injection** — 7.5V (J3–J6) for hfe/kfe, 12V (J7) for haa |
| GND | common star ground — **AND kept continuous through every daisy link** (it's both power return and the data line's signal reference; GND following the signal wire = less noise) |
| Data | daisy chain from the previous servo (chain entry = J8 pin 3) |

Steps per link: stock Feetech 3-wire cable → **pull the VCC pin from the upstream end** → crimp the
XT30-fed VCC branch into the servo-side housing. Result: signal path unbroken J8→servo1→…→servo12,
power a star from the XT30s, and a 12V↔7.5V boundary is physically impossible to miscount.

⚠️ **Each local XT30 injection carries a TVS clamp** (SMBJ8.5A on the 7.5V/leg injections,
SMBJ13A on the 12V/hip injection) — soldered across the pigtail on the servo side, cathode
(band) to +, heat-shrunk. See "Regen TVS clamps" above for parts, install, and why. Do this
before crimping the VCC branch into the servo-side housing, not after.

**Connector housings — don't mix:** servo ports are **Molex 5264-style 2.54mm** (Feetech standard);
**JST-XH is the board side only** (J8 pigtail). Don't crimp XH housings for servo ends. Chain entry
from J8 uses **GND + Signal only** — J8's VCC pin (V7V5_LEG) feeds nothing under this plan.

Cables still needed: **extension daisy cables for long leg runs** (~~the ⬜ master-bom item never received~~ **re-ordered 2026-07-11, 2× waveshare 5264 kits, arr ~Jul 13 — confirm in hand at the bench**, `master-bom.md` #55) + the **VCC-isolated boundary jumpers** (make by pulling the VCC pin from a stock cable).

**Cable length:** ~2 m total harness. Community reports 12 m / 8 axes workable, so 2 m / 12 nodes is well within margin.

## INA226 telemetry topology

```
Teensy 4.1                          I²C bus (separate from Arduino Nano aux bus)
  SDA (pin 18) ──┬────────────────┬────────────────┬────────────────┐
  SCL (pin 19) ──┤                │                │                │
                 ▼                ▼                ▼                ▼
            INA226 0x40       INA226 0x41       INA226 0x44       INA226 0x45
            leg 7.5V          hip 12V           Jetson 12V        L2 12V
            shunt: 2 mΩ       shunt: 2 mΩ       shunt: 2 mΩ       shunt: 2 mΩ
            GODIY 20A R002 modules (all 4) — firmware setMaxCurrentShunt(20, 0.002)

  → /power_rails Float32MultiArray @ 10 Hz — **12 floats** (9 was stale; #349):
                                             [leg_v, leg_a, leg_w,
                                              hip_v, hip_a, hip_w,
                                              jetson_v, jetson_a, jetson_w,
                                              l2_v, l2_a, l2_w]
```

**Current-sense wiring (CRITICAL — PCB carries NO shunt; R13/R14 deleted):** the INA226 reads current only if the rail flows through its onboard 2 mΩ shunt (IN+→IN−). The board exposes just I²C+power; IN+/IN− are the module's **screw terminals** → wire **inline in the harness**: rail source → IN+ → shunt → IN− → load. ⚠ superseded by ../../docs/power-chain-fmea.md (R13/R14 designators were reused: R13 = e-stop pull-up, R14 = hardcut hysteresis — both live)
- **Hip (0x41 @ J7) / Jetson (0x44 @ J12) / L2 (0x45 @ J13):** single XT30 injection → insert the module there → full rail current. ✓
- **Leg (0x40):** rail stars into **4× XT30 (J3–J6) on the PCB** → no single point carries total leg current. **DECISION 2026-06-26: DEFERRED (not needed for v1).** ⚠️ Leg INA reads **nothing** unless IN−/VBUS is **tapped to the leg rail** at assembly (board wires only I²C+power; IN± = module screw terminals, VBUS tied to IN−): **tap IN− → `leg_v` valid, `leg_a` invalid** (no inline shunt) = voltage-only; **leave IN− unwired → BOTH `leg_v` and `leg_a` invalid** (not just current). Total leg current has no clean inline point (4× XT30 star) regardless. Leg stall/over-current is covered by **per-servo STS3215 load** (`effort[]` on the bus); hip/Jetson INA cover rail current. Adding total-leg sense (RAW/clean split + sense-loop connector at U1 VOUT) is a **v7-rev** item only if board-level total-leg-power logging is ever wanted — see scope in chat 2026-06-26.

**4th INA (0x45):** v1 → **L2 rail** (matches firmware `INA226_ADDR_L2`; enable `-D NOVA_INA226_L2`). L2 monitoring is *optional* (low-power dedicated rail, alive from its data stream) but you have the module → use it. **Arm rail (Phase-4)** is margin-thin (0.83× peak) → it wants its own INA: add a **5th off-board module at 0x46** when the arm goes in (no board change — taps the same I²C bus). The board's `U12 = arm` label is Phase-4-aspirational; for v1 wire U12's shunt into the **L2** rail.

I²C pull-ups: **4.7 kΩ** to 3.3 V on SDA + SCL (R11/R12 on the power board, near the INA226s).

## Arduino Nano peripheral map (reduced per BOM v3.5 cut)

No I²C aux bus anymore. PIR / ultrasonic / DFPlayer / MPU-6050 dropped
because D456 + L2 perception stack covers their roles. Nano's only job
is to drive the OLED + LED strip from data received over USB-serial from
the Jetson.

```
Jetson ──USB-serial (115200)──► Arduino Nano
                                  │
                                  ├──SPI──► SSD1331 96×64 OLED
                                  │         (MOSI D11, SCK D13, CS D10,
                                  │          DC D9, RST D8)
                                  │
                                  └──GPIO──► WS2812B RGB LED strip
                                            (data D6, 800 kHz)
```

Power: 5 V from UBEC rail. ~0.3 A combined (OLED + 4 LEDs at moderate
brightness).

## USB topology (Jetson Orin Nano Super, P3766)

| Port | Cable | Device | Notes |
|------|-------|--------|-------|
| USB 3.1 (blue, USB-A) | USB 3.1 shielded | Intel RealSense D456 | Color + Depth + IMU (~2-3 W streaming) |
| USB-A | USB-A → micro-USB | Teensy 4.1 | micro-ROS over USB-CDC, agent at `/dev/ttyACM0` |
| USB-A | USB-A → USB-mini | FE-URT-1 | Bench-only (Pattern A fallback for ID setup) |
| USB-C UFP | (optional) | Mac host | Serial console + l4tbr0 USB-C bridge (warning: hijacks default route — see `docs/setup-network.md` Gotcha 2) |

## Ethernet topology

Point-to-point, no switch on the robot (decision 2026-08-14):

```
Unitree L2 LiDAR
  IP: 192.168.1.62  ──Cat 6 (direct)───  Jetson Orin Nano enP8p1s0
  UDP target: 6101                       192.168.1.2/24 (static via nmcli
                                          connection nova-lan)
```

Cable: Cable Matters 10 Gbps snagless Cat 6 (1 ft) × 1, on-robot.

The 5-port unmanaged gigabit switch (TP-Link LS105G or NETGEAR GS305) is
**bench-only** — not mounted on the robot. It stays around so a dev laptop can
join the LAN on the bench when wanted. On-robot dev access is Jetson's
built-in WiFi.

## Wire gauge convention

| Wire | Gauge | Use |
|------|-------|-----|
| 18 AWG silicone | 18 AWG | Servo power (7.5 V + 12 V rails), battery feed to bucks — per-station U1–U5 landings only (each ≤ ~6 A input) |
| 12 AWG silicone | 12 AWG | Pack pigtail → MRBF-30 (Blue Sea 5191 block) → J1 XT60 — the summed ~14-15 A sustained / 25-30 A transient path the 30 A fuse protects; 5/16" (M8) 12-10 AWG ring lugs at the 5191 stud (`docs/master-bom.md:228,231`) |
| 22 AWG hookup | 22 AWG | Signal-level (INA226 I²C, comparator outputs, E-stop pairs (incl. J21 GPIO sense), buck EN, SW1 lamp ground, RGB LED data) |
| Feetech TTL daisy-chain | 28 AWG (vendor) | Servo bus signal + power passthrough **within one voltage segment only** (see dual-voltage note — no power across 12V↔7.5V boundary) |

## Color code

- **Red:** +V (positive supply, all voltages) — and where BOTH legs of a switch are
  positive, red goes to the leg that is **always hot** (see White)
- **White:** the SWITCHED positive leg when its partner is always-hot — as built on
  `SW1` (white = load/`VBAT_PROTECTED`, red = supply/`VBAT`). The colour exists so the
  always-live conductor is unambiguous with the switch off
- **Black:** GND (common)
- **Yellow:** signal (logic-level, GPIO)
- **Green:** I²C SDA / SCL (preserve white-on-green if available)
- **Blue:** UART data
- **Orange:** safety (E-stop, comparator output)

## Header wiring — insulation and clearance at `M1` / `J2`

Added 2026-08-13, after the flying leads on both headers were soldered. Nothing in
this repo covered it: the section below is mechanical *routing*, and `BUILD_PLAN.md`
covers what to solder, not what the wire does after the joint cools.

`M1` (pack-voltage tap) and `J2` (UBEC aux tap) are the only 2.54 mm headers carrying
**raw pack voltage next to GND**. Pad nets read out of
`../pcb-mods/nova_pcb_v6_power_v2/nova_pcb_v6_power_v2.kicad_pcb`:

| pair | gap | if they touch |
|---|---|---|
| `M1`.1 `VBAT_PROTECTED` ↔ `M1`.2 `GND` | **2.54 mm** | dead short across the pack |
| `J2`.1 `VBAT_PROTECTED` ↔ `J2`.2 `GND` | **2.54 mm** | dead short across the pack |
| `J2`.2 `GND` ↔ `J2`.3 `V5_AUX` | **2.54 mm** | shorts the UBEC output |
| **`J2`.1 `VBAT_PROTECTED` ↔ `J2`.3 `V5_AUX`** | **5.08 mm** | **16.8 V onto the 5 V rail** |

**The last one is the expensive one, and it is not obvious from the board.** `V5_AUX`
is the *only* supply for every active part on the logic board — traced from
`nova_pcb_v6_logic.kicad_pcb`:

| pad | part | why 16.8 V kills it |
|---|---|---|
| `U6`.1 | **Teensy 4.1 VIN** | 5.5 V absolute max. It is the Teensy's only 5 V input, and its regulated `T3V3` is what sources `+3V3` for `U7` — which is also why `BUILD_PLAN.md` §7 says cut the `VUSB`↔`VIN` pad before seating it |
| `U12`.27 | **Nano 5V pin** | bypasses the Nano's regulator and lands on the ATmega VCC directly. Confirmed by the netlist: pad 30 is `unconnected-(U12-VIN-Pad30)`, so the board feeds 5V, not VIN |
| `J10`.2 | SSD1331 OLED | 5 V module |
| `J11`.1 | WS2812B strip | 5 V module |

One contact kills all four at once, and nothing announces it until power-up.

A short across the pack clears through the off-board MRBF-30, but that is hundreds of
amps for the milliseconds before it opens, through 22 AWG, with `Q1` carrying the fault.

⚠️ `J2` is also the most crowded joint on the board — **four wires into three holes**,
because the SoloGood UBEC has separate input and output grounds that common at `J2`.2.
See `../../docs/order-list.md` §"Wiring to `J2`".

Note `SW1` sits between `VBAT` and `VBAT_PROTECTED`, so all of this is dead with the
rocker off. That is not a mitigation — the exposure is every minute the robot runs.

### Insulation doctrine

1. **Heatshrink is primary.** Ginsco assortment, `../../docs/master-bom.md:232`, which
   already specs it for "every XT / TVS / fuse joint" — this is that class of joint.
   Slide the sleeve on **before** soldering, park it up the wire, solder, trim flush,
   then bring it down over the joint. Doing it after means you cannot get a sleeve on
   without desoldering.
2. **Kapton is for zones a sleeve cannot reach**, not for whole joints. Its silicone
   adhesive lifts off round surfaces under vibration and thermal cycling, it gives no
   strain relief, and a lifted edge re-exposes the joint silently. As a patch on an
   already-soldered joint, or laid flat over the top of a header as a barrier against
   something landing on it from above, it is the right tool.
3. **On a 3-way header, wrap the MIDDLE pin.** One wrap on `J2`.2 blocks both `1↔2`
   and `2↔3`, and leaves only the widest pair (`1↔3`, 5.08 mm) with a wrapped conductor
   physically between them. Cheapest coverage per wrap. Done on the build board
   2026-08-13.
4. **Exposed conductor between the shrink and the joint is an electrical non-issue and
   a mechanical one.** Air breaks down near 3 kV/mm, so 2.54 mm against 16.8 V has
   about five orders of margin — nothing jumps that gap. But shrink that stops short
   leaves the bare zone at the **pin base**, which is exactly where the two conductors
   are closest; further up the wires diverge. Close it with Kapton if it is more than a
   millimetre or so.
5. **Dress both harnesses outward in −y at the joint** — see the clearance note below.

### The logic board overhangs both headers

Both boards share one coordinate frame (`H1`–`H4` at x 103/177, y 63/129 on each), and
the logic board's outline overhangs its own mounting holes by **6.00 mm** in −y — its
Edge.Cuts run y 57.00–135.00 against holes at 63/129. So **the logic board's near edge
lands at y = 57.00**, and that edge crosses between pin 1 and pin 2 of both headers:

| pad | y | vs the logic-board edge |
|---|---|---|
| `M1`.1 | 55.00 | 2.00 mm clear |
| `M1`.2 | 57.54 | **0.54 mm under** |
| `J2`.1 | 56.00 | 1.00 mm clear |
| `J2`.2 | 58.54 | **1.54 mm under** |
| `J2`.3 | 61.08 | **4.08 mm under** |

Consequences:

- **Route the bundles away in −y.** Pin 1 of each is already outside the footprint, so
  bending outward at the joint is the natural direction and keeps nothing standing up
  under the overhang.
- **Height is not the constraint** — M3×20 standoffs give a 20 mm gap, and a soldered
  joint with shrink lying flat is ~1.4 mm. A 2.54 mm connector housing would sit
  ~6–8 mm up *plus* bend radius for a 20 AWG lead, and cramped bends side-load a
  friction-fit housing off its pins. Soldered and dressed flat is the better fit here.
- **Access closes when the mezzanine does.** Neither joint is reachable with the logic
  board mounted. Everything that needs to touch them — the check below,
  `../../docs/pre-power-on-validation.md` — happens at stage 9, before stage 10 fits the
  modules.

### The short check, and why it gets harder later

Board-only path from `VBAT_PROTECTED` to `GND` before stage 9 is `R2` → `VSENSE` → `R3`.
From the parts as measured 2026-08-02 (99.7k + 21.8k) that is **≈121.5k**, at both
`M1`.1↔`M1`.2 and `J2`.1↔`J2`.2. Nothing else bridges those nets yet — `C8`/`C9`, `Q1`,
the bucks and the XT30s are all stage 8–9.

**Take this reading before stage 9.** Once ~5470 µF lands on the rail, every measurement
on that net behaves like the one that already misled this build once: `J2`.1↔`J2`.3 read
as a dead short and was an uncharged cap.

With the UBEC and the voltmeter still attached you will not see a clean 121.5k — both
modules parallel their own input impedance across it. **Chase the shape, not the number:**

- Near-zero, *instantly*, same value in **both probe polarities**, and it stays there →
  a real short. A real short is boring.
- Starts low and climbs, or settles up in the tens or hundreds of k → that is the
  modules and their input caps, not a fault.

### 🔴 IT HAPPENED — `M1` shorted `VBAT_PROTECTED` to GND, 2026-08-14

Everything above was written as a *predicted* hazard on 2026-08-13. It materialised the
next day, on `M1`, at exactly the pair and the spacing this section names. Recording the
signature so the next occurrence is a number to match rather than a hunt.

**The tell was not on the shorted net.** It surfaced while checking `Q1`:

    BATT_NEG ↔ GND    measured 109.6k, symmetric in both probe polarities

`R_gs1` (100k) + `R17` (10k) = 110k, and those are the only resistive path from
`BATT_NEG` to the `VBAT_PROTECTED` node. Reading 109.6k means the rail on the far side of
`R17` was sitting at ~0 Ω to GND. It should have read **121.5k + 110k ≈ 232k**. A rail
short showed up as a *plausible-looking* two-resistor reading somewhere else entirely.

**Confirmed by removal**, which is the only proof that settles it: `M1` snapped off during
probing, and `VBAT_PROTECTED`↔GND went straight back to a slow climb settling on
**~121.5k** — `R2` + `R3`, exactly the fixed divider, with no short and the trip divider
intact.

**Cause: `M1` was the one header that never got insulated.** `J2`'s middle pin had been
Kapton-wrapped the day before (one wrap covering `1↔2` and `2↔3`, per the doctrine above);
`M1` had the same 1.4 mm of exposed conductor at the pin base and got nothing. The
mitigation was applied to one of the two headers this section names and not the other, and
the uninsulated one is the one that shorted. Same shape as
[[fixed-the-instance-not-the-convention]], in solder.

**Three false leads, all of which cost time — expect them:**

1. **`0.L` at `M1`.1↔`M1`.2 read as an open circuit.** It was the probe sitting on
   heatshrink. An insulated joint reads OL every time; probe bare metal or a screw
   terminal (`SW1`.2 is the easiest on this board).
2. **Inferring the rail through `R_gs1`+`R17` has ~1 kΩ of resolution.** "≈0 Ω" could not
   distinguish a solder bridge (<1 Ω) from an active module's front end (hundreds of Ω).
   Measure the pair *directly* — 0.1 Ω resolution instead of arithmetic on two 100k-class
   parts.
3. **Visual inspection found nothing.** It never does at this spacing; the metal that
   matters is at the pin base under the sleeve. The meter found it, the eye did not.

**And the reason the deadline in this section is real:** this was caught with the rail
still simple. One stage later, ~5470 µF of electrolytic would have made the same 0.2 Ω
indistinguishable from a charging cap — and a 4S pack into a shorted `VBAT_PROTECTED`
dumps through the MRBF-30, `Q1` and the plane.

## As-built switch wiring (2026-08-16) — SW1 done and proven, e-stop landed, checks OWED

### SW1 — Blue Sea 8282 Contura (LIT — three wires, poles NOT interchangeable)

The rocker has **3 spades**; the third is the lamp (reads **1.9 V** in diode mode). With
the rocker OFF the LED path runs to the **load** pole → the lamp is internally tied to
the LOAD terminal. **Swap supply/load and the lamp ties to `VBAT` upstream of the
switch — lit whenever the pack is in, switch off included** (parasitic drain, lying
indicator). Identify spades by meter, not moulded numbers: the pair that goes OL → 0 Ω
across the throw is supply+load; the survivor is the lamp.

| wire | spade | lands at | net |
|---|---|---|---|
| **red** 18 AWG | supply (no LED path) | `SW1`.1 | `VBAT` — **always hot** |
| **white** 18 AWG | load (LED pole) | `SW1`.2 | `VBAT_PROTECTED` |
| **black** 22 AWG | lamp | **`SW2`.1** | `GND` (~20 mA) |

⬜ verify: the lamp is fed from `VBAT_PROTECTED` (up to 16.8 V at full charge) — the Blue Sea
8282's lamp rating vs that must be confirmed from the primary datasheet (secondary listings
say 12 V/24 V dual-rated, primary site was unreachable).

⛔ Lamp ground is **NOT** `J2`.2/`M1`.2 (the clearance-hazard headers above — where the
M1 short actually happened) and **NOT** `J1`.1 (`BATT_NEG`, routes lamp current around Q1).

✅ **Supply + load VERIFIED 2026-08-16**: `J1`.2 ↔ a `VBAT_PROTECTED` pad across the
throw — OFF = OL, ON = ~0 Ω. One probe pair crosses both ferrules, both spade joints
and the contacts.

**Ferrules on every screw-terminal end** (crimps owned): 18 AWG → 0.75/1.0 mm²,
22 AWG → 0.34/0.5 mm². Never solder AND ferrule; spade ends still solder. `SW2`.1
carries **two** conductors (orange e-stop return + black lamp ground) → twin ferrule,
or twist both under one 0.75 mm². A stray strand at `SW1` bypasses the master switch
silently; at `SW2` it holds the e-stop in RUN forever — that is why these blocks
get ferrules.

### E-stop — Mxuteuk HB2-ES544, TWO INDEPENDENT NC paths, 4× 22 AWG × 250 mm

Block A → power `SW2` (`GND`/`EN_SW` — the hardware kill, works with firmware dead
**but not with `V5_AUX` dead**, #430).
Block B → logic `J21` (pin 1 → Teensy pin 5 sense, pin 2 → GND). **Never series or
parallel the blocks.** NC identified per block (released ~0 Ω / latched OL) — "2NC"
parts ship with mixed blocks, check both. `SW2` is a dry contact: either orange on
either pad, **but both must come from the SAME block** — one-from-each looks identical
and voids the independence. `J21`: soldered direct to the pins, individual heat-shrink
(same call as `J2`/`M1`); the 250 mm slack is what lets the logic board lift off its
standoffs without unplugging.

### ⏳ The verify table — SPECIFIED, NOT YET RUN as of 2026-08-28

| probe | released | latched |
|---|---|---|
| `SW2`.2 ↔ `J20`.3 (GND) | **~0 Ω** | **~12.9 k** |
| `J21`.1 ↔ `J21`.2 | **~0 Ω** | **OL** |
| `SW2` pair ↔ `J21` pair | **OL** | **OL** |

12.9 k is computed with its own cross-check: R13 10k + the 2.9 k `V5_AUX`↔GND leg
(same probe read 19.83 k at stage 2, pre-UBEC = 10 + 9.83; the UBEC dropped the leg to
2.9). 19.8 k now = the UBEC has come off; 10 k flat = the ground leg is not landing.
The 0 Ω ↔ 12.9 k swing IS the e-stop function test. Row 3 is the one that catches
crossed blocks — the failure rows 1–2 cannot see. Also owed: the lamp-ground run
itself, the powered lamp check (pack in, SW1 OFF → **dark**; lit = red/white swapped),
the diode-mode orientation on the lamp spade (cathode-vs-anode — wrong guess = dark
lamp, harmless), and a TPU `cable_clip` anchor within ~50 mm of the board on each
bundle.

**Powered torque-cut test. Owed. Run it TWICE (#430, added 2026-09-25).** The table above is
unpowered continuity. The real test is powered, per `docs/pre-power-on-validation.md` §3 step 5:
bucks running, press → the `EN_BUCKS` rails (`U1`–`U3`) die and the Jetson rail stays up.
Then **repeat the E-stop torque-cut test with the UBEC output disconnected** (nothing driving
`V5_AUX`). "Block A works with firmware dead" (above) is true only while `V5_AUX` is up.
`R13` 10k to `V5_AUX` is Q3's only gate pull-up, so with the UBEC down **expect the bucks to
keep running with the button pressed**. That is the known #430 defect; record the result.
`HARDCUT`'s pull-up (`R9`) is on `V5_AUX` too, so the low-voltage cut is also gone in that state.

## Strain relief + routing notes

- Feetech daisy chain follows the opposite chassis edge from the high-current servo power (reduces capacitive coupling)
- **L2/D456 cable path** (current, post-2026-07-07 head re-architecture +
  AUD-12 — supersedes the old mast-bore/riser-deck-slot route). **L2,
  corrected 2026-12-25**: its cable leaves the REAR rim of the L2 base, at trunk
  (97, +12), and drops through the open notch in the head's rear shelf, behind
  the neck bracket, into the front shoulder's centre notch. Mount the L2 with
  the cable slot to the rear, +y. ~~L2 pigtail enters `head.scad`'s crown bore
  (Ø13×11, x126.5 ±6.5/±5.5)~~: `l2_adapter` covers that bore. D456's USB-C
  uses the crown bore below z106 — rerouted down the column front through
  the face-plate window (AUD-12 fix: a separate channel there would have
  hollowed the head-mount boss's own heat-set inserts). It then drops
  through `neck_bracket.scad`'s cable slot (18×14, at the deck top) into
  this shoulder's **deck lightening window**, through the shoulder C-box,
  ~~out the Ø12 shoulder flange grommet, into the trunk~~ **over the top of the
  shoulder flange (z57.55) and through the riser's front window
  (`CABLE_WIN`, 20 wide)** (2026-12-25: an RJ45 plug, 11.7 × 8, does not fit a
  Ø12 hole). Lay both cables over the flange, then lower the riser. Zip-tie
  them in the C-box.
- Servo wire entry at each leg gets a TPU strain relief (same source)
- **Jetson −Y bundle** (DC barrel + RJ45 + USB-C right-angle adapters,
  backlog #41): sleeve the 3-cable run in spiral wrap (BOM §9) before
  dropping it through the riser's −Y bays. **REWRITTEN 2026-12-25**: the riser has
  3 bays (`CASE_BAYS`, 18 mm wide, open to the outside down to z52). Order:
  riser on the bench, lay each cable into a bay from the side, plugs up →
  lower the cradle over them (they pass inboard of its −y rail, 5 mm of room,
  so cable Ø ≤ 4.8) → 4 cradle ties from below → case in, plug in → clamp bars
  → zip-tie each cable to a bay rib. ~~Seat the TPU~~ (old text, superseded:)
  `case_slot_grommet` (`../cad/chassis/case_slot_grommet.scad`) on the
  slot's cable-bearing edge, then zip-anchor the bundle to the
  grommet's strain-relief tab right where it enters the bay — so plug
  tension at the Jetson ports is relieved by the zip tie + grommet, not
  carried by the port connectors themselves. **No longer blocked** — the
  `riser_bay.scad` CASE_SLOT cut was fixed 2026-07-10 (slot widened
  4.5 → 9 mm at y −49..−40, and `rounded_slot` r dropped 4 → 2.0, which was
  over half the old short span and had blown the cut out past the deck's
  own −Y edge). The chassis gate now clears the grommet against the cradle,
  both clamp bars and the case envelope at 0 pts.
  Still verify at assembly rather than on paper, for a reason the fix does
  not address: **retention is the zip-tie tab, not the edge clip.** The
  gate's 12% edge-clip figure is an inverted proxy (most of the liner's
  volume is cable channel and bay air by design), so it says nothing about
  grip. Check bundle fit and the drop-to-boards run with real cables.
- Battery leads: 18 AWG silicone, exit the pack's REAR face behind the
  trunk end, rise through the shoulder-flange bottom notch (y ±10 →
  z 12 — **TRUNK frame**: x fore-aft, y lateral, z up from trunk floor
  bottom, per `chassis/trunk.scad` / `chassis/riser_bay.scad`) to the MRBF
  block on the floor plate (`../cad/chassis/README.md`), lined with the TPU
  `lead_notch_grommet` (`../cad/chassis/lead_notch_grommet.scad`) — same
  liner role as the retired `case_slot_grommet`. `docs/improvement-backlog.md`
  AUD-12b labels this same notch "x±10, z −38.1..−26" — that is
  **shoulder-LOCAL frame** (x lateral from centerline, z=0 at the haa axes,
  per `leg_v6/shoulder.scad`'s own frame comment; `lead_notch_grommet.scad`
  states outright it is "built in the SAME shoulder-LOCAL frame as
  shoulder.scad itself, not trunk world coords"). Same physical notch, two
  different frames — not a contradiction, but read each label in its own
  frame.
- ~~E-stop button on chassis side panel~~ **side panel is impossible** —
  the mezzanine owns every wall-depth column (chassis review 2026-07-06).
  E-stop = pod ABOVE the riser deck rear strip, designed with the hood.
- **E-stop 2nd NC contact → logic board J21:** 2-pin, 22 AWG, from the HB2-ES544's *second*
  NC contact block (the first drives SW2 → EN_SW → Q3 → EN_BUCKS, see safety-chain section
  above). J21 pin 1 = signal → Teensy pin 5 (`ESTOP_PIN`, `INPUT_PULLUP`,
  `firmware/teensy/firmware/src/main.cpp:113`); J21 pin 2 = GND. NC-to-GND = LOW idle;
  pressed OR wire-break/unplug = HIGH (fail-safe) — confirmed against the routed net
  (`docs/pre-power-on-validation.md` §1, "Routed F.Cu J21.1→U6.T5") and
  `hardware/pcb-mods/nova_pcb_v6_logic/04_bus_master.kicad_sch`. SW2 kills the bucks in
  hardware; J21 tells `SafetyFSM` in software — wire both, they are not redundant paths to
  the same effect.

## Outstanding wiring decisions

- Exact USB hub config on Jetson — likely only 4 USB-A ports on P3766, may need a powered hub for D456 + Teensy + FE-URT-1 concurrent. Verify on bench.
- ~~Whether to integrate the lighted rocker switch into PCB v6 or panel-mount via flying lead; candidate home = the riser's FRONT-GAP zone (rocker through the side skirt at ~(x 57, z 45))~~ **RESOLVED 2026-08-15 (#368/#377): panel-mount via flying lead, in the FRONT SHOULDER's rear wall** at trunk (x 108, y +1, z 43), long axis VERTICAL, snapped into the 4 mm wall (Blue Sea Contura = Carling V-Series: sprung wings, no screws, 21.08 × 36.83 mm hole, panel band 0.81–6.35 mm). **The riser FRONT-GAP home was impossible** — that column is 10.85 mm wide against a 21.08 mm cutout, and `hardware/cad/chassis/panel_probe.py` found every other proposed face fails too. Wires solder direct to the spades at 90°; heat-shrink past the solder wick and anchor to the shoulder's Ø12 grommets so flex never lands on the joint (this is the ~14 A master feed on a walking machine).
- L2 LiDAR cable routing past the rotating sensor head — needs flex strain relief to survive scans
- **Buck enable pad: `ENA` or `ENB` — UNRESOLVED, and it is the e-stop path.** The reg34c
  module exposes both; no doc records which one `U#`.3 wires to. `EN_BUCKS` has **no
  pull-up on the board**, so the module's internal pull-up is the only thing holding the
  bucks enabled, and the correct pad is the one that **disables when grounded**. Bench
  test before cutting EN wires: VIN ~15 V current-limited, no load → VOUT up with EN
  unattached; ground ENA, then ENB — the pad that kills VOUT goes to `U#`.3. Wrong pad =
  the e-stop does not cut the bucks, silently. See `BUILD_PLAN.md` §5.
- **Buck cable lengths — now derivable, not yet cut.** #366 closed 2026-08-18 (all four
  fit the under-board pocket; reg34c = Pololu #5674, 31.75 × 43.18 × 9.02 mm), so the
  runs can be measured against the chosen placements. Until then do not cut — slack is
  unroutable in the 20 mm gap, short is scrap.
- **`SW2`/`J21` e-stop verify table** (§ as-built above) — specified, not run. Plus the powered
  torque-cut test, both runs, the second with the UBEC output disconnected (#430).
- Servo-bus extension cables (2× waveshare 5264 kits, re-ordered 2026-07-11, arr ~Jul 13):
  **confirm actually in hand and count the 12 in-box cables** before the harness build
  (`master-bom.md` #55 still says "verify routed lengths on receipt").
