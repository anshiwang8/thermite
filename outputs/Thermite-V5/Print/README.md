# Print the fit plate first

The [paper fit sheet](Full-size-fit.pdf) shows the modules at 1:1 scale on US Letter paper. Print at actual size. Verify the 100 mm horizontal ruler and 50 mm vertical ruler, then compare the unpowered hardware. Use calipers for final dimensions.

All three 3MF files are geometry in millimetres. They contain positioned parts, without printer-specific settings. The individual [STLs](Parts) are also in the intended print orientation. Slice at 100% with your own printer and material profile. Do not print the assembly STEP, purchased modules, pins, cables or screw models.

| Plate | Contents | Test slice |
|---|---|---|
| [1 · Fit first](1-Fit-first.3mf) | 01 tray, 02 keeper, 03 sled, 00 tack gauge, 00A latch and 00B receiver | 15.49 cm³ |
| [2 · Housing](2-Housing.3mf) | 04 chassis and 05 faceplate | 67.51 cm³ |
| [3 · Dock and tray](3-Dock-and-tray.3mf) | 06 snap dock and optional 07 bench guard | 52.12 cm³ |

Test estimates include supports. The reference bed is 220 × 220 mm. Plate 3 is close to the edges. Split that plate into the supplied STLs if your usable area, purge line, brim, skirt or exclusion zones need more space.

## Starting print settings

Use a calibrated machine. Unfilled PETG is a starting material for the fit tests and flexible tabs. Keep conductive or metal-filled material and metal coatings away from the antenna. Material behavior and latch life require testing.

- The digital slice used a 0.4 mm nozzle, 0.20 mm layers including the first, four perimeters, 30% infill, automatic supports at 40° and a 0.20 mm top separation in PrusaSlicer. Set temperatures and cooling for the actual filament. Check that every tab, load post and pilot has continuous paths. Use at least four solid top and bottom layers.
- Put the large plain face of 04, 06 and 07 on the bed. Print 05 with its engraved outer face down. Print 02 broad flat face down with the four rings up. Keep 01 and 03 with their locating features up. The samples are already oriented.
- Keep a constant 0.20 mm layer height, including the first layer, for the tray and keeper. Changing layer height or using adaptive slicing can change the gap. Check the four rings in the last four layers. The 1.0, 1.2 and 1.4 mm versions have three, two and one extra layers respectively at the contact pads. The 1.6 mm version has a flat contact face. See the [tool path check](../Checks/Critical-paths.txt).
- Inspect the support preview at the hooks of 00A and 06, the receiver roof on 00B and 04 and the outer detail on 05. The test slice needed no support for 01, 02, 03, 07 or the alternative keepers. Avoid filling the blind thread pilots with support. Clean bridges, support residue, stringing and first-layer flare before a fit test.
- Check critical dimensions with calipers after cooling. Adjust printer fit settings locally. Scaling the whole assembly also changes the hole pattern and connector locations.

## Plate 1 acceptance

**Empty tray.** Test 01 and 02 together with the power off and the radar removed. Insert the four rings of the keeper into the recesses in the tray. Both U-shaped openings point toward the plug. The rim must seat flat without force. Each 4.8 mm ring enters a 5.2 mm recess. If a ring binds, check the seam, pocket diameter and printer calibration. Never use the screws to pull a binding pair together.

**Radar.** Remove the keeper and place the unpowered module in 01 with its patch face toward the tray opening. Keep the long side vertical and the connector at the lower cutout. Both short ends should sit flat. Inspect underneath with a light. No chip, capacitor, socket, antenna patch or test contact should carry the load.

Measure the substrate on a clear bare edge, away from solder, copper lands and components. The keeper sits on top of the tray rim. Select the smallest nominal gap that accommodates the measured board and actual print without bowing it. Use only one keeper. A loose board can spoil measurements. If the board rocks, the print bottoms out on a component or the part requires clamping force, stop and adjust the model.

| Measured fit to check | File |
|---|---|
| 1.0 mm | [Alternative](Thickness-options/02-Radar-keeper-1p0.stl) |
| 1.2 mm | [On plate 1](Parts/02-Radar-keeper.stl) |
| 1.4 mm | [Alternative](Thickness-options/02-Radar-keeper-1p4.stl) |
| 1.6 mm | [Alternative](Thickness-options/02-Radar-keeper-1p6.stl) |

**Controller.** Rest the complete StickC-Plus2 in 03 with USB-C at the notch. Confirm the two holes align with the actual threaded inserts. Do not remove screws that hold the StickC together. Check the rear stop, both side keys, front button, USB-C cable and HY2.0 plug. Confirm screw length against the usable thread depth before inserting hardware.

**Latch.** Stand 00A on its flat back. Align the side recess of 00B with the inward hook. Press the receiver down onto the flat part of the tab sample. Confirm full seating. Pull the free end of the tab gently outward to remove 00B. Verify a positive catch, then cycle it by hand. Reject whitening, cracks, separation between layers, permanent set or an unreliable catch.

**Tack.** Use eye protection and a supported scrap panel. Compare actual tack length, shank, head and seating depth with 00. Keep fingers away from the exit. A short metal tack is separate hardware. The printed tabs lock the case to the dock and do not penetrate drywall.

## Assembly

![Module views](../Engineering/Service.png)

1. **Prepare the empty chassis.** Clear the M2 and M3 holes. Finish the four sensor, four carrier and four sled pilots for M2 × 0.4 and the corner cover pilots for M3 × 0.5. The holes are blind. Use a depth stop and suitable shallow-hole thread tooling. See the [depth limits](../Engineering/Fit.md). If your fastener or tap runs out of thread, select shorter hardware or revise the boss before assembly. Keep all debris out of the electronics.
2. **Mount the tested carrier.** Secure the carrier using four low-head M2 × 5 screws. Route W1 toward the right and W2 to the left in the lower channel. Provide a relaxed bend and enough free cable to withdraw each plug. Check the [wiring sheet](../Electronics/README.md).
3. **Install the radar.** With the tray on the left supports, set the sensor into the seat. Lower the keeper with its rings in the tray recesses and the contact face toward the PCB. Confirm it seats flat before installing four nylon M2 × 10 screws. Tighten gently and evenly. Connect W2 by its plug housing.
4. **Install the Stick.** Fasten the unit to the loose sled from below with the two verified insert bolts. Lower the sled into the right bay. Secure its corners with four M2 × 5 screws. Connect W1. Keep wire insulation off the screw seats and check both connectors can move.
5. **Close the housing.** Check the arrow is up and both ports face down. Seat the faceplate and four countersunk M3 × 8 screws. The controller sits recessed below the bezel. Confirm the cover is flat and does not press either key or pinch a lead.
6. **Test the dock without tacks first.** Fit the chassis between the guides. Seat both hooks in the receiver pockets. Hold the body when moving both tabs outward to release it. The motion study used about 1.5 mm travel per side. It does not prescribe a force or establish fatigue life.
7. **Test on known scrap only.** For the pin test, put 06 on 07 with each tip over a blind well. Insert the four verified tacks from the enclosure side. The assembled body captures the heads. Keep the assembly supported when lifting it from the guard. Press the four corner rings evenly against a clear sacrificial drywall sample, low over a padded support. Keep clear of concealed cables, plumbing and other hazards. Never hit the assembly. Use inert ballast before risking the electronics. Stop if the face paper tears, the dock rocks or any tack moves.

The guard is a loose bench support. It does not lock on. After releasing the housing, the four tack heads are exposed and the pins can fall free. Support the dock and remove or guard the pins before handling.

## Service

Turn the unit off and disconnect USB first. Use the plug housings, keeping strain off the wires and soldered ends. If a plug does not slide freely, remove the faceplate for access.

- **Controller** — Unplug W1 at the Stick. Move it clear. Remove the four sled screws through the window and lift the sled straight out. Keep it level past the upper right chassis post, the [closest point on the way out](../Checks/Controller.txt). The two underside bolts release the controller from the removed sled. The sensor and interface can stay installed.
- **Radar** — Remove the four cover screws and faceplate. Disconnect W2 at the sensor. Remove the four nylon screws and the single keeper. Lift the module by its edges at the two recesses. Leave the controller mounted.
- **Carrier** — With the cover off, unplug both leads at their module ends. Remove the four carrier screws, gather both free leads and lift the board straight out between the modules.
- **USB-C** — Disconnect and move W1 aside first. An overmould up to 16 × 8 mm cleared the model on a straight approach. With a larger cable, take out the sled before plugging in.
