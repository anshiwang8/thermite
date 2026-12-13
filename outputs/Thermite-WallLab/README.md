# Thermite Wall Lab

**Waiting for hardware?** Open the [offline lab](Practice.html) to compare 20 to 60 second measurements, test the Wi-Fi rule and inspect 16 simulated radar conditions. It runs locally in a browser. [Read the software test report](Verified.md) for the frozen models and their limitations.

**Test motion with the existing radar first.** For an object that stays still, use a radar with raw echo output if you can work from only one side. The lower-cost alternative uses the Wi-Fi radio already in V4 with a stationary laptop across the partition.

| Task | Equipment | What a positive means |
|---|---|---|
| Detect movement | Original V4 and `radar` | A persistent track in a forward gate. The sensor cannot determine which side of the partition produced it. |
| Detect an object left in place | Optional StickC-Plus2 firmware and `Start.cmd` | The fixed Wi-Fi path resembles its state with the object present. Both endpoints must stay still. |
| Test a stationary object from one side | [Raw radar guide](Radar.md) | A persistent echo change from a previous measurement at the same mount. |
| Inspect a scene without an earlier baseline | [Lateral scan](Radar.md#no-previous-baseline) | Reflectivity varies across positions. A stud can do that too. |
| Review the evidence without hardware | [Research and results](Research.md) and [measured scan example](Rebar.html) | Public measurements and separate simulations. No physical Thermite detection test has been run. |

Use only in a controlled space with permission from everyone affected. No result can clear a room, identify a person or certify life signs. Read [radio use](Research.md#radio-use) before selecting equipment.

## Laptop setup

Open PowerShell in this folder. This workspace already has Python with NumPy. Run the tests before disconnecting from the internet.

```powershell
$py = "$HOME\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
& $py -B -m unittest -v
```

On a different Windows machine with Python 3.11 and its launcher, use a local environment.

```powershell
py -3.11 -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements.txt
& $py -B -m unittest -v
```

The [20 tests](Tests.txt) use generated inputs and saved models and features. No controller, transmitters or network are needed. Run `& $py frozen.py` for a simulated placement and removal or `& $py qualify.py` to repeat the stress tests. In the following examples, use a new output name per trial.

## First test with the existing radar

Follow the original [V4 instructions](../Thermite-V4/Readme.md) for wiring, supply checks and firmware. The laptop uses the current local `/state` endpoint with no firmware change. Connect it to **Thermite-XXXX** in place of the phone. Accept the local connection without internet. Each command gives 15 seconds to settle before recording 20 seconds. Set up each named condition before running its command.

```powershell
& $py walllab.py radar trials/open-walk-01.json
& $py walllab.py radar trials/wall-empty-01.json
& $py walllab.py radar trials/wall-far-walk-01.json
& $py walllab.py radar trials/wall-near-walk-01.json
```

Start with 1 m and 2 m from the sensor along its normal. The default Y gate is 0.5–3.5 m in reported coordinates. Set `--low` and `--high` in millimetres to change it. Keep other people clear during trials. Test both orientations, starting with the 44 mm dimension vertical as drawn by Ai-Thinker. Support the assembly on a fixture. The [physical trial plan](Research.md#physical-trials) tests leakage around the wall and rear sensitivity.

**TRACK** requires a report in at least half the polls in three of four successive half-second windows. A speed of zero is allowed. The result file contains window votes and a fraction, with no coordinate history. **NO_EVIDENCE** means the rule did not fire. Missing or stale data can invalidate a trial. Lab firmware supplies a frame timestamp to screen repeated reports. Original V4 polls can repeat a frame, so count trials as the units of evidence.

## Stationary objects with the Stick and laptop

The optional Lab image is for the **M5Stack StickC-Plus2 K016-P2**. It retains the V4 phone map and adds `/csi` for the laptop. This test works independently of the radar and can be attempted with the harness unplugged. Use one hardware configuration throughout.

1. Back up the controller. Disconnect the four-wire harness before connecting USB-C. Installing firmware replaces the running program. The V4 source and image remain separate. See [M5Stack's controls](https://docs.m5stack.com/en/core/StickC-Plus2).
2. Open [Firmware](Firmware/platformio.ini) in PlatformIO and choose Upload for the actual controller port. Alternatively use the [combined binary](Firmware/WallLab-K016-P2.bin) at offset **0x0** with esptool 4.5.1. It contains the bootloader, partition table and application. Check [the hash](Firmware/Build.txt). No controller was flashed here.

For a source build from this workspace use the following commands. Substitute the correct port for COM7 before uploading.

```powershell
$env:PLATFORMIO_CORE_DIR = (Resolve-Path ..\..\work\pio).Path
& ..\..\work\venv\Scripts\pio.exe run -d Firmware
& ..\..\work\venv\Scripts\pio.exe run -d Firmware -t upload --upload-port COM7
```

3. Disconnect USB for battery operation. Hold C over two seconds to boot. Join the displayed **T-Lab-XXXX** network on the laptop. Button A restores the credentials. Use only one client and close the phone page. Keep the password private. HTTP is local and unencrypted.
4. Fix the Stick on one side of the wall and the laptop on the other. Lock the laptop lid angle. Start with a large metal baking sheet on a nonmetal stand between wall and laptop, at least 0.5 m from either radio. Leave the stand in both conditions. Keep doors, fans and people unchanged. Success with metal will not imply sensitivity to small plastic items.
5. Run `& $py walllab.py csi pilot.npz`. This requires fresh 2.4 GHz 802.11g/n channel samples. If invalid, check the connection, firmware, single-client limit and link stability. The ESP32 radio path still requires a hardware trial.
6. Double-click **Start.cmd** or run `& $py session.py first-wall`. Use a fresh folder. Allow about 24 minutes plus handling. Follow 40 prompts. Walk the same path on empty and placed trials. Press Enter and leave the measurement area before recording. The first 20 takes train and calibrate. The models then freeze for 10 new empty and 10 new placed trials. Results appear at the end. If interrupted, files remain. Begin a new session after a geometry change.
7. In `summary.json` and `trials.csv`, the placed group's **joint_flags** are hits. The empty group's are false alerts. Count unstable and mixed outcomes separately. Leave the object untouched for 10 minutes, then repeat without retraining.

```powershell
& $py walllab.py csi after-ten-minutes.npz
& $py walllab.py check first-wall/scene.npz after-ten-minutes.npz --examples first-wall/examples.npz
```

The laptop saves relative time, radio strength, signed channel values and features locally. It logs no password, hardware address or packet contents. The phone view continues to show only radar tracks. See [the one-sided alternative](Radar.md) and [limitations of the learned models](Research.md).
