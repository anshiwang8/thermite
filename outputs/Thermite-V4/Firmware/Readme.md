# Thermite V4 controller

Use the **M5Stack StickC-Plus2 K016-P2** only. The original StickC and StickC Plus use different hardware. The [manufacturer](https://docs.m5stack.com/en/core/StickC-Plus2) lists the Arduino build target and power controls. The supplied firmware uses the documented m5stick-c PlatformIO target with a 4 MB flash layout on the 8 MB Plus2. The remaining flash is unused.

Back up anything you need on the controller. Flashing replaces its application and may change existing settings. Disconnect the four-wire sensor harness and use a USB-C data cable. Select only the intended controller. No hardware was flashed during design.

## Build from source

Open this directory containing platformio.ini in PlatformIO. Choose the thermite environment and Build, then Upload. The command-line equivalents from this directory are `pio run` and `pio run -t upload`. If several serial devices are connected, use the correct port with the `--upload-port` option. The pinned dependencies are listed in platformio.ini.

## Prebuilt image

[Thermite-K016-P2.bin](Thermite-K016-P2.bin) is a merged ESP32 image for address **0x0**. It includes the bootloader, partitions, boot selection data and application. Do not use it as an application-only update. [Build and hash](../Checks/Firmware.txt) records the file's SHA-256 and application checksum. As an alternative to uploading a source build, the following command uses esptool 4.5.1 with COM7 shown as an example. Substitute the controller's actual port.

```powershell
python -m esptool --chip esp32 --port COM7 --baud 460800 write_flash 0x0 Thermite-K016-P2.bin
```

## What to expect

The screen should show a network name, a new password and 192.168.4.1. Join the local Wi-Fi network from the phone, then open **http://192.168.4.1/**. With the sensor unplugged, the browser should show **No radar data**. Before attaching the sensor, turn off power, disconnect USB and complete the [power checks](../Readme.md#Wiring-and-bench-checks). Press the front A button to restore the network details for 45 seconds.

GPIO4 holds power. GPIO32 is RX and GPIO33 is TX at 256000 baud, 8N1. The code listens to normal Rd-03D_V2 reports and sends no configuration commands. It retains one snapshot in RAM. An invalid header or trailer triggers resynchronization. The format has no payload checksum. A valid frame older than 1.25 seconds is withheld. The browser clears points after a failed poll or an expired feed.

The local /state endpoint sends JSON fields **ok**, **age** in milliseconds, **mv** for approximate battery millivolts, and **targets**. Each target is an array of slot, X in mm, Y in mm and speed in cm/s. Slot numbers are transient and may be reused. The board samples battery voltage at most once every five seconds while a page is polling.

## Software tests

The decoder test is a standalone C++11 program in tests/decoder.cpp. Compile it with src as the include path and assertions enabled. The phone test uses Python, Playwright and Chrome. Run `python tests/phone.py` from this directory. It intercepts requests in a disposable test browser, uses synthetic reports and saves a preview screenshot locally. The two tests exercise the decoder and browser separately. Radio performance, GPIO behavior, battery accuracy and supply capacity need an assembled device.

