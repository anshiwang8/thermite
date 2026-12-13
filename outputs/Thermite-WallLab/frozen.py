"""Read-only inference and integrity checks for offline research models."""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from scene import Model, Capture
import replay

ROOT = Path(__file__).resolve().parent / "frozen_models"
KEYS = ("variation", "peak", "band")


def verify(root=ROOT):
    man = json.loads((root / "manifest.json").read_text())
    for name in ("human.json", "box-empty.npz", "box-examples.npz", "synthetic.npz"):
        if hashlib.sha256((root / name).read_bytes()).hexdigest() != man["sha256"][name]:
            raise ValueError(f"Model checksum mismatch: {name}")
    return man


def vector(row):
    v = np.array([float(row[key]) for key in KEYS])
    if not np.isfinite(v).all() or np.any(v <= 0):
        raise ValueError("Invalid spectral features")
    return np.log(v)


def human(row, model):
    if tuple(model["features"]) != KEYS or model["format"] != "X4M200-10779256-17Hz-40s":
        raise ValueError("Incompatible model")
    x = (vector(row) - model["mean"]) / model["scale"]
    margin = float(x @ model["weights"] + model["bias"])
    if not np.isfinite(margin):
        raise ValueError("Invalid margin")
    return {"logistic": "FLAG" if margin > 0 else "NO_EVIDENCE", "margin": margin,
            "decision": "FLAG" if float(row["peak"]) > model["peak_threshold"] else "NO_EVIDENCE"}


def from_csv(path, model):
    # This input is a single original session from Zenodo 10779256.
    a = np.loadtxt(path, delimiter=",", max_rows=766)
    if (a.shape != (766, 109) or not np.isfinite(a).all() or
            not np.allclose(a[0], .488631977 + np.arange(109)*.051440329, atol=.0002)):
        raise ValueError("Expected distance header and >=45 seconds of original 17 Hz X4M200 data")
    return human(replay.scores(a[0], a[86:]), model)


def radar_demo(root=ROOT):
    from bench import trial
    verify(root)
    model = Model.read(root / "synthetic.npz")
    rng = np.random.default_rng(9542)
    for label, kw in [("empty", {}), ("fixed", dict(amplitude=10, frequency=6)),
                      ("removed", {}), ("temporary", dict(amplitude=10, stop=15))]:
        sample = trial(rng, **kw)
        result = model.evaluate(Capture("simulated-only-v1", sample.x))
        print("Simulation", label, result["result"], "score", round(result["score"], 2))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--session", type=Path, help="One X4M200 original session CSV (17 Hz)")
    args = p.parse_args()
    verify()
    if args.session:
        print(json.dumps(from_csv(args.session,json.loads((ROOT/"human.json").read_text())),indent=2))
    else:
        radar_demo()
