"""Train research references into a NEW directory. No updates during inference."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile
import numpy as np
import replay
from scene import Capture, fit, Examples
from bench import trial
from static_replay import load
from frozen import vector, KEYS, verify

HERE = Path(__file__).resolve().parent
CSI_SHA = "755ef29470188402816212ae0b8472d5c81ee1825fa6099f76e33c6c419240a5"


def train_human(rows):
    # Class-balanced logistic objective with unit L2 penalty on feature weights.
    x = np.stack([vector(r) for r in rows])
    y = np.array([int(r["occupied"]) for r in rows], dtype=float)
    if not set(y) == {0,1}:
        raise ValueError("Need two classes")
    mu, scale = x.mean(axis=0), x.std(axis=0)
    z = np.column_stack((np.ones(len(y)), (x-mu)/scale))
    weights = np.where(y == 1, .5/y.mean(), .5/(1-y.mean()))
    penalty = np.diag([0.,1.,1.,1.])
    beta = np.zeros(4)
    for _ in range(100):
        p = 1/(1+np.exp(-np.clip(z@beta,-50,50)))
        grad = z.T@(weights*(p-y)) + penalty@beta
        hess = z.T@((weights*p*(1-p))[:,None]*z)+penalty
        step = np.linalg.solve(hess,grad)
        beta -= step
        if abs(step).max() < 1e-10:
            break
    else:
        raise ValueError("Fitting did not converge")
    return dict(format="X4M200-10779256-17Hz-40s", features=list(KEYS),
                mean=mu.tolist(), scale=scale.tolist(), weights=beta[1:].tolist(),
                bias=float(beta[0]), peak_threshold=replay.fit(rows, "peak"),
                n_train=len(rows), train_keys=sorted(r["block"] for r in rows))


def train(data, dest):
    if dest.exists():
        raise FileExistsError("Use a new output directory to protect the frozen release")
    sessions = list(replay.recordings(data/"uwb.zip",40))
    train = [r for r in sessions if r["split"]=="dev"]
    if len(train)!=82 or len(sessions)!=143:
        raise ValueError("Unexpected split")
    model = train_human(train)
    path = data/"static.zip"
    with path.open("rb") as fp:
        if hashlib.file_digest(fp,"sha256").hexdigest()!=CSI_SHA:
            raise ValueError("Use the pinned StaticSense codeload snapshot")
    with zipfile.ZipFile(path) as z:
        names = sorted(p for p in z.namelist() if "/data_sample/dataset_train/" in p and p.endswith(".csv"))
        baseline = [load(z,p) for p in names if "/empty/" in p]
        placed = [load(z,p) for p in names if "/empty/" not in p]
    if (len(baseline),len(placed))!=(10,25):
        raise ValueError("Unexpected StaticSense split")
    change = fit(baseline[:6],baseline[6:])
    matcher = Examples.learn(baseline,placed)
    # The simulator's model has a unique format so hardware files cannot be passed as inputs.
    rng = np.random.default_rng(61001)
    def generate(d):
        return Capture("simulated-only-v1",trial(rng,drift=d).x)
    reference = [generate(d) for d in np.tile(np.linspace(-.025,.025,12),4)]
    sim = fit(reference[:36], reference[36:], guard=True)
    dest.mkdir(parents=True)
    (dest/"human.json").write_text(json.dumps(model,indent=2))
    change.save(dest/"box-empty.npz")
    matcher.save(dest/"box-examples.npz")
    sim.save(dest/"synthetic.npz")
    manifest = dict(release=2, use="Offline research. No V4 or site calibration.",
        training={"human":"82 odd-numbered UWB participant or control sessions, 40 s each",
                  "box":"10 empty and 25 placed records from StaticSense training only",
                  "synthetic":"48 independent synthetic empty takes, seed 61001"},
        sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(dest.iterdir())})
    (dest/"manifest.json").write_text(json.dumps(manifest,indent=2))
    verify(dest)
    print("Saved and checked", dest)


if __name__ == "__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("data",type=Path)
    cli.add_argument("new_directory",type=Path)
    args=cli.parse_args()
    train(args.data,args.new_directory)
