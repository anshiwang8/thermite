# Thermite 5A carrier

Open [Thermite.kicad_pro](Thermite.kicad_pro) in KiCad 10. The [schematic PDF](Schematic.pdf), [bare carrier rendering](Carrier.png), [assembly STEP](Electronics.step) and [parts list](Parts.csv) are included. Keep the local tables, symbol library, footprint library and Models directory beside the project. Standard passive, diode and regulator STEP files are referenced through the KiCad 10 3D model library. The neutral STEP includes those parts.

![Installed spacing in KiCad](Electronics.png)

## Wiring

The [StickC-Plus2 K016-P2](https://docs.m5stack.com/en/core/StickC-Plus2) provides compute, Wi-Fi, the built-in 200 mAh cell, charging and the 5 V supply. The [controller schematic](https://m5stack-doc.oss-cn-shenzhen.aliyuncs.com/512/Sch_M5StickC_Plus2_v0.5.pdf) shows the boost path. There is no second cell, charging circuit or external supply input on the carrier.

Both carrier landings have 1 mm plated holes at 2.50 mm pitch. **These are solder pads for flexible wires.** The square pad is 1, then count down with the THERMITE legend at the top. J1 is on the right and J2 on the left. The centre electronics board has no mating sockets for the purchased plugs. Unplug at the modules.

| Carrier pad | J1 · StickC-Plus2 HY2.0 lead | J2 · Rd-03D_V2 matching lead |
|---|---|---|
| 1 | Red, 5 V output | 5 V input |
| 2 | Black, ground | Ground |
| 3 | Yellow, GPIO32 RX | Radar TX to controller RX |
| 4 | White, GPIO33 TX | Radar RX from controller TX |

These numbers apply to the carrier only. The physical socket order can differ. Verify each conductor from its signal marking and continuity with power removed. The [radar specification](https://aithinker-static.oss-cn-shenzhen.aliyuncs.com/docs/Public%20Document%20Center/Radar/rd-03/Rd-03D_V2/Specification/Rd-03D_V2_V1.0.0%20Specification-20250401.pdf) identifies four signals. Its illustrations also show extra contacts on some renders. Use the matching lead on the purchased revision, leave any extra contacts isolated and never infer polarity from the CAD plug or color alone.

W1 connects J1 to the Stick and W2 connects J2 to the radar. [Harness-reference.csv](Harness-reference.csv) records model centreline paths in millimetres. The 1.08 and 0.90 mm insulation diameters are assumed. Minimum modeled radii are 3.25 mm for W1 and 3.14 mm for W2. Follow the actual wire's bend limit. Fit and measure on the bench before cutting. Allow a service loop, keep slack below the module bays, insulate unused ends, keep conductors off the antenna face and verify full unplug travel without pulling on a solder joint. The nominal geometry does not predict cable stiffness, fatigue or strain relief.

## Power and serial checks

- TP1 is the 5 V input from J1. TP2 is the downstream 5 V rail after R5. TP3 is the 3.3 V pull-up supply. TP4 is common ground. TP5 and TP6 are the controller's receive and transmit lines.
- R5 is a 0 Ω link. With power removed, a qualified builder can replace it with an appropriate series measurement setup to characterize the combined radar and pull-up circuit load. Never put a current meter across a supply and ground. Restore R5 for normal operation. Its reading excludes the Stick itself.
- R1 and R2 are 47 Ω series resistors. R3 and R4 are 10 kΩ pull-ups. [U1](https://www.diodes.com/assets/Datasheets/AP2112.pdf) powers only those pull-ups. Pin 4 is intentionally unused. [D2](https://www.nexperia.com/product/pesd5v0s1ba) is an input ESD clamp. There is no fuse, reverse-polarity protection or UART level translator.
- The sensor is supplied from 5 V. Section 7 of the [manufacturer specification](https://aithinker-static.oss-cn-shenzhen.aliyuncs.com/docs/Public%20Document%20Center/Radar/rd-03/Rd-03D_V2/Specification/Rd-03D_V2_V1.0.0%20Specification-20250401.pdf) calls out **3.3 V I/O**, while the threshold table on page 6 refers to VDD. Confirm the actual module's idle and driven UART voltages and input thresholds before connecting the ESP32. Stop if either end is incompatible. Never apply a 5 V logic signal to the Stick's GPIO.
- Sensor UART settings are 256000 baud, 8 data bits, no parity and 1 stop bit. The [V2 quick start](https://aithinker-static.oss-cn-shenzhen.aliyuncs.com/docs/Public%20Document%20Center/Radar/rd-03/Rd-03D_V2/Support/Rd-03D_V2quick_start_guide.pdf) gives the frame and command formats. Use the V2 model specifically. Other Rd-03 variants can use different framing.

## First power-up

1. Disconnect USB, the Stick and the radar. Inspect the carrier for bridges and solder balls. Confirm component orientation, ground continuity, R5 installation, absence of rail shorts and the pin map above. Verify all lead assignments directly at both ends.
2. Charge and program the controller separately. Disconnect USB. Confirm the battery-powered HY2.0 output polarity and voltage before connecting the unpowered carrier. With just the carrier attached, check the rails. Turn off before attaching W2. Use one power source only. Keep external supply voltage off all test pads.
3. With the radar attached, use suitable measurement equipment to inspect TP2 relative to TP4 during startup, Wi-Fi association and repeated phone requests. The sensor maker specifies 5 V, a source capable of over 200 mA peak and ripple below 100 mV. A typical 92 mA module figure does not include the controller or guarantee peak-current margin. Verify at the radar connector as well as the board. Check for resets and abnormal heating.
4. If the rail sags, UART levels are wrong, ripple is excessive or a component becomes hot, power down and correct the board or supply before further testing. Do not add a second 5 V source in parallel. The integrated boost supply and simultaneous Wi-Fi load need measurements on the actual Stick.
5. Confirm live frames before fitting the faceplate. Repeat the check after closing it. [Firmware instructions](../Firmware/README.md) describe link states and the optional bench utility.

## Design files and plots

The copper board is 26 × 46 mm. The four 2.6 mm non-plated holes use a 19 × 38 mm pattern. The two 3D assemblies attached to J1 and J2 are positioned using the housing datum. Changing a landing or rotating a footprint also changes the mechanical reference. Recheck cable placement if the PCB is edited.

The [prototype plots](Prototype-plots.zip) include copper, mask, silkscreen, top paste, outline and separate plated and non-plated drill files. Inspect them against the chosen fabricator's stack and rules before ordering. The [DRC](../Checks/Board.rpt), [ERC](../Checks/Electrical.rpt), [connections](../Checks/Connections.txt) and [registration check](../Checks/KiCad-placement.txt) are digital checks. No fabricated circuit has been validated.
