# Thermite firmware for StickC-Plus2

This build uses the **M5Stack StickC-Plus2 K016-P2** and **Ai-Thinker Rd-03D_V2**. The controller provides its own Wi-Fi network. It can show local readings without a phone. The device needs no cloud service or mobile app.

![Tested display layouts with synthetic input](../Engineering/Readout.png)

## Try the phone page without a device

Open [Phone-preview.html](../Phone-preview.html) locally. Select a simulated input to compare three slots, the vendor example, zero slots, a stale report, a damaged frame, a filtered report and Wi-Fi loss. The preview makes no device requests. The flashed page contains only the live reader.

## Install on the correct controller

Flashing replaces the installed application. The merged file writes through the partition and settings regions. Save anything needed from the controller before installation. There is no need to perform a separate erase. Never use this image on the original StickC, StickC-Plus, StickS3 or a different ESP32 board.

1. With USB disconnected, switch off the module and disconnect the HY2.0 lead at the Stick. Connect only the Stick to a computer by a USB-C **data** cable. Check the board model and identify its actual serial port.
2. Choose one of the two installation paths below. Commands assume a terminal in the Firmware folder. Replace the example COM7 with the actual controller port.
3. After installation, disconnect USB, switch off and reconnect the checked four-wire lead. Inspect polarity and confirm the [bench power checks](../Electronics/README.md). Use the Stick's integrated battery for operation.

**Merged image.** [Thermite-V5-K016-P2.bin](Thermite-V5-K016-P2.bin) is the complete ESP32 image at **offset 0x0**. It includes the bootloader at 0x1000, partition table at 0x8000, boot selection data at 0xE000 and app at 0x10000. Never write this combined file at the application address. With Python and [esptool 5](https://docs.espressif.com/projects/esptool/en/latest/esp32/esptool/basic-commands.html) installed, verify the image and compare its SHA-256 with [Image.txt](../Checks/Image.txt) before the write.

```powershell
python tests/image.py
python -m esptool --chip esp32 --port COM7 write-flash 0x0 Thermite-V5-K016-P2.bin
```

With [esptool 4](https://docs.espressif.com/projects/esptool/en/release-v4/esp32/esptool/basic-commands.html), use `write_flash` as the command name instead.

**Source build.** [platformio.ini](platformio.ini) pins Espressif32 6.10.0, M5Unified 0.2.7 and M5GFX 0.3.1. The generic `m5stick-c` PlatformIO target follows [M5Stack's setup for K016-P2](https://docs.m5stack.com/en/core/StickC-Plus2). The board profile uses a 4 MB flash layout. The program selects the Plus2 board fallback and asserts GPIO4 for battery hold.

```powershell
pio run -e thermite
pio run -e thermite -t upload --upload-port COM7
```

The first command only builds. The second programs hardware. No hardware programming was performed during package verification. The [build hook](normalize_build.py) replaces local source directory prefixes in compiler diagnostics and debug data. Two builds in different directories on the same host produced [identical binaries](../Checks/Rebuild.txt). Different compiler or framework versions may produce another hash.

## Power, join and read

- On battery, hold **C** for more than 2 seconds to turn on. Hold C for more than 6 seconds to power off with USB disconnected. An unlit screen alone does not mean power is off.
- Tap **A** for the Wi-Fi QR code, SSID and key. Scan with the phone's camera or select the displayed Thermite network and enter its key. Choose to stay connected if the phone reports no internet. Open **[http://192.168.4.1](http://192.168.4.1)** in the browser. Use plain HTTP on this local link.
- Tap **A** again to hide the credentials. They hide automatically after 30 seconds. Each restart generates a new SSID suffix and key. There is one Wi-Fi client slot. The phone and a laptop cannot use it at once. The network remains active when the display goes dark.
- Tap **B** to wake the position screen or switch between position and diagnostics. Those pages sleep after 45 seconds without input. Local status remains available if the Wi-Fi service fails. A controller voltage reading is not a state-of-charge estimate.
- To change mode, wait for a fresh report on the live or diagnostics page. Hold **B** for 2 seconds, release, use B to choose **Multi** or **Single**, then tap **A** to apply. Hold B again or wait 10 seconds to cancel. The menu also cancels if the report expires. A is the front key. B is the side function key.
- The module defaults to single target according to the [V2 quick start, section 3.5](https://aithinker-static.oss-cn-shenzhen.aliyuncs.com/docs/Public%20Document%20Center/Radar/rd-03/Rd-03D_V2/Support/Rd-03D_V2quick_start_guide.pdf). The firmware leaves the existing mode alone at boot. It reports the last acknowledged command in this session, and does not assume its value after restart. A failed or timed-out command leaves mode unknown. Wait for new reports and inspect the lines before retrying. No command is sent by the phone.

## Understand a report

**Slot** is an output position in the radar packet. It is not an identity. Zero velocity is allowed and does not establish stationary-person sensitivity. The V2 supports up to three slots. Measure **X** laterally and **Y** forward from the radar. The Stick shows raw axes to 0.1 m. The phone shows two decimal places for the reported coordinates. Rounding and display precision do not describe radar accuracy.

Move a known test target left and right. If the view needs the opposite sign, use **Mirror X** on the phone. It changes only the local plot and table. The unit button switches metres and feet. **Fit** adjusts the plotted radius without changing the sensor. Negative velocity means approaching. The reported cell size appears in diagnostics.

| Display or state | Interpretation |
|---|---|
| Live with slots | An accepted V2 report is less than one second old. |
| No reported targets | An accepted report contained three all-zero slots. This cannot establish vacancy. |
| Waiting or expired | No initial report, an interrupted stream, or a repeated frame sequence on the phone. Positions are cleared. |
| Check report | At least one occupied slot was at the origin, behind the sensor, beyond the 8 m plotting limit or had zero resolution. The entire report is hidden. |
| Frame or UART error | An incomplete or malformed packet, serial fault or overrun was identified. Check the hardware, timing and sensor revision. |
| Changing mode or resuming | Coordinates are hidden through the command sequence until a new report arrives. |
| Device offline | Phone communication failed. Verify the network and key. The page retries automatically. |

## Interface

Read-only `GET /state` on the local network returns JSON. The added field `frame` mirrors `seq` so the WallLab radar reader can discard repeated polls. The V4 fields `ok`, `age`, `mv` and `targets` remain available for the existing radar reader. Age is in milliseconds. 4294967295 means no time is available. Voltage is in millivolts and zero means unavailable. Each tuple contains slot number, signed X in millimetres, signed Y in millimetres and signed speed in centimetres per second. `cell` contains the corresponding resolution in millimetres.

```json
{"ok":true,"age":22,"mv":3890,"seq":1,"frame":1,"status":"live","mode":"unknown","cmd":"none","bad":0,"rejected":0,"errors":0,"ttl":1000,"targets":[[1,-782,1713,-16]],"cell":[330]}
```

This example uses Ai-Thinker's section 3.6 test vector and an illustrative voltage. Count fresh frames with `seq`, which increments on accepted UART frames only. `bad`, `rejected` and `errors` count detected framing problems, filtered frames and serial faults. The protocol has no payload checksum. Plausible corrupt data can pass. `cmd` reports none, pending, ack, nack, timeout or uart. HTTP is local and read-only. The Wi-Fi key controls access and there is no separate web login. Do not share credentials or bridge this service to another network.

## Bench utility

With a laptop as the sole client, [bench.py](bench.py) uses Python 3.9 or later and the standard library. It polls only the controller's fixed address and prints summary counts, interruptions and first, last and lowest reported battery voltages. It does not save coordinates or send configuration commands. The live test is optional and requires the real assembly.

```powershell
python bench.py --self-test
python bench.py --live --seconds 60
```

Run [the physical validation procedure](../Engineering/Validation.md) before relying on the readings. See [verification](../Checks/README.md) for the host test build instructions.
