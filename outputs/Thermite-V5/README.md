# Thermite V5

**A serviceable prototype for the Ai-Thinker Rd-03D_V2 and M5Stack StickC-Plus2.** The radar, carrier and controller now sit side by side. Both plugs point down. The battery and Wi-Fi are inside the purchased StickC-Plus2, which remains intact.

![Assembly overview](Assembly.png)

**[Open the offline 3D service model](Explore.html)** to orbit the assembly. Select Sled lift to move the controller, or Radar and then Wall face to inspect the active side. Scroll to zoom and Shift-drag to pan. On touch screens, use two fingers to zoom and pan. A browser without WebGL 2 displays eight static views.

## Start here

1. **Check the fit before printing the housing.** Compare the unpowered modules with the [full-size fit sheet](Print/Full-size-fit.pdf) at 100% and check both scale bars. Start with [the first print plate](Print/1-Fit-first.3mf). It contains the radar tray, 1.2 mm keeper, controller sled and three small fit samples. Follow the [print and assembly guide](Print/README.md).
2. **Match the purchased hardware.** Measure the bare radar edge, plug bodies, controller inserts and tacks. Compare your parts to the [service sheet](Engineering/Service.png) and [dimension table](Engineering/Fit.md). The 1.0, 1.4 and 1.6 mm keepers are alternatives to the 1.2 mm part.
3. **Check the electronics on the bench.** Use the [parts list](Electronics/Parts.csv), [schematic](Electronics/Schematic.pdf) and [wiring and power checks](Electronics/README.md). J1 and J2 are solder landings on the carrier. Disconnect the cables at the purchased modules for service.
4. **Try the display.** Open [the offline preview](Phone-preview.html) for synthetic examples, or use the [firmware guide](Firmware/README.md) with the StickC-Plus2. The [screen guide](Engineering/Readout.png) shows the controls.
5. **Run a supported trial.** Check operation on a bench before introducing a panel. Test the mount low over a padded surface with an inert mass first. Follow the [prototype validation checklist](Engineering/Validation.md).

## Project files

Extract the entire folder before opening the assembly or the KiCad project. To check the original files with Python 3.9 or newer, run `python Checks/verify.py` in the extracted folder. The [file inventory](SHA256SUMS.txt) covers the supplied files. Work on a copy if you want to keep that check reproducible.

| File | Purpose |
|---|---|
| [Inventor 2027 assembly](CAD/Thermite-V5.iam) | Editable printed parts, 12 views, three serviceable modules and two detachable lead models. Keep all sibling IPT files together. |
| [STEP assembly](CAD/Thermite-V5.step) | Full enclosure, mounting hardware and electronics in neutral format. |
| [KiCad 10 project](Electronics/Thermite.kicad_pro) | [Schematic](Electronics/Thermite.kicad_sch), [PCB](Electronics/Thermite.kicad_pcb), local footprints, symbols and module models. |
| [Electronics STEP](Electronics/Electronics.step) | Controller, radar, carrier and both leads at their installed spacing. |
| [Printable parts](Print/Parts) | Individual millimetre STLs, oriented for the build plate. |
| [Firmware](Firmware/platformio.ini) | PlatformIO source, host tests and [one merged image](Firmware/Thermite-V5-K016-P2.bin) for K016-P2. |
| [Verification index](Checks/README.md) | What passed digitally, how the checks were performed and what remains to be measured. |
| [Design decisions](Engineering/Changes.md) | Iterations, design assumptions and manufacturer references. |

## Operating limits

- **Prototype only.** A reported slot is a radar estimate. A fresh report with zero slots, a missing frame and a lost phone connection have different meanings. None establishes that a room is empty. Drywall performance, stationary-person detection and range behind a panel have not been demonstrated. Do not use this device for rescue, evacuation or safety decisions. Use only in a space where testing is authorized and occupants have consented.
- The antenna faces the wall in this design. The manufacturer's open-field distance is not a through-wall rating. A moving person on the controller side can also affect the result. Begin with a known target and a second observer in a controlled test.
- The printed dock uses four **steel** tacks for small holes in bare drywall. The two plastic latches retain the enclosure on the dock. The fasteners inside the enclosure do not enter the wall. No mounting load or impact rating has been established. Press at the four corner rings by hand. Do not strike the case, controller or battery.
- The assembly is **126 × 98 × 28.6 mm** docked, excluding the pin tips. The case itself is 118 × 92 × 25.6 mm. The service window is open. Keep away from water, dust, heat and impacts.
- No physical parts were printed, no board was fabricated and no hardware was flashed or powered during these checks. Actual battery runtime, startup margin, RF performance and retention remain open tests.
