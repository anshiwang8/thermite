# Mechanical reference

Dimensions are in millimetres. Coordinates are viewed from the user side with the arrow up. The chassis lower left is (0, 0), +X is right and +Y is up. Z = 0 is the flat back of the chassis. +Z points toward the user. The firmware uses the separate axes defined by the radar.

## Service volumes

| Feature | Reference dimensions | Fit criterion |
|---|---|---|
| Chassis and bezel | 118 × 92 × 25.6 | Four perimeter posts transfer pressure past the module bays. |
| Docked envelope | 126 × 98 × 28.6 plus tack tips | Z = −3 to 25.6. Two outside release tabs. |
| Radar reference PCB | 15 wide × 44 tall, ±0.2 outline | Centre (24, 52). Substrate underside Z = 7.4. The modeled 1.2 thickness is an assumption. |
| Tray | 34 × 52.5 × 3.6 | X = 7 to 41. Seat 16 × 45 gives 0.5 per side at nominal size. Opening faces the wall. |
| Keeper | 32.9 × 43.8 × 3.2 including rings | 2.4 plate with three contact areas. Match the [thickness options](../Print/README.md) to the real module. |
| Locating rings | Four Ø4.8 × 0.8 on a 26 × 30 pattern | Fit the four Ø5.2 × 1.2 tray pockets. Nominal radial gap 0.2 and depth allowance 0.4. |
| Antenna spacing | Nominal patch to inner back 4.965, front IC to inner back 4.15 | 2.4 solid plastic thickness at back. Dock opening beneath. Separation is mechanical only. |
| Carrier | 26 × 46 × 1.6 nominal | Centre (55, 50). Seating plane Z = 5.4. Mounts 19 × 38 on centre. |
| Controller | 24 wide × 48 tall × 13.5 | Centre (91, 50). Z = 7.8 to 21.3. Screen is 4.3 below front plane. |
| Controller sled | 42 × 56.5 | X = 70 to 112. Four low guides allow 0.65 on each side. Rear stop clearance 0.8. |
| Front access | 44.8 × 68 main opening with rounded corners | X = 68.6 to 113.4, Y = 11 to 79. Sled nominal side margin 1.4 each. |
| Ports | 22 wide approach | HY2.0 unplugged for USB-C. Tested with a straight 16 × 8 overmould gauge. |
| Controller plug | 12 wide reference body | 6 straight out and then through window. |
| Radar plug | 10.2 wide reference body | 7 straight out, bezel removed. |
| Wall pins | 102 × 76 pin centre pattern | Ø11.2 head seat, depth 1.2, Ø1.25 through hole. |

The tack reference uses a 10.4 diameter by 1.0 head and a 1.04 diameter by 7.94 shaft beneath it. With the head against the chassis, tip projection is 5.94 beyond the wall face. With 0.2 of head play it can reach 6.14. Use the guard on the bench, and check actual pocket and tack dimensions.

Compare the two unpowered modules with the [paper fit sheet](../Print/Full-size-fit.pdf). The controller outline and insert row follow the dimension drawing on [M5Stack's K016-P2 page](https://docs.m5stack.com/en/core/StickC-Plus2). The lower row of case screws stays in place. The two plug bodies are reference sizes.

The [combined clearance study](../Checks/Registration.txt) allows keeper movement within the four nominal pockets. It assumes the parts sit flat. Check the actual pocket diameter, insertion depth and board contact under magnification. Printed dimensions, a displaced connector or a different module revision can consume the modeled margin.

The [controller study](../Checks/Controller.txt) checks 2,873 placements within ±0.15 mm and ±0.4° on the loose sled. The upper right chassis post is closer to the sled than the window edge. Its nominal clearance is 1.043 mm. With ideal screw holes allowing the sled and cover to move, the calculated minimum removal gap is about 0.69 mm. Keep the sled level when removing it. These checks exclude print error and cable stiffness.

## Blind pilots

| Chassis feature | X positions | Y positions | Pilot diameter × depth | Fastener | Approx. entry into plastic |
|---|---|---|---|---|---|
| Radar | 11, 37 | 37, 67 | 1.6 × 4.6 | 4 nylon M2 × 10 | 4.0 through 6.0 stack |
| Carrier | 45.5, 64.5 | 31, 69 | 1.6 × 4.2 | 4 M2 × 5 | 3.4 to 3.5 |
| Controller sled | 73.5, 108.5 | 26, 74 | 1.6 × 4.0 | 4 M2 × 5 | 2.6 |
| Faceplate | 8, 110 | 8, 84 | 2.5 × 9 | 4 M3 × 8 countersunk | 5.3 with 6 diameter head |

These are CAD depths measured from their seating faces. Allow for tap lead, bottom clearance, actual thread length, print undersize and plate thickness. Use a depth stop. Never deepen a blind pilot through the back wall. Printed threads require trial assembly. Tapped portions of reference screw threads use simplified root diameters. An interference check does not establish thread fit or pull-out strength.

The separate StickC bolts use the two back inserts at X = 83 and 99, Y = 35.4, 16 apart and 9.4 from the port edge. A 4 mm bolt passes through 2.4 of sled, leaving 1.6 nominal engagement. Verify pitch and available depth on the actual unit. Never drill the Stick, remove its case screws or force a bolt into the battery enclosure.

## Inventor

Keep all files in [CAD](../CAD) together. Open [Thermite-V5.iam](../CAD/Thermite-V5.iam) in Inventor 2027. The model has 33 occurrences and 99 constraints. The print profiles, steps, recesses and holes are native part features. The purchased electronics, carrier and routed cables use imported bodies.

| View | What to inspect |
|---|---|
| 01 Complete · 02 Inside | Installed assembly with and without the bezel |
| 03 Radar cassette · 04 Controller sled | Each service module in isolation |
| 05 Electronics · 06 Wall face | Harness spacing and rear antenna orientation |
| 07 Dock · 08 Printed parts | Wall attachment and six installed printed pieces |
| 09 Explode ready | Set the assembly parameter **Explode** to 14 mm for the separated view. The leads are hidden. |
| 10 Harnesses · 11 Interface | Cable landing points and populated carrier |
| 12 Service window | Access around the controller |

Return **Explode** to 0 mm before measuring, exporting or checking installed clearances. Separation is illustrative. A physical release requires moving both tabs outward first. **PinFloat** is 0 mm at the chassis and −0.2 mm at the other seating limit. The [bench tray](../CAD/Bench-tray.ipt) is separate. Its installed origin for the guard check is (0, 0, −13.2).

To change thickness, replace the nominal keeper in a working copy with the matching part in [Keeper-options](../CAD/Keeper-options). All versions use the same origin. Check the three datum mates and verify the purchased module's true thickness and clearances. The assembly's imported sensor represents only the nominal board. Hardware models describe space and contact locations. They do not reproduce internal circuitry, the antenna design or antenna behavior.

The [STEP](../CAD/Thermite-V5.step) has no external Inventor dependencies. It was reopened after export and checked independently.

Inventor saves author metadata. The five imported electronics and harness parts also contain local import-report paths. The [clean reopening check](../Checks/Desktop-open.txt) found no external model references. Review the native CAD metadata before sharing publicly.
