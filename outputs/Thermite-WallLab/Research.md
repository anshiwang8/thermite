# Detecting motion and stationary objects through drywall

**Engineering decision for Thermite V4** · 12 December 2026

Keep V4 intact for a motion trial. For the one-sided stationary-object requirement, allocate the next prototype to **raw 24 GHz FMCW measurements with a frozen background reference**. If the far side is accessible, try the existing StickC-Plus2 Wi-Fi radio and a fixed laptop first. That experiment costs no extra radio hardware. Its false alerts on a published sample make it unsuitable as the sole detector.

[Bench instructions](README.md) · [One-sided radar setup](Radar.md) · [Measured scan example](Rebar.html)

## What V4 can observe

The V4 design contains a 44 × 15 mm Ai-Thinker Rd-03D_V2, a 38 × 30 mm carrier and an M5Stack StickC-Plus2. The [project fit report](../Thermite-V4/Checks/Fit.txt) places the long dimension of the radar along the long dimension of the base. Its gold patches face the base, dock and wall. The [project firmware](../Thermite-V4/Firmware/src/main.cpp) reads 256000 baud, reports fresh tracks to the browser and leaves radar configuration alone.

[Ai-Thinker](https://docs.ai-thinker.com/en/Rd-03D_V2/index.html) describes a 24 GHz FMCW radio with one transmitter, two receivers and proprietary tracking. The [specification, pp. 6–7 and 11–13](https://aithinker-static.oss-cn-shenzhen.aliyuncs.com/docs/Public%20Document%20Center/Radar/rd-03/Rd-03D_V2/Specification/Rd-03D_V2_V1.0.0%20Specification-20250401.pdf) gives a typical 8 m open-field distance and warns about vibration, rear sensitivity, intervening metal, fans and other moving objects. Wall mounting means the antenna is installed on a wall facing a room. That rating says nothing about propagation through the wall.

The [V2 protocol, §§3.5–3.6](https://aithinker-static.oss-cn-shenzhen.aliyuncs.com/docs/Public%20Document%20Center/Radar/rd-03/Rd-03D_V2/Support/Rd-03D_V2quick_start_guide.pdf#page=14) describes three possible slots containing X, Y, velocity and a distance-per-pixel field. Single-target is the default. A reported zero speed is a valid observation. The tracker may later remove a stationary target. The interface provides no documented array of complex echoes or calibrated echo strength. Storing the last track would indicate where something was last observed. It cannot show that it stayed there.

This creates a concrete information limit. When the radar sends the same empty frame for two different scenes, no downstream classifier can distinguish those scenes from that frame. The static test must preserve a feature that differs after motion has stopped, such as a range spectrum or the frequency response of a fixed Wi-Fi path.

## What earlier experiments establish

| Evidence | Consequence for Thermite |
|---|---|
| [Chen and Chuang, 1988](https://researchoutput.ncku.edu.tw/en/publications/measurement-of-heart-and-breathing-signals-of-human-subjects-thro/) measured small periodic movements behind brick and dry rubble using separate 10 and 2 GHz systems. [Chen et al., 2000](https://pubmed.ncbi.nlm.nih.gov/10646285/) investigated 450 and 1150 MHz. | A person who is sitting still can still generate tiny movements. An inanimate object may have no such signal. The frequencies, antenna systems and clutter cancellation differ. |
| [Yoon and Amin, 2009](https://ieeexplore.ieee.org/document/5109740/) studied spatial wall filtering. [Tivive, Bouzerdoum and Amin](https://www35.homepage.villanova.edu/moeness.amin/paper_pdf/tivive_bouser_amin_SubProjApp_April2015.pdf) used spatial and frequency measurements to estimate wall clutter. | A second antenna position provides information when a blank reference is missing. The included median comparison is a simpler experiment. It does not reproduce their reconstruction. |
| [MIT Lincoln Laboratory, 2012](https://www.ll.mit.edu/sites/default/files/page/doc/2018-05/19_1_4_Peabody.pdf) used a dedicated through-wall radar. [Wi-Vi, 2013](https://people.csail.mit.edu/fadel/papers/wivi-paper.pdf) cancels static returns. [WiTrack, 2014](https://www.usenix.org/conference/nsdi14/technical-sessions/presentation/adib) used reflections to track movement. | Successful motion cancellation can suppress precisely the static response needed here. Keep separate measurements for changes across time and absolute scene differences. |
| [Mostofi Lab](https://web.ece.ucsb.edu/mostofi-lab/code-data/WiFiImagingData2014) used directional Wi-Fi links at many positions. [DeMan, 2015](https://tns.thss.tsinghua.edu.cn/~yangzheng/papers/Wu-DeMan-JSAC2015.pdf) studied stationary and moving humans. | A single Wi-Fi link is an inexpensive change sensor. One link does not have enough independent spatial information to produce a room map. |
| [NASA JPL's FINDER account, 2015](https://www.jpl.nasa.gov/news/finder-search-and-rescue-technology-helped-save-lives-in-nepal/) reports field use of a dedicated radar after the Nepal earthquake. | A field demonstration on specialist equipment cannot establish rescue reliability for this prototype. |
| [Pramanik and Islam, 2024](https://doi.org/10.3389/fphys.2024.1344221) used a 24 GHz continuous-wave sensor with about 10 cm brick or 5 cm wood and 20–100 cm subject distances. The study used 35 single-person recordings from seven subjects. | Direct evidence of short-range signal transmission under specific conditions. Its endpoint was extracting a signal from known subjects. Empty-room specificity was a different question. |
| [Paun, 2024](https://www.mdpi.com/2072-4292/16/8/1426) imaged two metal cylinders behind 3 cm MDF with a 24 GHz radar on a rail, sampling every centimetre. | This is the closest static-object demonstration. The rail, access to the intermediate-frequency signal and spatial processing are essential differences from V4. MDF is not a gypsum cavity wall. |
| [Malik, Taysi and Karslıgil](https://www.impact.yildiz.edu.tr/articles/frequency-modulated-continuous-wave-radar-based-through-wall-human-detection-for-emergency-response-36970) report 97.1% presence accuracy and 84.5% static versus movement accuracy. [IEEE paper](https://doi.org/10.1109/LES.2025.3619147). | Their abstract supports separating the tasks. I could not independently verify their trial split or obtain a matching V4 dataset. Neither percentage is a project specification. |
| [Static-object Wi-Fi classification, 2025](https://ieeexplore.ieee.org/abstract/document/11146325) and [Gaire et al., StaticSense](https://github.com/SulavGaire/StaticSense) use changes in the wireless channel. | This motivates the second firmware path. The public StaticSense data have severe geometry constraints. The replay below exposes the resulting uncertainty. |

A [thermal camera](https://www.flir.com/en-gb/discover/home-outdoor/can-thermal-imaging-see-through-walls/) sees the surface temperature of ordinary opaque drywall. Heat patterns can have other causes. Contact vibration sensing can complement activity tests, but a stationary object isolated from the panel need not excite it. A tag could give positive identity for an instrumented asset. It would change the problem for untagged objects.

## How much signal might survive?

A first-order [monostatic radar equation](https://www.ll.mit.edu/sites/default/files/outreach/doc/2018-07/lecture%202.pdf) gives received power proportional to target reflectivity divided by the fourth power of range. If the wall costs L dB one way, the return crosses it twice. Holding every other variable constant gives the following planning values.

| One-way loss | Echo power remaining | Range relative to the same target in air |
|---|---|---|
| 3 dB | 25.1% | 71% |
| 6 dB | 6.3% | 50% |
| 10 dB | 1% | 32% |
| 15 dB | 0.1% | 18% |

The multipliers are `10^(-2L/10)` for power and `10^(-L/20)` for range. A [NYU Wireless experiment, Fig. 2.8 and Table 2.4](https://wireless.engineering.nyu.edu/wp-content/uploads/2021/12/142GHzIndoorTRreport.pdf#page=25) measured 3.31 and 4.15 dB mean co-polarized loss at 28 GHz for two polarizations on its 14.5 cm partition. That is a useful nearby-frequency measurement. It cannot determine loss for a different 24 GHz mount. Foil, mesh, metal studs, moisture, seams, polarization, wall reflection and receiver compression can dominate. Do not multiply the vendor's 8 m number into a predicted range.

From the [FMCW equations](https://www.ti.com/lit/wp/spyy005a/spyy005a.pdf), ideal two-reflector separation is approximately c/(2B). A complete 250 MHz sweep would give about 0.60 m. A 200 MHz sweep gives 0.75 m. The sensor's operating band does not establish its actual sweep. Millimetre coordinates, interpolation and the protocol's 330 mm example do not establish millimetre separation of objects. At 24.125 GHz the wavelength is about 12.4 mm. A 1 mm radial movement produces about 1.01 rad of two-way phase change. That explains both sensitivity to slight movement and why a shifting fixture can overwhelm the signal.

## Replay 1 · Humans behind barriers

I verified the authors' MD5 checksum for the [University of West Attica release, Uzunidis et al., Zenodo 10779256](https://zenodo.org/records/10779256). The instrument was a Novelda X4M200 UWB sensor. The authors report nine people, a 30 cm wall in the standing setup and a 20 cm wall in the lying setup, with distances from 1 through 4 m. Different posture and wall thickness are confounded.

I used 119 occupied and 24 empty original CSV sessions, excluding the overlapping derivatives. Each session provides one 40-second window after a five-second settling period, at the stated 17 Hz. The program checks for duplicate measurement blocks. It splits by the parity of the published participant folder or empty-session number, consistently across both setups. Odd groups develop the rule. Even groups test it. Identity linkage depends on the authors' numbering. This split tests additional recordings of the same environments. It does not hold out an entire building.

After detrending, a Hann-windowed spectrum pools three adjacent range bins. The peak score divides power in 0.10–0.55 Hz by the same neighborhood's mean 1.5–5 Hz power. It takes the largest ratio across 0.75–5.5 m. That band includes breathing-like motion and can also include equipment or environmental vibration. No breathing rate or medical interpretation is returned.

| Development rule | Occupied flagged, of 70 | Empty alerted, of 12 | Balanced accuracy |
|---|---:|---:|---:|
| Maximum standard deviation | 51 | 0 | 86.4% |
| Maximum normalized spectral peak | 61 | 0 | 93.6% |
| Mean normalized band power at strongest location | 58 | 0 | 91.4% |

I selected the best development rule and fixed its threshold at 182.894 in this dataset's score units. The score has no direct equivalent in a V4 track report.

| Held-out recordings | Hits | Misses | False alerts | Correct negatives |
|---|---:|---:|---:|---:|
| Standing | 28 | 0 | 2 | 5 |
| Lying down | 19 | 2 | 0 | 5 |
| Total | 47 | 2 | 2 | 10 |

[Per-session results](replay_results.csv) show a 95.9% hit rate and 16.7% false-alert rate. Both misses were in the lying group, at 3 and 3.5 m. The 4 m result is only seven occupied observations. It does not establish a reliable range. Illustrative 95% Wilson intervals are 86.3–98.9% for hits and 4.7–44.8% for false alerts if recordings were independent. Repeated people and rooms weaken that assumption.

**Can it work with no motion history?** In a secondary analysis using one frame per session, I fitted a median spectrum for each label and setup on development groups, then picked the nearer spectrum. The full scene band flagged 45/49 occupied and 3/12 empty. A control using only bins nearer than 0.75 m still flagged 35/49 occupied and 2/12 empty. This suggests that setup differences, coupling or indirect paths can carry label information. [Single-frame scores](snapshot_results.csv) cannot establish that the system localized a stationary target. These were human recordings, never a test of inert objects.

## Replay 2 · Objects that stay still

The optional firmware uses [Espressif's channel state information interface](https://docs.espressif.com/projects/esp-idf/en/v4.4.7/esp32/api-guides/wifi.html) on the [StickC-Plus2](https://docs.m5stack.com/en/core/StickC-Plus2). When the test client polls, the firmware retains the latest eligible 20 MHz legacy training field sample from that associated client. The recorder drops duplicates, selects one modulation mode, checks for gaps and uses 50 signed subcarrier pairs. It removes the common amplitude scale of each packet. This reduces gain drift but also removes a flat attenuation change. The output is sensitive to the whole link. Movement on either side can shift it.

Two models address different questions.

- **Did the scene change?** Split each recording into five blocks. Learn the median empty profile and robust per-feature scale, with a 0.20 dB floor. Estimate the strongest direction of empty-scene variation with singular value decomposition. Attenuate it by 75%. Look for the same signed departure in at least four blocks. Combine the five strongest Wi-Fi departures or the single strongest radar bin. Freeze a threshold of 1.15 times the worst separate empty calibration score, floored at 1. Reject large block-to-block spread. These are prototype settings, not universal constants.
- **Does it resemble a learned placement?** Store one median vector for each labeled training take. For each new block, the three nearest reference vectors vote. Four of five block votes are needed for a placed-like or baseline-like decision. The joint flag requires both a persistent change and placed-like similarity. No identity label is assigned.

I replayed the [StaticSense public sample](https://github.com/SulavGaire/StaticSense/tree/79c5a0f98b6a66ab317c3293553f701fe380fc78). The [paper's hardware section](https://github.com/SulavGaire/StaticSense/blob/79c5a0f98b6a66ab317c3293553f701fe380fc78/StaticSense.pdf) describes two ESP32 modules only 6 cm apart in a foil-wrapped 20 × 20 × 6 cm box. This is a useful test of stationary features. It has no drywall. The sample uses 40 MHz channel data, so its carrier selection differs from the 20 MHz Lab firmware. The trial software fits new parameters on site.

Each of the 70 files contributed its first 25 complete packets. Some recordings were very short. Malformed lengths were skipped. No time, filename, signal strength or class name entered the feature vector. On the repository split I used six training empty files for fitting, four for calibration, and all 35 training files for the optional example classifier. The evaluation records were separate. The supervised check was added after seeing the original detector's false alerts. Treat this comparison as exploratory.

| Method on repository split | Objects flagged, of 25 | Empty flagged, of 10 |
|---|---:|---:|
| Frozen change model | 19 | 7 |
| Labeled three-neighbor model | 20 | 5 |
| Both positive | 16 | 5 |

[Original-split results](static_results.csv) keep all trials in the denominator, including four unstable object trials. **Five false alerts in ten empty tests is a failed deployment result.** The files are time-clustered by class. Instrument drift can look like an object.

I then tested sensitivity to calibration coverage. I combined the sample files, sorted by timestamp within each label and held out consecutive fifths of each label, one fifth at a time. The training empty takes were alternated between fitting and calibration. [This exploratory repartition](static_results.folds.csv) gave 35/50 object flags and 1/20 empty alerts under the joint rule. The training set now includes times on either side of test data, more examples and the same classes. It does not supersede the original split or measure generalization to another day. This is why the guided trial alternates conditions with randomized order and reserves later trials.

## Replay 3 · Stationary radar and changing backgrounds

A physical raw 24 GHz board was unavailable. To check the processing logic, [bench.py](bench.py) generated complex 200-sample ramps with one dominant wall response, five fixed echoes, noise, gain jitter and controlled changes. A trial contains 75 ramps. Target phase stays constant within each stationary trial. Target signal levels are arbitrary digital units. They do not correspond to material, size or distance.

| 100 simulated trials per row | Original empty training | Broader empty training |
|---|---:|---:|
| Reference scene | 1 flag | 0 flags |
| Brief change during first block only | 1 | 0 |
| Empty with phase drift | 34 | 0 |
| Fixed return, amplitude 1 | 57 | 23 |
| Fixed return, amplitude 3 | 93 | 76 |
| Fixed return, amplitude 10 | 100 | 99 |

[Simulation output](synthetic.csv) shows flags from the change model. I added empty examples spanning the simulated drift after observing the failure. This diagnostic trades weak-target sensitivity for fewer false alerts. It is not an independent estimate of hardware performance. The example classifier trained on the strong target also missed many weaker ones. Avoid using it as a mandatory gate for unfamiliar objects.

For the baseline-free test I also processed [Solla's 2024 pulsed radar data](https://zenodo.org/records/10962520) and inspected all three specimens. The [contrast plots](Rebar.html) show recurring arcs from stationary reinforcement in laboratory specimens. Acquisition used a moving 2.3 GHz ground-coupled antenna. This illustrates what moving the sensor adds. It validates neither the proposed USB radar nor through-room object detection.

## Physical trials

Use a full-height interior gypsum partition in a controlled room as the initial assumption. A small panel can leak energy around its edges. Document the actual construction and use no information about a specific person without their consent.

1. **Isolate the electronics.** Follow [V4 wiring and bench checks](../Thermite-V4/Readme.md). The vendor lists 5 V, at least 200 mA capability and a 100 mV ripple limit. The controller's spare capacity under Wi-Fi load is unverified. Check the loaded supply before connecting the full assembly. Test with the sensor disconnected as a negative link control.
2. **Isolate the enclosure.** Keep a supported test stand fixed and compare open room, printed base, dock and full wall. Repeat at both orientations. The CAD puts the module shelf about 3.8 mm above the outside of the base with a dock extending another 3 mm. The assembly has steel tacks, fasteners and a controller behind the antenna. At a 12.4 mm wavelength small changes in clearance can matter. Record and reproduce the best orientation on a separate day.
3. **Separate movement from retained tracks.** Trial a person moving across the far-side mark, a person already seated before startup, a walk followed by sitting still for 60 seconds, an empty far side with near-side walking and an empty room with a fan. Run separate tests with a large object already placed, including a fresh power cycle. A delayed disappearance after a walk measures tracking memory.
4. **Challenge the static evidence.** Stage placement, 10 minutes untouched, removal, then a sham handling cycle. Repeat at 1 m and 2 m when in the validated sensor gate. For raw radar start at 2 m to clear excluded bins. Change one factor per series. A result that follows the operator, a cable or the mounting pressure fails.
5. **Decide before collecting.** Use the guided 10 + 10 held-out trials as a screen. A suggested engineering target for continuing is at least 9/10 placed flags, no empty flags and at most one inconclusive trial. Then freeze settings, collect at least 30 new trials per condition across different days and repeat on a second wall. Count false alerts on near-side movement separately. Even 0/30 false alerts gives an approximate 95% Wilson upper limit of 11.4% under independence. Report invalid attempts and misses. No threshold here qualifies the device for safety use.

## Radio use

Canada is a conditional example based on the project locale. [ISED RSS-220, §§1 and 6.3](https://ised-isde.canada.ca/site/spectrum-management-telecommunications/en/devices-and-equipment/radio-equipment-standards/radio-standards-specifications-rss/rss-220-devices-using-ultra-wideband-uwb-technology) restricts through-wall UWB imaging operation to specified public-authority law enforcement, emergency rescue or firefighting organizations for service or necessary training. The UWB work here was offline replay. It is not a recommendation to operate a UWB through-wall device privately.

RSS-220 defines UWB by measured bandwidth. A 24 GHz label alone does not determine the applicable certification. Check the exact equipment, configuration and intended use against [ISED RSS-210](https://www.ised-isde.canada.ca/site/spectrum-management-telecommunications/en/devices-and-equipment/radio-equipment-standards/radio-standards-specifications-rss/rss-210-licence-exempt-radio-apparatus-category-i-equipment) and the relevant local requirements. I have not established Canadian authorization for either radar assembly. No hardware was transmitted from, modified or flashed in this work.

## Reproduce the measurements

Use the [Python setup](README.md#laptop-setup). The local workspace has verified copies in `../../tmp/walllab`. The portable package leaves out the original data archives. For another computer, put the [West Attica archive](https://zenodo.org/records/10779256) at `uwb.zip`, the [pinned StaticSense archive](https://github.com/SulavGaire/StaticSense/archive/79c5a0f98b6a66ab317c3293553f701fe380fc78.zip) at `static.zip` and [Pulsed radar.zip](https://zenodo.org/records/10962520) at `rebar.zip` in your own data folder. Use a copy of this package when regenerating results. These commands replace only the named replay reports and generated CSVs.

```powershell
$data = "../../tmp/walllab"
& $py replay.py "$data/uwb.zip"
& $py snapshot.py "$data/uwb.zip"
& $py static_replay.py "$data/static.zip"
& $py bench.py
& $py scan_view.py "$data/rebar.zip" Rebar.html
& $py -B -m unittest -v
```

The archive checks for the UWB and pulsed radar records use the publishers' MD5 values. The StaticSense snapshot came from commit `79c5a0f98b6a66ab317c3293553f701fe380fc78`. Source data were read as data. No third-party training code or pretrained weights were executed.
