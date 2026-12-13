# Thermite V4 · Wireless position prototype

[Open the offline phone demo](Phone-preview.html) · [Inventor assembly](CAD/Thermite-V4.iam) · [Assembly STEP](CAD/Thermite-V4.step) · [KiCad 10 project](Electronics/Thermite.kicad_pro) · [Print plate](Print/Thermite-plate.3mf)

![Assembly, wiring and phone preview](Assembly.png)

## How it works

A removable **M5Stack StickC-Plus2, SKU K016-P2**, mounts on the lid. Its built-in 200 mAh battery, charger, boost converter, ESP32 and display replace the external host and power tether. A short four-wire loop connects it to the revised 38 × 30 mm carrier. The radar faces the base floor. The display and USB-C connector face outward. The display replaces the earlier power LED.

The controller serves a position map over its own password-protected Wi-Fi network for one phone. No cloud account, router or phone app is required. The preview file uses simulated values only. For real data, open the page **served by the device** after installing the firmware. The map shows sensor-relative X, Y and straight-line distance. It cannot locate the device on a floor plan or identify individuals.

**This is a bench prototype.** No physical unit was printed, flashed, paired or tested. Battery runtime, signal quality, mechanical retention and performance through drywall are unknown. The manufacturer's open-field data does not establish through-wall detection. Never use a missing report to decide an area is clear. Use with participants' consent.

## First power-up and phone connection

1. Confirm the controller is a **StickC-Plus2**. With the four-wire lead unplugged, use USB-C to charge and program it. The [firmware instructions](Firmware/Readme.md) cover the included binary and a source build. Installing firmware replaces the existing program.
2. Validate the power and wiring in the bench checklist below. With the unit off and USB disconnected, connect the HY2.0 lead. Hold the controller's power button C for over two seconds to start it.
3. On the phone, join the displayed **Thermite-XXXX** network using the 12-character password. Accept the phone's prompt to stay connected without internet access. The screen goes dark after 45 seconds. Press the large front button A to see the details again. A reboot changes the password. Forget the network and reconnect if the phone retained the old password.
4. Open **http://192.168.4.1/** in the phone browser. The units button switches between metres and feet. Battery voltage is an approximate reading under load. The firmware does not estimate time remaining.
5. **Live** means a fresh frame arrived. An empty report clears the map. **No radar data** means the controller is reachable and has no recent valid frame. **Offline** means the browser lost the connection. Check the power, 256000 baud setting, G32 receive path and common ground before assuming a sensor fault.
6. To shut down on battery, hold button C for over six seconds. Unplug the HY2.0 lead before plugging in USB for service or charging. Follow the controller maker's charging instructions. Keep its housing and built-in cell intact.

The network password controls access. Local HTTP has no secondary login or TLS. Anyone with the active password and network access can view the readings. No position history is saved by the firmware. It reads the radar's configured operating mode and decodes up to three slots. Ai-Thinker documents single-target as the default. Multiple simultaneous returns require the radar's multi-target mode. The supplied firmware leaves the module settings unchanged.

## What to print

[Print/Thermite-plate.3mf](Print/Thermite-plate.3mf) contains all seven instances in their print orientation. The six separate STLs let you print replacements or split the job across smaller beds. Keep the scale at **100% in millimetres**. Use a 200 × 200 mm or larger bed for the full layout with room for a skirt. The 3MF contains geometry only. Choose the printer and filament profiles in the slicer.

![Print layout with tray, coupon, plate, two keepers, base and lid](Print/Plate.png)

| STL | Quantity | Orientation and finishing |
|---|---:|---|
| 00-Pin-fit-test | 1 optional | Flat side down. Check tack head fit and guide diameter on this piece first. |
| 01-Press-base | 1 | Floor down, posts up. Remove any support from the cable port, side windows and release arms. |
| 02-Press-lid | 1 | Broad outer face against the bed. Keep the two flex tabs upright and the two radio holes clear. |
| 03-Drywall-plate | 1 | Wall face down, head pockets up. Clean the hooks and check the guide holes. |
| 04-Loading-tray | 1 optional | Floor down. This bench fixture supports the plate with the tack points in blind wells. |
| 05-Keeper-print-two | 2 | Wide faces on the bed. Rotate one rail by 180° in the assembly. |

PETG is a starting material for the flexible clips. The verified trial slice used a 0.4 mm nozzle, 0.20 mm layers, four perimeters, 30% infill and automatic supports at 40° with a 0.20 mm top gap. Review supports under the snap tabs and wall hooks. Keep supports out of narrow bores where possible, clear the openings after printing, and check for first-layer spread. Trial-fit the empty shell and clips before installing electronics. Geometry validation does not measure layer adhesion or flex life.

The controller, its battery, radar, carrier, wires, screws and steel tacks are purchased or fabricated hardware. The wall interface uses no screws or adhesive. The M2 screws are internal assembly fasteners. The tacks make small holes. Their points are exposed when the plate is off the wall. Use the tray during handling. Check the plate on scrap drywall with the unit supported. **Do not strike the controller or apply pressure to the battery or display.** Keep the unit supported until retention has been measured with its added weight. Hand pressure at the reinforced outer corners only.

## Mechanical assembly

- Open the IAM in Inventor 2027. Views **02 Inside**, **08 Electronics**, **10 Carrier**, **11 Wireless lid** and **12 Printed parts** isolate the main groups. The Explode parameter can be set to 16 mm for inspection and returned to zero for fit checks. The cable moves as a rigid display model. The assembly STEP contains 19 occurrences.
- The 2.4 mm lid has two Ø2.5 mm holes spaced 16 mm apart. Align the controller with USB-C at the right edge by the cable port. The model assumes insert centers 9.4 mm from the connector end. Measure your **actual insert spacing, thread and usable depth** first. The modeled M2 × 4 screws enter 1.6 mm through the lid into the inserts. Use shorter screws if necessary. Never drill the controller, force a screw or allow it to bottom out.
- The supplied controller is represented by a dimensional model. Its internal PCB, battery, controls, ports and plug geometry are approximate. The radar envelope uses a 44 × 15 mm outline with assumed 1.2 mm substrate, 0.85 mm front components and a 3 mm rear socket. Compare the real plug, radar thickness and supporting ledges before fitting the rails.
- Finish and tap the base's Ø1.6 mm pilot holes for M2 × 0.4 before installing electronics. The design depth is 5.5 mm. Clean out chips. Seat the radar with gold antenna patches facing the base floor and the socket toward the right. The two keepers sit on the post pairs with their short tabs over the radar edges. Check for rattle or pressure on components.
- Feed the bare ends of the controller lead through the side hole from outside before termination. The design assumes four flexible wires in a short sleeve of approximately 3.74 mm OD. Verify actual cable diameter, bend radius and service slack. Provide strain relief before field handling. The short sleeve is a routing reference. Fit the carrier with J2 toward the port, using four low-head M2 × 5 screws on 30 × 24 mm centers. Verify cable clearance and close the lid with the controller already attached.
- Match the steel tacks to the coupon. The pocket is Ø11.2 mm and 1.2 mm deep, with a nominal Ø1.25 mm guide. The case captures all four heads when seated in the plate. Check both release arms and both hook engagements before use.

## Wiring and bench checks

[Carrier schematic](Electronics/Schematic.pdf) · [Bill of materials](Electronics/Parts.csv) · [PCB](Electronics/Thermite.kicad_pcb) · [Carrier close-up](Electronics/Component-side.png) · [Electronics STEP](Electronics/Electronics.step)

**J1 and J2 numbers are carrier solder pads.** Pad 1 is square. Match by signal and check continuity on the actual leads. The vendor connector order and carrier pad order differ. The J1 footprint includes the purchased controller at its installed height. The J2 footprint includes the separate radar. The flexible leads are modeled in the full Inventor assembly.

| Pad | J1 · StickC-Plus2 lead | J2 · Rd-03D_V2 |
|---|---|---|
| 1 | Red · boosted 5 V out | 5 V in |
| 2 | Black · ground | Ground |
| 3 | Yellow · GPIO32 receives | Radar TX |
| 4 | White · GPIO33 transmits | Radar RX |

The board uses 3.3 V serial logic. U1 provides 3.3 V for the two 10 kΩ pull-ups. R1 and R2 are 47 Ω series resistors. D2 is transient protection. C5 adds 22 µF nominal capacitance on 5 V. There is no reverse-polarity protection, input fuse or logic-level translation. Never apply 5 V to the UART pins. Use the controller as the only supply.

1. With all power removed, check electrical continuity, polarity and absence of shorts. Verify the controller output and 3.3 V pull-up rail before fitting the radar.
2. The [radar specification](https://aithinker-static.oss-cn-shenzhen.aliyuncs.com/docs/Public%20Document%20Center/Radar/rd-03/Rd-03D_V2/Specification/Rd-03D_V2_V1.0.0%20Specification-20250401.pdf) calls for 5 V with at least 200 mA supply capability and ripple within 100 mV. Typical module current is 92 mA. The [controller schematic](https://m5stack-doc.oss-cn-shenzhen.aliyuncs.com/512/Sch_M5StickC_Plus2_v0.5.pdf) shows the boost stage. A guaranteed spare current rating for this combination has not been established. Verify these requirements under a test load while Wi-Fi is active. Check the real module at startup and during transmission before relying on the combination. Stop if the voltage sags, the unit overheats or resets.
3. Test in open space before any barrier trials. Confirm X direction using a known location and check Y and distance with measured positions. Test an empty scene, then loss and restoration of the radar link. Measure runtime and mounting retention separately. The device does not compensate for placement, wall material or room geometry.

## Verification and design sources

- KiCad 10 reported zero [ERC](Checks/Electrical.rpt) or [DRC](Checks/Board.rpt) violations, no unconnected pads and no schematic parity issues. [Eight nets](Checks/Connections.txt) matched the intended mapping. The [prototype plots](Electronics/Prototype-plots.zip) need fabrication review. Standard component shapes use the installed KiCad 10 model library. Carrier export origin is 150 × 105 mm, component filter R*, C*, D*, U*. The 1.6 mm nominal board is represented with a 1.51 mm core and surface layers. The mechanical snapshot omits mask, silk and ground fill.
- [Inventor checks](Checks/Fit.txt) found 54 healthy constraints and zero interference in the installed, free-pin, exploded and tray states. [STEP re-import](Checks/Step-roundtrip.txt) found 294 closed bodies and zero reported interferences. The [mesh report](Checks/Print-mesh.txt) and [PrusaSlicer checks](Checks/Slicer.txt) cover the seven print instances.
- [Firmware build](Checks/Firmware.txt), [UART decoder](Checks/Decoder.txt) and [browser tests](Checks/Phone.txt) passed in software. No physical end-to-end link has been verified.
- [M5Stack K016-P2 instructions and dimension drawing](https://docs.m5stack.com/en/core/StickC-Plus2) cover the battery, controls and HY2.0 port. [Ai-Thinker's quick-start guide](https://aithinker-static.oss-cn-shenzhen.aliyuncs.com/docs/Public%20Document%20Center/Radar/rd-03/Rd-03D_V2/Support/Rd-03D_V2quick_start_guide.pdf) describes serial modes and the coordinate format in sections 3.5 and 3.6. [KiCad library license](https://www.kicad.org/libraries/license/) covers standard component models.

