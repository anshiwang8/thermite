"""Run an interleaved Wi-Fi trial with fresh evaluations. Keep both endpoints fixed."""
import argparse
from pathlib import Path
from random import Random
import csv
import json

from scene import Examples, Model, Capture, fit
from walllab import csi, poll


def sequence():
    # Keep baseline and test times interleaved within each phase.
    rng = Random(3027)
    out = []
    for phase, n in (("reference", 10), ("test", 10)):
        for j in range(n):
            pair = ["empty", "placed"]
            rng.shuffle(pair)
            for label in pair:
                role = phase
                if phase == "reference":
                    role = "placed" if label == "placed" else ("fit" if j % 3 else "cal")
                out.append((role, label, j + 1))
    return out


def run(folder, seconds, delay, get_take):
    folder = Path(folder)
    folder.mkdir(exist_ok=False, parents=True)
    ready, expected = {"fit": [], "cal": [], "placed": []}, None
    seen = set()
    rows = []
    for index, (role, label, j) in enumerate(sequence(), 1):
        dest = folder / f"{index:02d}-{role}-{label}.npz"
        if index == 21:
            m = fit(ready["fit"], ready["cal"])
            e = Examples.learn(ready["fit"] + ready["cal"], ready["placed"])
            m.save(folder / "scene.npz")
            e.save(folder / "examples.npz")
            print("References frozen. The next 20 trials are for evaluation.")
        take = get_take(index, label, dest, seconds, delay, j)
        if take.key() in seen:
            raise ValueError("Repeated data. Check the connection")
        seen.add(take.key())
        if expected is None:
            expected = take.kind
        if take.kind != expected:
            raise ValueError("Link settings changed. Captures retained. Do not mix different settings")
        if role != "test":
            ready[role].append(take)
        else:
            a, b = m.evaluate(take), e.evaluate(take)
            both = a["result"] == "CHANGE" and b["match"] == "PLACED_LIKE"
            rows.append(dict(take=dest.name, truth=label, agreement=int(both), **a, **b))
            with open(folder / "trials.csv", "w", newline="", encoding="utf8") as f:
                w = csv.DictWriter(f, fieldnames=rows[0].keys())
                w.writeheader()
                w.writerows(rows)
    report = {}
    for label in ("empty", "placed"):
        subset = [row for row in rows if row["truth"] == label]
        report[label] = dict(takes=len(subset), joint_flags=sum(r["agreement"] for r in subset),
                             change=sum(r["result"] == "CHANGE" for r in subset),
                             unstable=sum(r["result"] == "UNSTABLE" for r in subset),
                             mixed=sum(r["match"] == "MIXED" for r in subset))
    (folder / "summary.json").write_text(json.dumps(report, indent=2), encoding="utf8")
    return report


def measure(index, label, dest, seconds, delay, pair):
    prompt = "PLACE the object on its mark" if label == "placed" else "REMOVE it from the test area"
    print(f"\n{index}/40   {prompt}. Repeat the same walk on every trial.")
    while True:
        input("Press Enter and leave the link clear during the countdown. ")
        try:
            result = csi(poll("csi", seconds, delay), seconds, dest)
            print(f"Saved {result['samples']} fresh observations.")
            return Capture.read(dest)
        except (RuntimeError, ValueError) as e:
            print(f"Invalid take ({e}). Recheck the link and retry.")
            if dest.exists():
                raise


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("new_folder")
    cli.add_argument("--seconds", type=int, default=20)
    cli.add_argument("--delay", type=int, default=15)
    args = cli.parse_args()
    if not (10 <= args.seconds <= 600 and 0 <= args.delay <= 600):
        cli.error("Check time limits. Duration 10 to 600 s, delay 0 to 600 s.")
    print("Keep laptop and T-Lab fixed for the whole session. Use one object and placement.")
    print(json.dumps(run(args.new_folder, args.seconds, args.delay, measure), indent=2))
