# V5 bench validation

These are proposed physical checks. No result below was measured on a real unit. Stop and correct the design if a check fails. Avoid heat, smoke, live emergency scenes and any use where a missed report, exposed pin or falling unit could injure someone.

## 1 · Fit and service with power off

- [ ] Verify the exact controller SKU, the radar marking and both cable ends. Photograph the actual pin labels for your build notes.
- [ ] Measure board width, length, bare thickness, component heights, connector shells, controller insert locations and usable thread depth. Confirm tack dimensions on the coupon. Write the results in [the blank worksheet](Bench-record.csv).
- [ ] With the sensor removed, check that the four keeper rings enter their recesses completely and the two rims sit flat without being pulled together by the screws.
- [ ] Seat the radar on both ends and both lower supports. Under magnification confirm the keeper touches only bare substrate. No rocking, pressure on packages, solder contacts or antenna, or visible board flex is acceptable.
- [ ] Fit the Stick to the loose sled. Confirm both side keys and the front button work without being held down. Verify neither mounting bolt bottoms out. Check the battery enclosure for damage before applying power.
- [ ] Complete at least one removal and reinstall of each module. The controller should pass through the cover with its lead free. The sensor comes out with the cover removed. Neither procedure should require lifting the other module or pulling a wire by its insulation.
- [ ] Confirm a real USB plug can enter and leave without forcing the shell. Disconnect the controller's four-wire lead before USB service.

## 2 · Electrical bring-up

- [ ] Follow the [wiring and power checks](../Electronics/README.md). Inspect polarity and solder, confirm 3.3 V UART compatibility and verify no independent second source is connected.
- [ ] Measure the 5 V rail at the sensor with suitable equipment during boot, phone association and continuous requests. Record minimum, maximum and peak-to-peak ripple. Check for brownouts, restarts and temperature rise. A voltage reading in the browser shows battery voltage. Measure the 5 V sensor supply separately.
- [ ] Verify that an unplugged sensor is shown as unavailable. Make cable changes with power off. Reconnect and verify a fresh empty report is distinguished from an interrupted link. Check the error counters during ordinary operation.
- [ ] Tap A and join using a phone. Compare the local X and Y with the same current raw report in metres with mirroring off. Disconnect the phone and confirm old positions disappear. Rejoin and check that a fresh frame is required.
- [ ] If multi mode is desired, use hold B, choose with B and confirm with A. Check the last command acknowledgement and resumed frame count. A connection or acknowledgement alone does not prove multi-target performance.
- [ ] Use [the bench utility](../Firmware/README.md) with a laptop as the sole client to check gaps and counter changes. Test battery operation with USB disconnected over the intended session. Record elapsed time and conditions. Stop at any abnormal heating, noise, swelling, unstable output or reset. No runtime estimate is supplied.

## 3 · Mounting trial

- [ ] Inspect latch roots and layer bonding. Check both sample halves and fit the full dock to an empty housing without pins. Verify that both hooks seat and release. Record permanent deformation or cracks.
- [ ] Use a known clear, sacrificial drywall sample with an accessible back. Keep the test low and over a padded catch. Keep hands off the exit side of the pins. Choose inert ballast matching the actual assembled mass and centre of gravity. No electronics or battery are needed for a first retention test.
- [ ] Press the four corners by hand. Check immediately for tearing, tilt, a lifting edge or a shifting pin. Record displacement and retention at intervals through the proposed use duration. Any movement, damage, cracking or loss of grip ends that trial. Use fresh material for repeats. A successful coupon does not establish a rated load.
- [ ] Guard the exposed tips when removing the dock. The pins are captive only while the housing is latched on. Do not install above people or valuables.

## 4 · Controlled sensing comparison

Use consenting participants, a known test area and a separate observer with ground truth. Keep the mount steady and route no metal or moving parts across the antenna face.

| Condition | What to compare |
|---|---|
| Clear line of sight | Check raw X sign, forward Y, update rate and approximate error against measured floor marks. |
| Empty scene | Count false reports with the operator away from both sides. Repeat with the operator moving on the controller side only. |
| Same setup with a known drywall sample | Repeat identical positions, including still and moving intervals. Keep the sensor and reference marks fixed. |
| Separate wireless or serial interruption | Confirm unavailable or stale is identified. Mark the trial invalid for sensitivity comparisons. |
| More than one moving participant | Verify multi mode was acknowledged. Check merged or swapped slots and gaps. Do not equate slot numbers with identities. |

Record each condition separately, including trials that miss. Use anonymous trial IDs. Compare valid reports to the observer's notes. A missed slot, even over a long interval, cannot rule out a person. A false return may come from movement on the controller side or a reflection. This prototype is unsuitable for determining that a room is clear.
