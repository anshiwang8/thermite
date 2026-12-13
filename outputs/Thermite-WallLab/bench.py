"""Synthetic I/Q sensitivity exercise for the fixed radar. This is not physical test data."""
import csv
import numpy as np
from scene import Capture, fit, spectral_features, Examples


def chirps(rng, amplitude=0, stop=75, drift=0, frequency=None, phase=None):
    # Arbitrary ADC units. Static reflector phase is constant across each trial.
    t = np.arange(200) / 200
    arg = 2j*np.pi*t
    target = rng.uniform(2.5, 10.5) if frequency is None else frequency
    room = sum(a*np.exp(arg*f + 1j*(p + rng.normal(0, 0.01) + drift*f))
               for f, a, p in [(0.55, 600, 2.1), (2.3, 70, .3), (4.1, 33, 1.1),
                               (5.3, 26, 1.6), (8.1, 10, 1.2), (11.4, 22, .2)])
    size = (75, 200)
    x = 2048+2048j + room*rng.normal(1, .007) + 5*(rng.normal(size=size)+1j*rng.normal(size=size))
    if phase is None:
        phase = rng.uniform(0, 2*np.pi)
    x[:stop] += amplitude*np.exp(arg*target + 1j*phase)
    return x.real.round(), x.imag.round()


def trial(rng, *args, **kwargs):
    return Capture("urad-mode2-n200-bw200-k12",
                   spectral_features(*chirps(rng, *args, **kwargs), 12))


def stress(path):
    rng = np.random.default_rng(454)
    empty = [trial(rng) for _ in range(20)]
    # Preserve the unguarded comparison published in the original guide.
    model = fit(empty[:12], empty[12:], guard=False)
    extra = np.random.default_rng(701)
    varied = [trial(extra, drift=float(d)) for d in np.tile(np.linspace(-.025, .025, 10), 2)]
    wider = fit(empty[:12] + varied[:10], empty[12:] + varied[10:], guard=False)
    match = Examples.learn(empty, [trial(rng, 10.) for _ in range(20)])
    rows = []
    for name, params in [
            ("empty", {}), ("short_transient", dict(amplitude=10, stop=15)),
            ("empty_drift", dict(drift=.02)), ("fixed_1", dict(amplitude=1)),
            ("fixed_3", dict(amplitude=3)), ("fixed_10", dict(amplitude=10))]:
        tests = [trial(rng, **params) for _ in range(100)]
        results = [model.evaluate(t) for t in tests]
        row = dict(case=name, trials=len(tests),
                   changes=sum(r["result"] == "CHANGE" for r in results),
                   unstable=sum(r["result"] == "UNSTABLE" for r in results),
                   wider_changes=sum(wider.evaluate(t)["result"] == "CHANGE" for t in tests),
                   both=sum(r["result"] == "CHANGE" and match.evaluate(t)["match"] ==
                            "PLACED_LIKE" for r, t in zip(results, tests)))
        rows.append(row)
        print(row)
    with open(path, "w", newline="", encoding="utf8") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    stress("synthetic.csv")
