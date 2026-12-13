# One-sided detection of stationary objects

**The extra hardware needs to expose the echo before target tracking.** A concrete bench option is [uRAD USB at 24 GHz](https://urad.es/en/product/urad-radar-usb/). The manufacturer's [USB v1.2 datasheet](https://urad.es/wp-content/descargables/uRAD%20-%20Datasheet%20-%20USB%20v1.2%20-%20EN.pdf) lists a 55 × 77 × 5 mm device with a 30° × 30° field. The 44 × 15 mm Thermite bay cannot hold it. The manufacturer's base price was €199 before tax at review. Borrow or evaluate a board before redesigning the case. Check [radio use](Research.md#radio-use) first.

Mount the USB radar on a rigid stand on the near side. Use a separate USB connection to a laptop. Leave the V4 radar off during this test. The host code accepts saved samples, so there is no change to the V4 PCB, battery or UART. [Laptop setup](README.md#laptop-setup) defines the PowerShell variable used below.

## Fixed mount with a previous baseline

1. Read [uRAD USB SDK 1.1, pp. 25–26](https://urad.es/wp-content/descargables/uRAD%20-%20User%20Manual%20SDK1.1%20-%20USB%20-%20EN.pdf#page=25). Use Mode 2 sawtooth, Save IQ data. Leave gain, sweep, timing, starting frequency and sample count unchanged. The example assumes 200 samples over 200 MHz. Substitute your actual values. These numbers are processing examples and do not establish permission to transmit.
2. Verify an open-air return with a large metal sheet normal to the beam, initially about 2 m from the radar. Mount it on a nonmetal stand. Remove only the sheet for the baseline. Repeat with the wall in place. Use a rigid mount and prevent plate movement. Keep the operator away on both conditions. Let everything settle for 15 seconds then save 100 or more ramps. Inspect raw values for clipping. A saturated receiver needs a new setup.
3. The GUI appends to `I_FMCW_sawtooth.txt` and `Q_FMCW_sawtooth.txt`. Stop saving and put each matched file pair in its own folder. The importer expects one ramp per row, numeric samples alone or matching date and time columns at either end. It rejects mismatched timestamps, flat chirps and unexpected lengths. It cannot verify gain or radio settings from the file.
4. Collect at least 6 independent empty records in `raw/fit/01` onward, 4 other empty records in `raw/cal/01` onward, and 6 placed records in `raw/placed/01` onward. Interleave conditions across time. Include the range of normal warm-up drift in empty data. Reserve fresh empty and placed records in `raw/test/01` onward. Record the labels independently. Do not split one take into train and test.

```powershell
foreach ($role in 'fit','cal','placed','test') {
  foreach ($take in Get-ChildItem "raw/$role" -Directory) {
    & $py walllab.py urad $take.FullName "profiles/$role/$($take.Name).npz" --ns 200 --bw 200
    if ($LASTEXITCODE) { throw "Check the paired I/Q files" }
  }
}
& $py walllab.py fit profiles/fit profiles/cal radar-model.npz
& $py walllab.py learn profiles/fit profiles/placed radar-examples.npz
& $py walllab.py check radar-model.npz profiles/test/01.npz --examples radar-examples.npz
```

The empty-scene model works alone. Omit `learn` and `--examples` for new objects. Keep the reference frozen until a known-empty recheck justifies replacing it.

| Output | Interpretation |
|---|---|
| CHANGE | One or more retained spectral features repeatedly departed from the empty scene. |
| RECHECK_BASELINE | New raw radar models can flag broad changes that resemble drift. Treat this as inconclusive. Check the fixture, restore the known empty scene and collect fresh references. |
| PLACED_LIKE | At least four of five time blocks resembled labeled examples. This is a similarity test tied to the calibration. |
| UNSTABLE or MIXED | The trial is inconclusive. Check motion, intermittent responses and mount stability. |
| NO_EVIDENCE or BASELINE_LIKE | No reliable separation. A real object may still be present. |
| strongest | Index into features, starting with 0 for FFT bin 2. Ignore this index on inconclusive or negative runs. |

The two learned decisions use the same signal. They are correlated. `agreement` requires both to be positive. Large changes in geometry, including movement of the mount itself, can produce a false positive. The supervised rule can miss unfamiliar reflectors. Repeat after 1 minute and 10 minutes, and again after removal. Require recovery on removal.

## What the model keeps

The host removes the ADC offset **within each ramp**, applies a Hann window, takes a complex FFT and combines energy at opposite beat signs. Bins 2–13 are retained. Removing an average *across* ramps at this step would erase a stationary echo. At 200 MHz sampled sweep, the nominal bin spacing is 0.75 m. The first retained bin nominally corresponds to 1.5 m. This intentionally leaves a close-range blind region. Use a measured reflector to check bin placement. Windows, coupling, unknown effective bandwidth, multipath and propagation delay make the bin index an unreliable absolute range. Even a persistent return cannot identify the side of the wall without controls.

A V4 serial target list cannot be converted into these samples. The included importer has been exercised with simulated file pairs. Verify the text layout on a purchased unit before committing to a mechanical redesign.

## No previous baseline

If an object was always present, a single stationary measurement cannot generally distinguish it from unknown furniture and wall echoes. Use a second dimension. Move the raw radar laterally on a rigid guide, keeping clearance and orientation fixed. A starting trial is 21 stops over 1 m. Stop completely at each position. Convert recordings using `urad` into `stops/00.npz` through `stops/20.npz`.

```powershell
& $py walllab.py scan stops scan.csv
& $py scan_view.py scan.csv scan.html
```

The map subtracts each bin's median across positions. Scan back in reverse and align the physical positions. Look for a localized feature that repeats at the same place. Repeat with the known object relocated, without changing the wall. A patch that moves with it is more persuasive than one at a fixed stud. Wide objects can cancel, and wall irregularities or changing coupling can dominate.

This is noncoherent contrast. A true synthetic aperture also needs phase stability and measured antenna locations. Do not claim imaging resolution from these plots. [Real laboratory scans](Rebar.html) illustrate spatial contrast on a different instrument and task, steel **within** concrete. No accuracy for objects across a room follows from them.
