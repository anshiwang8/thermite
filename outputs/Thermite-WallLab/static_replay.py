"""Replay the small public StaticSense sample. No repository code or weights are used."""
import argparse
import csv
from collections import Counter
import io
from pathlib import Path
import zipfile
import numpy as np
from scene import Capture, Examples, fit, wifi_features


def load(z, p):
    # HT40 channel 11 with secondary below. LLTF occupies -64..-1.
    # Select active carriers around -32, dropping center and adjacent pair.
    selected = np.r_[6:31, 34:59]
    raw = []
    with z.open(p) as fp:
        for row in csv.DictReader(io.TextIOWrapper(fp)):
            if [row[k] for k in ("channel", "bandwidth", "sig_mode", "secondary_channel")] != [
                    "11", "1", "1", "2"]:
                raise ValueError("Unexpected PHY layout")
            a = np.fromstring(row["data"].strip("[]"), sep=",")
            if len(a) != int(row["len"]):
                continue  # malformed sample, take the next complete packet
            raw.append(a.reshape(-1, 2)[selected].ravel())
            if len(raw) == 25:
                break
    return Capture("wifi-staticSense-HT40", wifi_features(raw))


def temporal_folds(z, files, dest):
    """Exploratory recalibration, ordered within label. Never split a file into train/test."""
    all_takes = sorted((p.split("/")[-1], p.split("/")[-3], load(z,p)) for p in files)
    rows = []
    for fold in range(5):
        train, test = [], []
        for label in sorted({r[1] for r in all_takes}):
            by_time = [r for r in all_takes if r[1] == label]
            for i, row in enumerate(by_time):
                (test if i // (len(by_time)//5) == fold else train).append(row)
        empty = [t for _, label, t in train if label == "empty"]
        placed = [t for _, label, t in train if label != "empty"]
        change = fit(empty[::2], empty[1::2])
        match = Examples.learn(empty, placed)
        for _, label, t in test:
            a, b = change.evaluate(t), match.evaluate(t)
            assert not a["reference"] and not b["known_take"]
            rows.append(dict(fold=fold, label=label, block=t.key()[:12], **a, **b,
                             both=int(a["result"] == "CHANGE" and b["match"] == "PLACED_LIKE")))
    assert len(rows) == len({r["block"] for r in rows}) == 70
    with open(dest, "w", newline="", encoding="utf8") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    print("Repartitioned, exploratory", Counter((r["label"]=="empty", r["both"]) for r in rows))


def replay(source, dest):
    with zipfile.ZipFile(source) as z:
        files = sorted(p for p in z.namelist() if "/data_sample/" in p and p.endswith(".csv"))
        train = [load(z, p) for p in files if "/dataset_train/empty/" in p]
        assert len(train) == 10
        model = fit(train[:6], train[6:])
        positives = [load(z, p) for p in files if "/dataset_train/" in p and "/empty/" not in p]
        classifier = Examples.learn(train, positives)
        rows = []
        for p in files:
            if "/dataset_test/" not in p:
                continue
            label = p.split("/")[-3]
            take = load(z, p)
            res = model.evaluate(take)
            res.update(classifier.evaluate(take))
            if res["reference"] or res["known_take"]:
                raise ValueError("Test data overlaps references")
            rows.append(dict(label=label, block=take.key()[:12], **res))
    assert len(rows) == len({row["block"] for row in rows}) == 35
    with open(dest, "w", newline="", encoding="utf8") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    for name in sorted({r["label"] for r in rows}):
        print(name, dict(Counter(r["result"] for r in rows if r["label"] == name)))
    print("Objects", dict(Counter(r["result"] for r in rows if r["label"] != "empty")))
    for empty in (True, False):
        print("3-NN", "empty" if empty else "objects",
              dict(Counter(r["match"] for r in rows if (r["label"] == "empty") == empty)))
    print("Agreement", Counter((r["label"]=="empty",r["match"]=="PLACED_LIKE" and
                               r["result"]=="CHANGE") for r in rows))
    with zipfile.ZipFile(source) as z:
        temporal_folds(z, files, Path(dest).with_suffix(".folds.csv"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip")
    parser.add_argument("--out", default="static_results.csv")
    args = parser.parse_args()
    replay(args.zip, args.out)

