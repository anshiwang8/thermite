# What was checked

All results are from geometry, file inspections, a slicer, compilers, simulated inputs or a desktop browser. No wall load, powered measurement, live radar data, device flash or battery discharge is represented. Use the [physical checklist](../Engineering/Validation.md) and [blank bench record](../Engineering/Bench-record.csv) for the real prototype.

## Access and fit

Use [verify.py](verify.py) to compare the extracted files with the supplied SHA-256 inventory. The check detects accidental changes. Added files such as new builds are ignored.

| Evidence | What to look for |
|---|---|
| [Inventor assembly](Assembly.txt) and [Desktop reopening](Desktop-open.txt) | The installed geometry, pin travel, separated view and bench tray resolved without reported interference. A fresh session found 16 local references and opened all 12 design views. |
| [STEP reopening](STEP-roundtrip.txt) | The exported assembly imports as 33 occurrences and 330 closed solid bodies. |
| [Service motion](Service.txt) | Independent module removal, driver and button access, plug withdrawal and USB-C approach. The moving groups are unplugged. |
| [Radar fit](Tolerance.txt) and [keeper alignment](Registration.txt) | Four thicknesses, each at 475 sampled board poses, plus a bound on relative movement within the four nominal locating pockets. Component envelopes are estimates. |
| [StickC fit](Controller.txt) | 2,873 placements of the controller in the sled. Includes movement limits from the cover and sled screw patterns and enlarged plug gauges. |
| [Latch travel](Latch-motion.txt) | A geometry check with the latches displaced. A straight pull with locked hooks is the control. No material or wall load was modeled. |
| [Service viewer](Viewer.txt) | Desktop browser rendering, controls, small and large layouts and static fallbacks. |

## Printed parts

| Evidence | What to look for |
|---|---|
| [Paper template](Paper.txt) | Full-size reference coordinates read from the exported PDF. Validate the scale bars on paper. |
| [Solids](Print-solids.txt) and [plates](Plates.txt) | Volume, orientation and bed contact for 13 printable meshes. The 10 parts on the plates match their STL triangles. Three thickness alternatives are separate. |
| [Slicing](Slicing.txt) and [critical paths](Critical-paths.txt) | A 0.40 mm nozzle and 0.20 mm layer profile produced paths to the expected heights. The rings, recesses and contact steps were checked layer by layer. No machine-specific G-code is supplied. |

## Electronics

| Evidence | What to look for |
|---|---|
| [ERC](Electrical.rpt) and [DRC](Board.rpt) | KiCad 10.0.8 on a clean copy. Includes footprint, schematic parity, all track errors and refilled zones. The native reports list default ignored categories. |
| [Netlist](Connections.txt) and [drills](Drills.txt) | Nine nets including the unused regulator pin and 41 terminal assignments. Check the purchased lead order separately. |
| [Placement](KiCad-placement.txt) | The 302 electronics bodies agree with the mechanical references by transformed bounds and volume. This is a positioning test. |
| [Fabrication files](Plots.txt) | Geometry data in the prototype Gerbers and drill files compared to a clean KiCad export. |

To repeat the native checks from the Electronics directory in PowerShell, put the KiCad 10 command line tool on the PATH and run the following in a working copy.

```powershell
kicad-cli sch erc --exit-code-violations --severity-all -o recheck-erc.rpt Thermite.kicad_sch
kicad-cli pcb drc --exit-code-violations --severity-all --all-track-errors --schematic-parity --refill-zones -o recheck-drc.rpt Thermite.kicad_pcb
```

## Firmware and phone

| Evidence | What to look for |
|---|---|
| [Build](Firmware.txt), [repeat build](Rebuild.txt) and [image](Image.txt) | Two source directories, the same toolchain, matching bootloader, partitions and application. The merged image contains the live HTML. |
| [Decoder](Decoder.txt) | Vendor example, signed coordinates, rejection, timing, controls, command faults and 10,000 recoveries from random bytes. |
| [Display](Display.txt) | 4,608 layouts with the font bytes and QR code encoder used for the device. Forty synthetic captures decoded, including rotations and oblique views. |
| [Phone](Phone.txt) | The actual live page against simulated HTTP in Chrome, including unavailable data, unit conversion, connection interruptions and recovery. The offline preview is separate. |
| [Bench utility](Bench.txt) and [compatibility](Compatibility.txt) | Synthetic inputs for the diagnostics utility and the separate WallLab radar reader. No measurements of target sensitivity. |

### Repeating the software checks

Use the Firmware directory in a working copy. Leave assertions enabled. The two Python commands below need Python 3.9 or later and the standard library. The last command uses PlatformIO to rebuild the board firmware without programming a controller.

```powershell
python tests/image.py
python bench.py --self-test
pio run -e thermite
```

For the host decoder use a C++11 compiler. The phone test requires Python Playwright and locally installed Google Chrome. It runs against the decoder's generated test frames. No live access point is used.

```powershell
c++ -std=c++11 -Wall -Wextra -I src tests/decoder.cpp -o decoder.exe
.\decoder.exe
python tests/phone.py .\decoder.exe
```

A second test path uses Zig 0.13.0 and Node 24 with WASI. This exercised 32-bit WebAssembly and produced the same 11 JSON fixtures as the native test. Node may report an experimental WASI warning.

```powershell
zig cc -x c++ -nostdlib++ -fno-exceptions -fno-rtti -std=c++11 -lc -target wasm32-wasi -I src tests/decoder.cpp -o decoder.wasm
node tests/wasm.mjs decoder.wasm
python tests/phone.py decoder.wasm
```

After the PlatformIO build, the LCD test can use M5GFX's C encoder and the exact font data. The scan step needs NumPy, OpenCV and zxing-cpp. Run in an empty folder so that generated captures stay separate from the source.

```powershell
$fw = (Get-Location).Path
$gfx = Join-Path $fw ".pio/libdeps/thermite/M5GFX/src"
New-Item -ItemType Directory -Path screen-test
Push-Location screen-test
cc -std=c99 -O2 -c "$gfx/lgfx/utility/lgfx_qrcode.c" -o qr.o
c++ -std=c++11 -I "$fw/src" -I "$gfx" "$fw/tests/display.cpp" qr.o -o lcd.exe
.\lcd.exe --images
python "$fw/tests/scan.py" .
Pop-Location
```

See the [firmware guide](../Firmware/README.md) for the difference between building and flashing, how to connect a phone and how to interpret each screen.
