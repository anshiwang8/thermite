"""Exploratory single-frame control on Zenodo 10779256. Run replay.py to verify the archive."""
import argparse
import csv
import re
from zipfile import ZipFile
import numpy as np


def rows(z):
    for name in sorted(z.namelist()):
        if "Overlapped" in name or not name.endswith(".csv"):
            continue
        parts = name.split("/")
        group = int(re.search(r"(?:Person |session )(\d+)", name)[1])
        with z.open(name) as f:
            # Use one frame 5 s into a session. Discard all other time information.
            a = np.loadtxt(f, delimiter=",", max_rows=87)
        assert len(a) == 87
        yield (parts[0], parts[1] == "Human Presence", group, a[0], a[-1])


def run(path, out):
    with ZipFile(path) as z:
        data = list(rows(z))
    output = []
    for condition in ("Standing", "Lying Down"):
        dev = [r for r in data if r[0] == condition and r[2] % 2]
        test = [r for r in data if r[0] == condition and not r[2] % 2]
        for view in ("near", "scene"):
            def vector(r):
                mask = (r[3] < 0.75) if view == "near" else ((r[3] >= .75) & (r[3] <= 5.5))
                return 20 * np.log10(np.maximum(1e-12, abs(r[4][mask])))
            # Nearest class *median*, independent of class count.
            centers = np.stack([np.median([vector(r) for r in dev if r[1] == label], axis=0)
                                for label in (False, True)])
            tp = fp = 0
            for r in test:
                dist = np.linalg.norm(centers - vector(r), axis=1)
                pred = int(np.argmin(dist))
                output.append(dict(scene=condition, view=view, group=r[2], occupied=int(r[1]),
                                   prediction=pred, baseline_distance=dist[0], placed_distance=dist[1]))
                tp += int(pred and r[1])
                fp += int(pred and not r[1])
            print(condition, view, "occupied hits", tp, "/", sum(r[1] for r in test),
                  "empty alerts", fp, "/", sum(not r[1] for r in test))
    with open(out, "w", encoding="utf8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=output[0].keys())
        w.writeheader()
        w.writerows(output)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("zip")
    cli.add_argument("--out", default="snapshot_results.csv")
    args = cli.parse_args()
    run(args.zip, args.out)
