# Thermite

**[Download V5 CAD (.zip)](https://github.com/anshiwang8/thermite/raw/main/cad/Thermite-V5-CAD.zip)** · [V5 STEP model](https://github.com/anshiwang8/thermite/raw/main/outputs/Thermite-V5/CAD/Thermite-V5.step) · [Browse CAD for V1–V5](cad/)

**Can a small, battery-powered radar mounted on drywall report motion on the other side, and how can I tell when its readings are misleading?**

I'm building Thermite to answer that question. The goal is a removable device that I can place against a test panel, read on its own screen, and inspect from a phone without a cloud service. I want to compare what the radar reports with what an observer knows happened in the room. A second experiment asks whether a person standing still or an object left in place needs a different kind of sensor.

**Current status — V5 is a digital prototype.** The enclosure, circuit board, firmware, phone interface and offline simulator are here. The hardware has yet to be fabricated, powered and tested together. Through-wall detection, range, accuracy, battery life and mounting strength are all open questions.

![Thermite V5 assembly showing the enclosure, radar and removable controller](outputs/Thermite-V5/Assembly.png)

[V5 hardware guide](outputs/Thermite-V5/README.md) · [Room simulator](outputs/Thermite-Studio/README.md) · [Wall Lab results](outputs/Thermite-WallLab/Verified.md) · [Physical test plan](outputs/Thermite-V5/Engineering/Validation.md)

## Try it without hardware

Download a package below, extract it, and open the indicated file locally. GitHub's file viewer displays HTML source. The demos run offline and need no controller or account.

| Download | Open | What to try |
| --- | --- | --- |
| [Thermite Studio](https://github.com/anshiwang8/thermite/raw/main/outputs/Thermite-Studio.zip) | `Simulator.html` in Chrome or Edge with WebGL 2 | Compare a room with its simulated radar reports. The [captioned walkthrough](outputs/Thermite-Studio/Walkthrough.mp4) is also in the ZIP. |
| [V5 design package](https://github.com/anshiwang8/thermite/raw/main/outputs/Thermite-V5.zip) | `Explore.html` and `Phone-preview.html` | Lift the controller sled in the 3D model, then compare a fresh report, a damaged frame and a lost connection on the phone. |
| [Wall Lab verified package](https://github.com/anshiwang8/thermite/raw/main/outputs/Thermite-WallLab-Verified.zip) | `Thermite-WallLab/Practice.html` | Explore how measurement duration, signal strength and changes in the surroundings affect the results. |

**A useful first experiment** is to load the four-person scene in Studio. Switch from **Multi** to **Single**. The room still contains four people, while the display falls from three reported positions to one. Next, compare **No tracks through panel** with **Interrupt the stream**. Both can leave a blank map. Only the first has a fresh report saying the radar returned zero tracks.

![Studio showing the simulated room, radio paths and phone readouts](outputs/Thermite-Studio/Preview.png)

## How V5 works

The wall-facing **Ai-Thinker Rd-03D_V2** is a 24 GHz radar module. Its onboard processor turns echoes into tracking reports. A custom carrier connects it to an **M5Stack StickC-Plus2 K016-P2**, which supplies power, reads the serial data, drives the display and hosts a local Wi-Fi network.

```text
Rd-03D_V2 radar ── serial reports via carrier ──► StickC-Plus2
                                                  ├── onboard display and buttons
                                                  └── local Wi-Fi, one client
                                                       ├── phone map
                                                       └── or laptop running Wall Lab
```

The firmware checks incoming frames and exposes the latest status through a read-only [`GET /state` endpoint](outputs/Thermite-V5/Firmware/README.md#interface). The phone plots the reported lateral and forward coordinates and lists each slot's speed. The display clears stale positions after one second. The user can change tracking mode on the controller and check whether the radar acknowledged it.

The radar can report up to three positions, called **slots**. A slot can disappear, swap with another or reflect motion on the operator's side of the panel. Slot numbers do not establish identity, and a count of slots cannot establish how many people are present.

### Why the design changed

| Revision | Main change |
| --- | --- |
| [V1](cad/v1/Readme.md) | Tested the enclosure concept in CAD with an LED indicator board and a snap-on wall plate. |
| [V2](cad/v2/Readme.md) | Introduced the press-on drywall plate, loading tray and pin fit sample around the indicator board. |
| [V3](outputs/Thermite-V3/Readme.md) | Put the radar in a printable enclosure with a carrier, external power and a wired connection to a host. |
| [V4](outputs/Thermite-V4/Readme.md) | Added the StickC-Plus2, battery operation and a local phone map. The stacked layout made it harder to reach the radar. |
| [V5](outputs/Thermite-V5/Engineering/Changes.md) | Moved the radar, carrier and controller side by side so each module can be serviced independently. Added a removable dock, a controller sled and several keeper sizes for different board thicknesses. |

The docked V5 model measures **126 × 98 × 28.6 mm**, excluding pin tips. The extra width buys space for the connectors and access to the controls. Each revision has its own matching parts, board and wiring.

## What the experiments can tell us

Thermite separates three questions that can look similar on a screen.

| Question | Evidence available here | Limit |
| --- | --- | --- |
| Does the controller handle radar reports correctly? | The [firmware tests](outputs/Thermite-V5/Checks/README.md) and Studio run synthetic reports through the V5 decoder, including dropped and damaged data. | A correct decoder cannot recover a target the sensor missed. |
| How might a partition change an echo? | [Studio](outputs/Thermite-Studio/README.md#inspect-radar-waves) models transmission through layers and reflections from the floor and rear wall. | The calculation runs independently of the simulated tracks. Changing the wall changes the predicted echo, with no measured link to detection probability. |
| Could a different signal reveal a stationary person or object? | [Wall Lab](outputs/Thermite-WallLab/README.md) compares public ultra-wideband radar recordings, Wi-Fi channel measurements and synthetic echo changes. | The V5 tracking interface lacks the raw X4M200 radar samples used by the human-presence model. The Wi-Fi experiment requires a second fixed endpoint and separate firmware. |

For example, the Wall Lab peak rule flagged **47 of 49 occupied recordings** and **2 of 12 empty recordings** in a held-out set from the University of West Attica. Those were recorded with an **X4M200** radar. The two misses and two false alerts are reasons to keep both kinds of error visible. These figures cannot be used as V5 accuracy estimates.

The [test report](outputs/Thermite-WallLab/Verified.md) includes the recording split, false alerts, inconclusive cases and reproduction commands. The [research notes](outputs/Thermite-WallLab/Research.md) link to the original datasets. [Studio credits](outputs/Thermite-Studio/Credits.txt) identify the recordings, 3D assets, libraries and fonts.

## Explore the engineering files

Start in [`outputs/`](outputs/) for the complete packages and their editable sources. Keep the sibling folders together when rebuilding across projects.

| Area | Files |
| --- | --- |
| Mechanical design | [Inventor 2027 assembly](outputs/Thermite-V5/CAD/Thermite-V5.iam), [neutral STEP](outputs/Thermite-V5/CAD/Thermite-V5.step), [fit dimensions](outputs/Thermite-V5/Engineering/Fit.md) and [service drawing](outputs/Thermite-V5/Engineering/Service.png) |
| Printing | [Full-size fit sheet](outputs/Thermite-V5/Print/Full-size-fit.pdf), [3MF plates and assembly guide](outputs/Thermite-V5/Print/README.md) and [individual STLs](outputs/Thermite-V5/Print/Parts/) |
| Electronics | [KiCad 10 project](outputs/Thermite-V5/Electronics/Thermite.kicad_pro), [schematic](outputs/Thermite-V5/Electronics/Schematic.pdf), [parts list](outputs/Thermite-V5/Electronics/Parts.csv) and [power checks](outputs/Thermite-V5/Electronics/README.md) |
| Embedded software | [PlatformIO project](outputs/Thermite-V5/Firmware/), [source](outputs/Thermite-V5/Firmware/src/), [controls and protocol](outputs/Thermite-V5/Firmware/README.md) and [display examples](outputs/Thermite-V5/Engineering/Readout.png) |
| Simulation and analysis | [Studio source and build instructions](outputs/Thermite-Studio/Source/README.md), [Wall Lab Python tools](outputs/Thermite-WallLab/) and [saved evaluation results](outputs/Thermite-WallLab/ResultsV2/) |

[`work/`](work/) contains the original CAD automation, board generation, rendering scripts, assets and design iterations. [`tmp/walllab/`](tmp/walllab/) holds the lab packaging scripts. Some development scripts reference the original Windows environment or regenerate files in place. Use a separate working copy for those scripts. The earlier `Thermite-WallLab.zip` is retained for project history.

## Run the offline checks

From a clone, use Python 3.11 or newer with NumPy for Wall Lab and Node.js for the Studio calculation. These PowerShell commands use the packaged simulator and leave the controller untouched.

```powershell
git clone https://github.com/anshiwang8/thermite.git
cd thermite
python -m venv .venv
$py = (Resolve-Path .venv/Scripts/python.exe).Path
& $py -m pip install -r outputs/Thermite-WallLab/requirements.txt

& $py outputs/Thermite-V5/Checks/verify.py
Push-Location outputs/Thermite-V5/Firmware
& $py tests/image.py
& $py bench.py --self-test
Pop-Location

Push-Location outputs/Thermite-WallLab
& $py -B -m unittest -v
Pop-Location

Push-Location outputs/Thermite-Studio
node Source/physics-test.mjs
Pop-Location
```

The checks cover the V5 file inventory, firmware image, bench utility, 20 Wall Lab tests and Studio's radio calculations. The original recording archives are only needed for [full dataset replay](outputs/Thermite-WallLab/Verified.md#reproduce-the-checks). See the [verification index](outputs/Thermite-V5/Checks/README.md) for the C++ decoder, phone, display and board checks.

## What I want to test next

1. **Build and measure one V5.** Check the purchased parts against the fit sheet, test the printed samples, and verify power and communication on the bench. Test the dock separately with an inert load.
2. **Establish an open-air baseline.** Compare reports against marked positions and an independent observer's log. Include an empty scene, still intervals and movement on the controller side.
3. **Repeat with a known drywall panel.** Keep the positions and timing the same. Record misses, false alerts, position errors and interrupted trials separately in the [bench worksheet](outputs/Thermite-V5/Engineering/Bench-record.csv).
4. **Decide whether tracking reports are enough.** If stationary sensing requires raw echoes, evaluate a sensor that exposes them before revising the PCB and enclosure.

Use the [physical validation checklist](outputs/Thermite-V5/Engineering/Validation.md) in an authorized test space with consenting participants. **A blank map cannot establish that a room is empty.** Do not use Thermite for rescue, evacuation or other safety decisions.
