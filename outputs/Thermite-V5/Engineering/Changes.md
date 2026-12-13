# What changed in V5

The retained hardware is the Rd-03D_V2 and the complete StickC-Plus2 K016-P2. The design priority is access to both modules, followed by cable clearance, battery operation and a printable, removable wall mount. The external footprint grew to allow service access. V5 is a matched set. Keep earlier housings, cables, boards and print plates separate.

## Mechanical iterations

| Finding | Revision and check |
|---|---|
| The earlier stacked layout put the controller in the way of sensor service. | Three side-by-side bays with an upright radar, 26 × 46 mm carrier and separately bolted StickC sled. A service opening exposes both controller buttons and the four sled screws. |
| Initial bay outlines and ribs conflicted with the corner load posts. | Shortened the removable inserts, shifted brace locations and repeated assembly interference analysis. |
| The first radar opening was tight beside the front IC when a small board shifted in the pocket. | Widened the aperture. A subsequent edge-support check led to end supports, two localized bearing lands and a full-width relief. |
| Two individual rails could bear on parts visible in the supplier's render. | Replaced the pair with one U-shaped keeper. The updated reference geometry exposed a 0.16 mm overlap. After shortening the stops, the limiting connector margin was only 0.02 mm in one offset case. A further trim and two side recesses left at least 0.262 mm simulated component clearance with positive contact at both ends and three keeper lands. |
| The four clearance holes still allowed the keeper to move independently of the tray. | Added four locating rings and pockets, and trimmed the three contact regions. The centred keeper now has at least 0.365 mm of rear clearance in the sampled poses. Allowing the keeper to move inside its nominal pockets leaves a computed lower bound of 0.202 mm. The [registration check](../Checks/Registration.txt) explains the assumptions. Check the printed pair before inserting the radar. |
| The supplied board thickness was unknown. | Provided matching CAD and STL keeper choices for 1.0, 1.2, 1.4 and 1.6 mm. Each was checked at 475 sampled positions, including rotation, against estimated component envelopes. |
| Early lead bends were tight. | Rerouted both pigtails, then integrated the same reference models in KiCad and Inventor. Minimum modeled bend radii are 3.25 and 3.14 mm. Cable stiffness, excess length and the ability to move a real harness are unmeasured. |
| The wall mount needed a quick way to check print tolerances. | Added a mating pair of 32 mm snap sections and a tack gauge to the first plate. A guard supports the pointed ends during assembly. Both tabs are accessible from the sides. |

## Firmware iterations

- Fresh empty reports, no initial report, damaged frames, unsupported values, UART failures and Wi-Fi dropouts now have distinct states. A one-second freshness budget removes old coordinates. No target trails are stored.
- The controller receives the UART stream independently of the display and HTTP service. Its live page uses larger position digits and the diagnostics page reports serial counters. The phone can change units, mirror the X axis or fit the distance scale without altering the radar.
- Switching between single and multi mode requires a physical hold, a choice and confirmation. The controller waits for an acknowledgement at each step. It attempts to exit configuration even if the earlier stage fails. A restart does not trigger a write.
- A host LCD simulation caught an issue where the library's per-module QR call could return a C bit mask through a C++ Boolean interface. The current code reads the packed modules explicitly, adds a quiet border and uses version 4 with Q error correction. Two decoders checked the resulting digital screens.
- The state payload keeps the original target tuple and provides both sequence field names so the WallLab radar reader can discard duplicate polls. The separate WallLab firmware and experiments are unchanged.

## Boundaries of the models

The reference PCBs, connectors, component heights, antenna markings, screw threads, controller internals, battery location and harnesses approximate purchased hardware. The custom interface board is the actual KiCad design. Do not manufacture the module models or rely on them as exact replacement drawings. A new batch of modules, cable plug or print process needs a fresh fit check.

The reference radar's initial 8 m display radius comes from an open-field typical figure. No transmission loss, obstruction, multipath or location error through drywall has been inferred from that figure. The manufacturer warns that nearby walls and moving objects behind the module can affect results. The two service recesses and simulated geometry do not constitute an RF test.

## Primary references

- [Ai-Thinker Rd-03D_V2 product page](https://docs.ai-thinker.com/en/Rd-03D_V2/index.html) and [specification, figures 3–5 and 9, sections 2 and 7](https://aithinker-static.oss-cn-shenzhen.aliyuncs.com/docs/Public%20Document%20Center/Radar/rd-03/Rd-03D_V2/Specification/Rd-03D_V2_V1.0.0%20Specification-20250401.pdf) for the board outline, installation, I/O and supply requirements.
- [Rd-03D_V2 quick start, sections 3.1, 3.2, 3.5 and 3.6](https://aithinker-static.oss-cn-shenzhen.aliyuncs.com/docs/Public%20Document%20Center/Radar/rd-03/Rd-03D_V2/Support/Rd-03D_V2quick_start_guide.pdf) for command bytes, acknowledgement frames, slot signs and the sample report.
- [M5Stack StickC-Plus2 K016-P2](https://docs.m5stack.com/en/core/StickC-Plus2) and [controller schematic](https://m5stack-doc.oss-cn-shenzhen.aliyuncs.com/512/Sch_M5StickC_Plus2_v0.5.pdf) for dimensions, port signals, power hold and the onboard battery path.
- [AP2112](https://www.diodes.com/assets/Datasheets/AP2112.pdf) and [PESD5V0S1BA](https://www.nexperia.com/product/pesd5v0s1ba) for the two integrated support components.
- [ESP-IDF random generation](https://docs.espressif.com/projects/esp-idf/en/v4.4.7/esp32/api-reference/system/random.html) for startup entropy sequencing and [Wi-Fi driver](https://docs.espressif.com/projects/esp-idf/en/v4.4.7/esp32/api-reference/network/esp_wifi.html) for local access-point setup.
