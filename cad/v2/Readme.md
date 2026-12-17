# Thermite V2 · Press-on drywall mount

Open **Thermite.iam** in Autodesk Inventor 2027 with its IPT files in the same folder. **Thermite.step** contains the assembled unit for other CAD tools. The loading tray and fit sample are separate bench accessories.

![Loading the plate, inspecting the wall side, pressing the case and a section through the pin](Mount-guide.png)

The two side latches hold the case to the plate. Four steel thumbtacks grip the drywall and leave four small holes. The closed case traps the heads, so the entire unit can be pressed onto an unprepared test panel in one motion. No mounting screws, adhesive or preinstalled pegs are needed. The four M2 screws in the assembly hold the V1 circuit board inside the enclosure.

**Prototype for a controlled hand-press test.** No holding load or impact rating has been established. Keep the unit supported over a padded surface until tested. Do not strike or throw it, mount it overhead, or rely on it for rescue use. The supplied V1 board is a power indicator. This revision changes the mount only.

## Fit one tack first

Use four matching, round-shank, flat-head steel thumbtacks. The [Hillman 532612 specifications](https://sutherlands.com/products/item/6248744/hillman-brass-thumb-tack-40-pack-516-x-19) give the reference shank size of 5/16 inch × #19. The model assumes a 10.4 mm head diameter and 1.0 mm head height. Measure the actual head, including any dome or collar. A product name alone does not guarantee fit.

| Feature | Nominal CAD size |
|---|---:|
| Tack shank | Ø1.04 × 7.94 mm under the head |
| Hole through plate | Ø1.25 mm |
| Head pocket | Ø11.2 × 1.2 mm deep |
| Pin centers, horizontal × vertical | 46 × 28 mm |
| Pin projection under pressure / free maximum | 5.94 / 6.14 mm |
| Upright footprint / projection from wall | 80 × 50 mm / 23.4 mm |

Print **00-Pin-fit-test** first. Set it pocket up over a clearance hole or a tray well with the point clear of your hand. Insert the tack straight. The head must sit slightly below the rim and a straightedge must lie flat across the sample. Reject a raised or rocking head. The shank should slide without significant tilt. If needed, adjust **HeadSeatDiameter**, **HeadSeatDepth** and **PinGuideDiameter** in both the sample and the plate, then export new meshes. The sample and plate parameters are independent. A different head height changes the projection.

## Print and load

1. Use the STL files in **Print** at 100% in millimetres. PETG, 0.2 mm layers and three perimeters are starting settings. The base opens up, the lid rings face the bed, the plate lies wall side down and the tray wells face up. Inspect the side latches for fused gaps. Buy the metal tacks separately.
2. Dry-fit the empty case and lid without pins. Check both side catches and the cable opening. The V1 board and lid catches are unchanged. The four new internal columns stop 0.2 mm below the lid when relaxed.
3. Put the orange plate in the tray with the pockets facing up. Align all four holes over the blind wells. Insert the tacks point down. The tray is a bench rest and does not lock onto the case.
4. With the ribbed pads toward the top and the cable port on the right, press the case squarely into the plate. Check both catches before lifting by the edges. Keep fingers away from the exposed points.
5. Start with a sound, loose 12.7 mm drywall sample, supported upright and clear on both sides. Press evenly at the four rings until the plate sits flush. Stop if a pin bends, the paper tears or the plate rocks. Do not compensate by hitting the case.
6. Test the empty housing first. With a catch underneath, use a dummy load matching the intended installed mass and check for sag, peeling and pullout over the intended use time. Keep any cable slack. Use fresh spots for repeat tests. A successful fit check does not establish a load rating.

To remove the complete unit, grip opposite plate edges and draw straight outward with the case still latched. Set it back into the tray. To separate the case, hold the plate down and squeeze the two ribbed tabs inward. The tack heads are then free. Remove the tacks before transport or storage.

## Inspect the CAD

Use **05 Wall side** for the pins, **06 Pin seats** for their heads, **04 Plate only** for the pockets and **02 Inside** for the supports. **01 Closed** shows the front. Set **Explode** to 16 mm to separate the components for inspection and return it to 0 mm before checking fit. With the assembly closed, **PinFloat** at 0 mm shows the pressed position and −0.2 mm shows the free limit.

Inventor reported 42 healthy constraints and no solid intersections at either pin limit, in the tray or at the 16 mm exploded position. The STEP file reopened as 15 solid occurrences with no intersections. All five print meshes were checked for a single connected, closed volume. These geometric checks do not measure latch force, drywall retention or durability.
