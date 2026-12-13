# Thermite V3 · Radar carrier and enclosure

Open [the Inventor assembly](CAD/Thermite-V3.iam) in Inventor 2027 and select **02 Inside**. Open [the KiCad project](Electronics/Thermite.kicad_pro) in KiCad 10 to edit the schematic and PCB. Keep the project folders together.

![Carrier, sensor, lid and cable placement](Assembly.png)

## What changed

The new base holds an Ai-Thinker Rd-03D_V2 module facing the wall. Two identical printed rails capture its edges under a 38 × 30 mm carrier board. The carrier powers the module, routes its serial lines to an external host and lights the red LED when power is present. The sensor module contains the processor. There is no onboard battery, charger, display, wireless link or additional controller. A regulated 5 V tether and external 3.3 V UART host are required.

The V2 lid, pressure columns, release arms and pin plate stay in place. The V2 board and V2 base have a different hole pattern. Use the new base and both keeper rails together. The four internal M2 screws secure the electronics. The drywall plate still uses four separate steel tacks.

## Inspect the files

| File or view | What to inspect |
|---|---|
| [Assembly STEP](CAD/Thermite-V3.step) | Closed unit, cable stub, fasteners and electronics |
| **07 Sensor cradle** | Module orientation and retaining rails inside the base |
| **08 Electronics**, **09 Antenna**, **10 Carrier** | Cable path, wall-facing surface and board in isolation |
| [Schematic](Electronics/Schematic.pdf) and [parts list](Electronics/Parts.csv) | Power, serial lines, component values and packages |
| [KiCad board](Electronics/Thermite.kicad_pcb) | Routes, ground plane, mounting holes, component placements and local footprints |
| [Component side](Electronics/Component-side.png) and [sensor side](Electronics/Sensor-side.png) | KiCad 3D views of the carrier and its separately mounted module |
| [Electronics STEP](Electronics/Electronics.step) | KiCad export of the carrier and sensor. The flexible wires and clamps are in the full assembly. |
| [Prototype plots](Electronics/Prototype-plots.zip) | Gerbers and separate plated and non-plated drill files for review |

The Inventor parameter **Explode** separates the rigid components at 16 mm. Reset it to 0 mm for fit checks. Wires move as one shape in this display. The Inventor parts are snapshots of KiCad geometry. After layout changes, re-export the board with the origin at its center (150, 105 mm in KiCad). The carrier-only export used in Inventor includes R*, C*, D* and U*. J2 has the separate module reference model. Standard components use the installed KiCad 10 model library. The module and LED models live in Electronics/Models.

## Before building

The module is an engineering representation. Ai-Thinker specifies a 44 × 15 mm outline with ±0.2 mm tolerance. The model assumes a 1.2 mm substrate, a 0.85 mm front component, a 3 mm rear socket and a 3.74 mm cable jacket. The component shapes, antenna graphics, cable bends and mated plug are approximate. Compare them with the purchased unit before ordering or printing. The antenna graphics are for orientation only.

Check the connector especially. The manufacturer gives four interface signals and 1.25 mm pitch. Confirm the physical plug, wire order and number of positions against the sample. The carrier uses two rows of solder holes at 2.5 mm pitch. The sensor cable connects the two different interfaces. Cable colors in the model are illustrative.

| Pad | J1 · external host cable | J2 · sensor cable |
|---|---|---|
| 1, square | Regulated 5 V | Module 5 V |
| 2 | Ground | Module ground |
| 3 | Host receive | Module transmit |
| 4 | Host transmit | Module receive |

The 5 V rail feeds the module directly. U1 supplies 3.3 V for the two 10 kΩ pull-ups. R1 and R2 provide 47 Ω series resistance. D2 is an ESD suppressor. There is no input fuse, reverse-polarity protection or UART level converter. Use one regulated 5 V source with at least 0.5 A available for bench testing. Use 3.3 V serial logic and a shared ground. Avoid powering the unit from two sources.

## Mechanical fit and first checks

1. Print **01-Press-base**, **02-Press-lid**, **03-Drywall-plate** and two copies of **05-Keeper-print-two** in millimetres at 100%. All STLs are oriented for printing. PETG and 0.2 mm layers are starting points. **00** and **04** are the optional tack fit sample and loading tray.
2. Trial-fit the empty stack first. Set the module on its four narrow ledges, gold patches toward the base floor and socket toward the cable port. Slip one rail over each pair of posts with the small tabs facing the module. The upper rail is turned 180° in its plane. Confirm the retainers touch only clear edges. Adjust the seats for the measured board thickness if there is pressure or rattle.
3. The M2 × 0.4 posts have Ø1.6 mm pilot bores, 5.5 mm deep. Finish and tap to suit the screws. Keep chips away from the module. Place the carrier over the rails with J2 nearest the port and the LED facing the lid. The post pitch is 30 × 24 mm.
4. Route the cables with power disconnected. Feed the external lead through the right-side hole before terminating it. Secure the cable independently during tests. The modeled jacket is a short stub and the port supplies no strain relief. Check bend radius, clearance over the connector and lid closure before tightening the four M2 × 5 screws. Confirm the LED is centered and below the outer surface.
5. Before connecting the sensor, check for shorts and verify polarity, the 5 V input and the 3.3 V pull-up rail. Check the supply under load and use a host that supports the module's default 256000 baud. The LED indicates power only.
6. Check actual performance on the bench with consent from participants and a known empty control. A missing report or an unlit LED cannot establish that a room is empty. Test the mount separately on scrap material while supporting the device. Apply hand pressure only. Neither impact resistance nor drywall retention has been tested.

## Verification and limits

KiCad reported zero ERC or DRC violations, no unconnected pads and no mismatches against the schematic. The exported netlist also matched the intended connections. Inventor reported 45 healthy constraints and zero interference between occurrences in the closed, free-pin, exploded and tray checks. The full assembly STEP reopened as 16 occurrences with 266 closed bodies and zero reported interferences. See [the check reports](Checks).

The mechanical model uses the KiCad substrate and top-side copper geometry. KiCad represents the 1.6 mm nominal board as a 1.51 mm core plus surface layers. Inventor omits the thin mask, silkscreen and ground fill. Screw heads seat at the modeled core surface. Actual fasteners, solder joints, cable clearance, assembly tolerances, pullout strength and electrical operation require physical verification.

**No through-drywall detection, positioning accuracy, still-person detection or rescue performance has been demonstrated.** Ai-Thinker's published range is for an open field. This prototype is unsuitable for a rescue clearance decision.

## Design references

- [Ai-Thinker Rd-03D_V2 specification, sections 2–7](https://aithinker-static.oss-cn-shenzhen.aliyuncs.com/docs/Public%20Document%20Center/Radar/rd-03/Rd-03D_V2/Specification/Rd-03D_V2_V1.0.0%20Specification-20250401.pdf) covers dimensions, the interface, supply, UART and installation guidance. The [product page](https://docs.ai-thinker.com/en/Rd-03D_V2/index.html) links to current vendor documentation.
- [Diodes Incorporated AP2112](https://www.diodes.com/assets/Datasheets/AP2112.pdf) and [Nexperia PESD5V0S1BA](https://assets.nexperia.com/documents/data-sheet/PESD5V0S1BA.pdf) describe the regulator and ESD device.
- Standard component shapes come from the [KiCad libraries](https://www.kicad.org/libraries/license/) under the KiCad library license and design exception.
