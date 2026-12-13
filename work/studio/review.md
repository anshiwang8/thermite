# Thermite V5 room simulator

Open [Simulator.html](Simulator.html) in Chrome or Edge with WebGL 2 enabled. It runs offline. The captioned [1080p walkthrough](Walkthrough.mp4) pauses the two-person scene at 25 seconds for a five-second look at interference, then holds the final result for four seconds.

The first five seconds show the installer lifting, pressing and releasing the assembly. The next 40 seconds compare the room, the radio model and two separate phone data streams. Drag to orbit, scroll to zoom or use the camera buttons. Press Space to pause. **View result** jumps to the completed sample. **Export run** saves 401 time points including the endpoints and the final scores.

## Inspect radar waves

After placement, keep **Waves** on and choose a room view. Cyan crests travel into the room, amber echoes travel back, and violet paths reflect off the wood floor or the rear wall. The motion is slowed, the spacing is enlarged and the brightness range is compressed to make weak paths visible. Use the numbers for quantitative comparisons.

1. Pause the two-person scene at **00:12**. Choose **Inspect**. The default reflector, P1, is the walking person. Person labels refer to the simulated room. They do not identify V5 tracking slots.
2. Turn off both reflections. Interference falls to **0 dB** because only the direct path remains. Switch the paths back on separately. The table gives the one-way distance, extra geometric flight time and phase relative to the direct path at the selected frequency.
3. Compare the air reference, single or double drywall and concrete. The power bar covers one wall crossing. Direct echo loss covers two. At the default 24.125 GHz, the 00:12 direct path loses **12.40 dB** across both crossings. The two reflected paths together add **2.45 dB** relative to that weakened echo, leaving **−9.95 dB** relative to an unobstructed direct path. These values are examples from the model.
4. Choose **Local interference**. Each sample moves the selected point 0.5 mm across an 80 × 20 mm horizontal patch. The centre is the current position. The top edge is farther into the room. Amber indicates a weaker echo and green a stronger echo. Colour saturates at ±6 dB. Hover to see the calculated value. The default 00:12 patch varies from **−4.37 to +3.28 dB**. Switch to **Frequency response** to see how the same paths add or cancel across the band.
5. **Export run** uses the current wall, person, frequency and reflection switches across the complete scene. Sample time starts at the end of placement, so 00:12 is CSV time 7.0 s. The `rf_` fields include those settings, incidence angle, geometric delay, direct wall loss, interference, net change, reflected power fraction and excess delays. Empty scenes show a reference wall echo and use perpendicular incidence for wall calculations. Person-specific fields are blank.

### Assumptions and limits

The [Ai-Thinker Rd-03D V2](https://docs.ai-thinker.com/en/Rd-03D_V2/index.html) uses 24 GHz FMCW radar. The frequency control samples the [specified operating band](https://aithinker-static.oss-cn-shenzhen.aliyuncs.com/docs/Public%20Document%20Center/Radar/rd-03/Rd-03D_V2/Specification/Rd-03D_V2_V1.0.0%20Specification-20250401.pdf) from 24.000 to 24.250 GHz. The simulator calculates a narrowband response at each frequency independently. It assumes a centre frequency of 24.125 GHz, corresponding to a 12.43 mm wavelength in air. Actual chirps, antenna patterns and receiver processing have not been measured.

All partition options span 114 mm. Drywall uses 13 mm gypsum, 88 mm air and 13 mm gypsum. Double layers use 26 mm gypsum, 62 mm air and 26 mm gypsum. Concrete is homogeneous. Material properties follow [ITU-R P.2040-4, Table 3](https://www.itu.int/dms_pubrec/itu-r/rec/p/R-REC-P.2040-4-202509-I%21%21PDF-E.pdf#page=27). The model combines transverse-electric plane waves at each interface, including absorption, phase and repeated internal reflections. At perpendicular incidence the default wall passes 29.2% of incident power, reflects 8.7% and absorbs 62.0% per pass, with rounding. Panel composition, moisture, air gaps and actual mounting geometry can change this result.

For each selected person the model uses one ideal point reflector. The walker follows the smooth trajectory before the tracker rounds positions to millimetres. The direct path and two [specular multipath contributions](https://www.mathworks.com/help/radar/ug/rf-propagation-definitions.html) are added as complex fields. Each uses its own angle, wall transmission, air phase and inverse path length. Floor and rear-wall paths include a single reflection from ideal smooth wood or gypsum. Delay uses length divided by light speed and excludes material group delay. With co-located transmit and receive points and reciprocal paths, the round-trip power ratio is `abs((direct + floor + back) / direct)^4`. Positive interference increases the direct echo and negative interference weakens it.

The model omits the antenna near field, separate receiver locations, studs, body shape and shadowing, furniture scattering, operator clutter, other transmitters, receiver noise and detection thresholds. It estimates sensitivity to geometry under stated assumptions. It cannot establish wall penetration, detection range or the probability of a miss. Keep the wave calculation independent of the two phone streams until you can collect matched measurements.

[Propagation checks](Propagation-checks.txt) compare the layered-wall calculation with an independent matrix method and verify path geometry, disabled reflections, delay and export consistency. These are numerical checks. Hardware validation remains open.

## What to fix before committing to a board

**Decide what the phone needs to display.** The upper plot needs the V5 module’s tracking reports. The lower plot needs raw X4M200 measurements. The production V5 interface has no such channel. If the frozen model must run in the product, resolve the sensor and raw-data interface before finalizing the enclosure or PCB. Revalidate the model on that exact hardware and installation.

| Try this in the simulator | What to watch for | Design implication |
|---|---|---|
| Four people, then switch Multi to Single | Three reported slots fall to one while four people remain. | Label output slots, preserve mode acknowledgement and avoid showing a headcount. |
| Two people with **Lose still targets** | A standing occupant can disappear from the simulated map. | Keep room truth separate from tracking results during validation. |
| Compare **No tracks through panel** with **Interrupt the stream** | Both can show a blank map. The second goes stale after 1 s. | Preserve separate states for valid zero slots and unavailable data. |
| Two people with UWB amplitude at 100%, then 6% | Peak falls from 1,492.1 to 51.2. Both frozen rules change from flag to no evidence. | Model behaviour depends on the signal supplied. These gain settings have no calibrated relationship to a wall. |
| Lying down, then empty-room false alert | The first recording misses a person. The second flags an empty control. | Include misses and false alerts in acceptance testing. A negative result cannot establish vacancy. |
| Sensor camera during playback | The antenna reference is 35 mm left and 6 mm above the case centre, viewed from the operator side. | Consider a visible alignment mark directly over the radar reference and verify X orientation on a bench. |

## How the two streams were produced

**V5.** Hypothetical slot reports follow the animated horizontal positions, with repeatable centimetre-scale jitter and 330 mm example cells. The first one or three source positions are considered in scene order. A 10 Hz simulated feed passes through the original V5 firmware decoder, including its 1,000 ms expiry. The phone shows the decoded positions and two-second trails. The V5 slot generator does not use the wave calculation, side discrimination or target association. No distance ring is a sensitivity specification.

**Frozen model.** The simulator verifies browser decisions against the Python results using the unchanged release 2 human model. Full-precision features come from the original replay pipeline. The heatmap shows detrended RMS variation in groups of four samples and two adjacent range bins, on a logarithmic colour scale. The display progressively reveals an offline calculation. Inference uses all 680 samples at 17 Hz after the first five seconds of the recording. The visible placement animation is illustrative and was not part of the measurements.

- The standing, lying and two empty examples replay individual held-out X4M200 recordings. The original standing setup used a 30 cm wall and the lying setup a 20 cm wall. These examples were selected to demonstrate outcomes. They do not estimate accuracy.
- The two- and four-person examples add tapered patches of measured standing signal variation to a held-out empty trace. The patches shift along the range axis with each animated path. This deliberately simplified mix does not simulate radar propagation or the Doppler signature of a walking body. The echo control scales only the added patches. It never changes decoded V5 slots.
- Peak rule flags above 182.89381235990652. The second decision uses the signed logistic margin. A positive margin flags the sample. Neither output is a person count or confidence percentage.
- [All 12 signal results](Frozen-results.csv) include the exact features, decisions and source block identifiers. The [recording archive](https://doi.org/10.5281/zenodo.10779256) is credited in [Credits.txt](Credits.txt). No raw recording is included.

## Geometry and verification

The model uses all 59 V5 CAD instances. The measured digital envelope is 126 × 98 × 28.6 mm excluding tack tips. The illustrative partition is 114 mm thick, with the radar centre 1.35 m above the floor. The full-wall switch changes only what is visible. The animation uses articulated hands and a prescribed mount trajectory. It does not calculate grip forces, pin penetration, latch strength or retention.

[Browser checks](Browser-checks.txt) cover playback, seeking, camera control, room and signal changes, CSV export, offline operation and ten viewport sizes. The decoder check covered 19,248 simulated time points. [Editable source and build instructions](Source/README.md) are included.

The existing V5 prototype validation plan remains necessary. Use controlled experiments with consenting participants. In particular compare open air with the actual panel, repeat with and without movement behind the controller, and verify mechanical retention separately with an inert load. This simulator cannot support safety or room-clearance decisions.
