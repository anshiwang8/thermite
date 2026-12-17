# LED indicator with a snap-on wall plate

Open **Indicator-case.iam** in Inventor 2027. For the electrical design, open [Electronics-layout.html](Electronics/Electronics-layout.html) in a browser or edit **Electronics/Indicator.kicad_pro** in KiCad. Keep the IPT files beside the IAM and the library files inside Electronics.

![Mounted and separated views](Assembly-view.png)

## What the clips engage

Both spring arms are part of **Base.ipt**. They snap over the shoulders on **Wall-plate.ipt**. The plate hangs on two existing headed pegs spaced 50 mm apart horizontally. Smooth, bare drywall offers no catch for this design. The case and plate use no adhesive, magnets or additional screws. The four M2 screws hold the board inside.

The design assumes Ø4 mm peg stems, Ø8 mm heads and 3.3 mm between the wall and underside of each head. The plate is 3 mm thick with Ø9.5 mm entry holes and 4.6 mm slots. Check the actual support dimensions before printing. The plate lifts off the pegs if pushed upward. No mounting or load rating has been established.

1. With the wide ends of the two keyholes below the narrow slots, place the plate over the pegs and slide it down until both pegs seat.
2. Position the case between the upper and lower guides, with the cable on the right and the ribbed pads near the top. Press straight in by hand. Check both catches before letting go.
3. To remove the case, support it, squeeze the **ribbed side pads** inward and pull straight out. Avoid lifting the plate off its pegs. To open the lid separately, press its catches through the center windows on the top and bottom edges.

The case measures 74.9 × 42 × 20.4 mm including the new clips. The complete mounted envelope is 80 × 68 × 23.4 mm, excluding the power wire.

## Inspect the assembly

Under **Representations**, choose **01 Closed**, **02 Inside**, **03 Case only** or **04 Plate only**. Set the **Explode** user parameter to **16 mm** to separate the layers. Return it to **0 mm** for the seated position. This display separates rigid parts without bending the arms.

## Print and assemble

All meshes in **Print** are in millimetres and oriented for the print bed. Start with PETG, 0.2 mm layers and three perimeters. Check for burrs, sagging bridges or fused gaps before trying the clips.

1. Print **Dock-test-arm** and **Dock-test-plate** first. They reproduce the left side of the dock. Align the cut edges and seat the clip. Press the ribbed area inward to remove it. **Fit-test-Base** and **Fit-test-Lid** test the separate lid catches. Repeat each fit several times on a bench. Small samples can flex more than full parts.
2. Print **01-Base** open side up, **02-Lid** outside face down and **03-Wall-plate** flat back down. Test the empty case, both clips, and cable access before installing the electronics. The lid is unchanged from the first release.
3. The posts have native M2 × 0.4 tapped-hole specifications. Printed STL bores are pilots. Check and finish them to Ø1.6 mm if necessary, within the existing 5.5 mm depth. Tap 4 mm of usable thread with an M2 × 0.4 bottoming tap. Remove chips.
4. Seat the board flat with J1 facing the round opening. Use four M2 × 5 mm machine screws measured under the head, with heads up to Ø4 × 1.5 mm. Tighten gently by hand. The board’s four Ø2.4 mm holes are 32 × 16 mm apart. Each screw engages 3.4 mm of thread through the 1.6 mm board.
5. Close the lid squarely. Confirm that the LED clears the opening and that the wire remains clear of the tabs. The Ø4.8 mm port has no built-in strain relief. Secure the cable independently.

## Electronics

The circuit is a standalone power indicator. It has no tracking or sensing functions. The two solder pads replace the previous connector placeholder. Inventor shows the component envelopes, PCB holes and pads. Use the KiCad project for routed copper and pin assignments.

| Quantity | Reference | Specification |
|---:|---|---|
| 1 | PCB | 40 × 24 × 1.6 mm, 1.6 mm corner radius |
| 2 | R1, R2 | 330 Ω, 1206 surface mount, connected in series |
| 1 | D1 | Red 5 mm LED, leads 2.54 mm apart, flat edge toward K. Check that total installed height is at most 9.6 mm above the pad. |
| 1 pair | J1 | Insulated power wires for Ø1.2 mm plated holes. Square pad 1 is +5 V, round pad 2 is ground. |

Use regulated 5 V DC. Check polarity with power disconnected. The circuit has no regulator or reverse-polarity protection. The estimated current of 4.55 mA assumes a 2.0 V LED drop. The assembly shows a nominal 1.2 mm LED standoff. Check the actual lens height before setting the leads.

## Verification and limits

Inventor found no overlapping solids at the closed and exploded positions. A geometric check moved the base through 61 positions along a 6 mm path, assuming a 2.1 mm inward displacement at each squeeze pad. Each catch has 0.55 mm nominal overlap when relaxed. This was a clearance check with an assumed bend shape. It does not predict force, fatigue, retention or the load capacity of a wall support.

KiCad reported zero electrical rule violations, zero board design rule violations, no unconnected pads and no schematic-to-board mismatches under the configured rules. See the two check reports in Electronics. No board was fabricated, powered or physically fit-tested. No casing or clip was printed or load-tested.
