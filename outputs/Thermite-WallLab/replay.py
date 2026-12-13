"""Reproduce the independent UWB replay. No radar hardware, training library or internet needed."""
import argparse
import csv
import hashlib
import re
import zipfile
from pathlib import Path

import numpy as np

MD5 = "7c62e2284b6aaacaa86fd264bc259a68"  # Zenodo 10779256
METHODS = ("variation", "peak", "band")


def scores(ranges, data, fs=17.0):
    """Three one-sided presence scores. No file metadata or true distance used here."""
    x = data[:, (ranges >= 0.75) & (ranges <= 5.5)]
    if x.shape[1] < 3 or x.shape[0] < 20 * fs or not np.isfinite(x).all():
        raise ValueError("Need at least 3 usable range bins and 20 s of finite measurements")
    t = np.linspace(-1, 1, len(x))[:, None]
    x = x - x.mean(axis=0)
    x -= t * (t * x).sum(axis=0) / (t * t).sum()
    f = np.fft.rfftfreq(len(x), 1 / fs)
    power = abs(np.fft.rfft(x * np.hanning(len(x))[:, None], axis=0)) ** 2
    # Pool neighboring bins before normalization. The bins are correlated.
    power = (power[:, :-2] + power[:, 1:-1] + power[:, 2:]) / 3
    noise = power[(f >= 1.5) & (f <= 5)].mean(axis=0)
    if (noise <= 0).any():
        raise ValueError("Invalid noise estimate")
    normalized = power[(f >= 0.1) & (f <= 0.55)] / noise
    return dict(variation=float(x.std(axis=0).max()),
                peak=float(normalized.max()), band=float(normalized.mean(axis=0).max()))


def recordings(archive, seconds):
    digest = hashlib.md5()
    with open(archive, "rb") as fp:
        for block in iter(lambda: fp.read(2**20), b""):
            digest.update(block)
    if digest.hexdigest() != MD5:
        raise ValueError("Wrong archive or incomplete download. Expected Zenodo 10779256 v1.0")
    seen = set()
    with zipfile.ZipFile(archive) as z:
        for name in sorted(z.namelist()):
            if "Overlapped" in name or not name.endswith(".csv"):
                continue
            parts = name.split("/")
            occupied = parts[1] == "Human Presence"
            assert occupied or parts[1] == "No Human Presence"
            group = int(re.search(r"(?:Person |session )(\d+)", name)[1])
            distance = float(re.search(r"clean ([\d.]+)_", name)[1]) if occupied else ""
            # Identical duration in both classes. Skip 5 seconds for settling.
            with z.open(name) as f:
                a = np.loadtxt(f, delimiter=",", max_rows=1 + (seconds + 5) * 17)
            x = a[1 + 5 * 17:]
            if x.shape[0] != 17 * seconds or not np.all(np.diff(a[0]) > 0):
                raise ValueError(f"Bad data or too short: {name} {a.shape}")
            key = hashlib.sha256(x.tobytes()).hexdigest()
            if key in seen:
                raise ValueError(f"Duplicate measurement block: {name}")
            seen.add(key)
            yield dict(scene=parts[0], occupied=int(occupied), group=group,
                       split="dev" if group % 2 else "test", distance_m=distance,
                       block=key[:12], **scores(a[0], x))


def counts(rows, method, threshold):
    tp = fp = tn = fn = 0
    for row in rows:
        detected = row[method] > threshold
        if row["occupied"]:
            tp += int(detected)
            fn += int(not detected)
        else:
            fp += int(detected)
            tn += int(not detected)
    return dict(tp=tp, fn=fn, tn=tn, fp=fp)


def balanced(c):
    return (c["tp"] / (c["tp"] + c["fn"]) + c["tn"] / (c["tn"] + c["fp"])) / 2


def fit(rows, method):
    values = sorted(set(r[method] for r in rows))
    options = [(a + b) / 2 for a, b in zip(values, values[1:])]
    return max(options, key=lambda t: (balanced(counts(rows, method, t)), t))


def run(archive, out, seconds=40, dev_only=False):
    rows = list(recordings(archive, seconds))
    dev = [r for r in rows if r["split"] == "dev"]
    test = [r for r in rows if r["split"] == "test"]
    thresholds = {m: fit(dev, m) for m in METHODS}
    selected = max(METHODS, key=lambda m: balanced(counts(dev, m, thresholds[m])))
    print("Selected on odd-numbered development groups:", selected)
    for m, v in thresholds.items():
        print(f"{m:10s} > {v:.9g}", counts(dev, m, v), f"BA {balanced(counts(dev,m,v)):.3f}")
    if dev_only:
        return
    threshold = thresholds[selected]
    for label, subset in [("Held out", test)] + [
        (s, [r for r in test if r["scene"] == s]) for s in ("Standing", "Lying Down")
    ]:
        c = counts(subset, selected, threshold)
        print(label, c, f"BA {balanced(c):.3f}")
    for r in rows:
        r["positive"] = int(r[selected] > threshold)
    for d in sorted({r["distance_m"] for r in test if r["occupied"]}):
        subset = [r for r in test if r["distance_m"] == d]
        print(f"{d:.1f} m: {sum(r['positive'] for r in subset)}/{len(subset)}")
    with open(out, "w", newline="", encoding="utf8") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("archive", type=Path)
    cli.add_argument("--out", default="replay_results.csv")
    cli.add_argument("--dev-only", action="store_true")
    args = cli.parse_args()
    run(args.archive, args.out, dev_only=args.dev_only)
