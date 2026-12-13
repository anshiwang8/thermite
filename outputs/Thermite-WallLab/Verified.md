# Software test report

**12 December 2026 · Offline evaluation**  
Open the [interactive lab](Practice.html) to explore the results. The controls change a local copy of the scores. They leave the saved models unchanged.

**Decision for Thermite**  
Use the stock V4 for controlled movement trials first. It exports tracks. The raw signals that these models consume are unavailable through that interface. Even a valid track at zero reported speed does not establish that the sensor can discover an object that has never moved. No physical Thermite sensor, wall or radio link was tested.

## People in public radar recordings

The [West Attica measurements](https://zenodo.org/records/10779256) used an X4M200 ultra-wideband radar. A person staying in one position can still produce small fluctuations. An inert object can remain entirely static. The two tests use different signals.

After discarding five seconds, I scored 40 seconds at 17 Hz from each original file. I excluded overlapping copies. I trained on 82 recordings with odd participant or control session numbers and evaluated on 61 even-numbered recordings. A peak rule compares low-frequency energy to a noise estimate. A second model uses class-balanced logistic regression with regularization on three standardized log features. Both were frozen before scoring the evaluation recordings in this run.

| Evaluation | Occupied flagged | Empty flagged |
|---|---:|---:|
| Peak rule, 40 seconds | 47 / 49 | 2 / 12 |
| Logistic model, 40 seconds | 43 / 49 | 2 / 12 |
| Peak rule trained only on standing setup, tested on lying setup | 11 / 21 | 0 / 5 |
| Peak rule trained only on lying setup, tested on standing setup | 28 / 28 | 2 / 7 |

I kept the peak rule as the reference. In a separate check, leaving out each development group in turn gave 60/70 occupied and 1/12 empty flags for the peak rule, versus 58/70 and 0/12 for logistic regression. Posture, wall and setup vary together. These counts describe recordings, some from the same people. The data have been explored repeatedly, so selection and timing comparisons need independent confirmation. Twelve empty recordings provide very little information about rare false alerts.

## Objects left in place

In the [StaticSense sample](https://github.com/SulavGaire/StaticSense), Wi-Fi antennas were in a shielded enclosure without a wall. I trained the empty-scene model and nearest-neighbor classifier using 10 empty and 25 placed recordings. On the separate test set, the change rule flagged 19/25 placed and 7/10 empty trials. Requiring both models to agree reduced those counts to 16/25 and 5/10. This false-alert rate is too high for dependable use. The Lab firmware needs new references for each fixed setup.

The raw radar simulation uses 48 generated empty references for fitting and calibration. The evaluation uses ten other random seeds, each with 50 trials per condition. The 16 conditions share random inputs for paired comparisons. The 8,000 runs are software stress tests. Echo amplitudes have no calibrated relationship to real object size, material or distance.

| Simulated condition | Change | Inconclusive | No evidence |
|---|---:|---:|---:|
| Unchanged | 9 | 0 | 491 |
| Strong fixed echo | 488 | 10 | 2 |
| Weak fixed echo | 276 | 0 | 224 |
| Weak echo close to the wall return | 9 | 0 | 491 |
| Brief echo | 3 | 441 | 56 |
| Severe drift, both directions, empty | 0 | 1,000 | 0 |
| Severe drift, both directions, strong fixed echo | 44 | 956 | 0 |

**Drift was the worst false-alarm source.** Without the drift check, 995 of 1,000 severely drifting empty trials triggered an alert. The new check compares broad changes against drift observed during calibration. It requested a fresh baseline in all 1,000. With a strong echo present during the same severe drift, it also declined to decide 956 times. A recheck requires a known empty reference. Never recalibrate on an unknown scene and assume it is empty. The earlier synthetic study in [Research](Research.md) is preserved as the unguarded comparison.

## Reproduce the checks

Use [Laptop setup](README.md#laptop-setup) first. These commands require Python 3.11 or later and NumPy. No network or hardware is needed.

```powershell
& $py -B frozen.py
& $py -B -m unittest -v
& $py -B qualify.py --out local-check
```

The first command checks [model hashes](frozen_models/manifest.json) and runs a synthetic empty, fixed, removed and temporary sequence. The last uses packaged radar features, repeats the simulations and writes metrics and per-seed counts. It refits comparison models in memory only. It skips the Wi-Fi archive replay unless supplied with original files.

For full reproduction, use the archive names and links in [Research](Research.md). The following data path is for the original workspace. The portable package omits the three public archives. Training refuses to overwrite an existing model directory.

```powershell
$data = (Resolve-Path ../../tmp/walllab).Path
& $py -B qualify.py --data $data --out full-check
& $py -B train_offline.py $data new-models
```

Full evaluation checks all 143 single-file predictions against batch inference and recomputes the Wi-Fi results. To score one original X4M200 CSV use `& $py -B frozen.py --session recording.csv`. The input must have the original distance header and at least 45 seconds sampled at 17 Hz. Sampling rate is assumed from the source. The CSV lacks timestamps to verify it. The margin is a classifier score, not a probability.

## Test records

- [All 20 automated tests](ResultsV2/Tests.txt) include the guided 40-trial session, stale data, malformed reports, phase changes, removal, model integrity and split checks.
- [Recorded metrics](ResultsV2/metrics.json) and [counts for every seed](ResultsV2/stress.csv) show all failures and inconclusive outcomes.
- [Device simulation](ResultsV2/loopback.txt) exercised real HTTP requests on the laptop. [Chrome checks](ResultsV2/browser.txt) covered the phone view with a mock server and the offline dashboard. Run `loopback_test.py` separately. The optional `browser_test.py` requires Playwright and Chrome.
- [Firmware build](Firmware/Build.txt), [decoder checks](ResultsV2/decoder.txt) and [noisy serial stream](ResultsV2/stream.txt) cover the software path. A broken frame trailer can be recognized. The protocol lacks a checksum for arbitrary payload corruption. No controller was flashed.

When hardware arrives, start with the [controlled trials](Research.md#physical-trials). For stationary objects test an unchanged scene, placement, ten minutes untouched, and removal. Repeat on a different day with frozen settings. Keep misses, false alerts and inconclusive readings separate. No output can establish a room is empty.
