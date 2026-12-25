# Build order, with the tool for each screw

Every step here is run by `hardware/cad/assembly_check.py`: the part is brought in past only
what is already on, then each screw needs a tool that turns. It runs on every CAD pull
request. **Calculated, at drawing size. Nothing here is proven on real parts yet.**

Servo plugs, measured by Aiden (head 9.8 x 4.6 on 2026-08-05; both cables side by side 15.1 wide, under 5.9 high
on 2026-07-10): they pass the 19 mm wide tunnels of shin, thigh and hip block, there also with the clip and ties on.

Every bought part, brass insert, screw, nut and zip tie is in that check since 2026-12-25
(`hardware/cad/parts_model.py` lists them, and says which sizes nobody measured).

Not in the check: bend of the servo wires, other wires, ~~board standoffs,~~ how far rubber stretches, and how
true a print comes out. Every rigid joint has at least 0.2 mm of side play in the drawing.
Tightest: hip outer block 0.25, riser between the shoulders 0.25, servos in their pockets 0.31.
If one binds, file it. Do not pull it in with the screws.

Tools: hex drivers 1.5, 2 and 2.5 mm with a shaft of 4 mm or less, a **2 mm L-key**, a driver for
the M2 self-tapping case screws, a soldering iron with a thin tip.

## Before you start

- Press all brass inserts while the parts are bare ([heat-set-inserts.md](heat-set-inserts.md)). The two in each
  hip block sit 10 mm down a slot 4.4 mm high: use a tip thinner than 4 mm there, or screw the insert on
  a long M3 screw and heat the screw.
- The riser takes **nuts, not inserts**: 4 plain M3 nuts, pushed up from below, a dab of glue on each.

## One leg, 4 times (2 right, 2 left)

| # | Step | Screws | Tool |
|---|---|---|---|
| 1 | Knee servo into the shin, **cable plugged in first**. Strap, bumper, foot shoe | 4x M2x9 | from below, straight |
| 2 | Hip servo into the thigh, cable plugged in first | 2x M2x9 near the joint, 2x M2x13 far | from below, straight |
| 3 | Shin into the thigh, wheel side | 4x M3x8 button | 2 mm, straight |
| 4 | Knee arm on top | 4x M3x6 button, 4x M3x8 cap | 2 and 2.5 mm, straight |
| 5 | Hip clip and its 2 ties onto the hip block | ties | tie heads under the clip |
| 6 | Thigh into the hip block. **The roll servo is not in yet** | 4x M3x5 countersunk | 2 mm **through the 4 holes in the far wall**. Put the screw on the tip inside the pocket |
| 7 | Outer block | 4x M3x8 button, 2x M3x16 cap | 2 and 2.5 mm, straight |
| 8 | Roll servo, cable plugged in first. Strap | 4x M2x9 | from outside, straight |

## Body

| # | Step | Screws | Tool |
|---|---|---|---|
| 1 | Floor plate into the trunk: lower it 2 mm toward the front, and move it back for the last 16 mm. **Lower standoffs next, screwed from under the trunk: the battery pocket covers two of these screws** | 4x M3x10 countersunk, from below | 2 mm, straight |
| 1b | Battery pocket from below | 6x M3x10 countersunk, from above | 2 mm, straight |
| 2 | Nuts into the trunk ends (plain in the upper slots from the side, nyloc behind the lower holes). Both shoulders on. **Leave the screws one turn loose** | 8x M3x12 cap | 2.5 mm, straight |
| 3 | The 4 buck cards onto their posts, wires already on them. Power board, upper standoffs, logic board, ~~4x M3x10~~ nuts | 13x M2x6 cap, 4x M3 nut | 1.5 mm, straight |
| 4 | On the bench: Jetson cradle onto the riser | 4x M2x8 cap, from below | 1.5 mm, straight |
| 5 | On the bench: control pod onto the riser, **then** the E-stop. Its block covers the pod screws | 4x M2x6 cap | 1.5 mm, straight |
| 6 | Riser unit down between the shoulders. Then tighten the 8 screws of step 2 | 4x M3x12 cap | 2.5 mm, straight |
| 7 | Each leg onto its shoulder, wheel side first | 4x M3x14 button a leg | **2 mm L-key, short arm**. 42 mm of room, 80 to 190 degrees a stroke |
| 8 | Shoulder plate over each leg | 4x M3x6 button, 4x M3x6 cap a leg | 2 and 2.5 mm, straight |
| 8b | Fuse bracket onto the rear wall. Slide the M3 nut into its slot, then the fuse block, washer, screw, zip tie. **Both studs of the block are live with the battery in: rubber boots on.** 5 V supply on the inside of that wall, foam tape and one zip tie. Balance buzzer on foam tape on the shoulder's front flange, centred right above the battery-lead notch, 40 side across. Bring it up behind the battery pocket, then press it forward: keep it off the two leg-cable holes | 4x M3x8 cap, 1x M3x8 | 2.5 mm, straight |
| 9 | SW1 from the front. OLED screen into its tray (4x M2x6, from below). Voltmeter behind it, also from below: tape between its contacts and the tray, a dab of hot glue on each ear. Then the tray | 4x M3x20 cap | 2.5 mm, straight |
| 10 | Neck bracket. **Before the head**: the camera covers two of its screws | 4x M3x8 cap | 2.5 mm, straight |
| 11 | On the bench: lidar onto its adapter, adapter under the front hook, camera, ears last | 4x M3x10 countersunk, 2x M3x8, 2x M3x8, 4x M3x8 | 2 and 2.5 mm, straight |
| 12 | Head unit onto the neck, screws from behind | 4x M3x10 **nylon** | 2.5 mm, straight. With the Jetson in, a driver under 65 mm or the L-key |
| 13 | Jetson case. Clamp bars wait for the case measurement; 4 soft pads, about 2 mm, go between | 4x M2x8 cap | 1.5 mm, straight |
| 14 | Battery in through the rear. **Swing the rear legs out about 5 degrees**: straight down, the hip clips touch it by 0.35 mm a side. Then the balance plug into the buzzer. Unplug it before the battery comes out | | |
