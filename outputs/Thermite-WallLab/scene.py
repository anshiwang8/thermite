"""Learn a fixed scene from repeated independent empty captures. NumPy only."""
from dataclasses import dataclass
from pathlib import Path
import hashlib
import numpy as np


def wifi_features(iq):
    """LLTF I/Q pairs for 50 active subcarriers. Remove packet-wide gain."""
    a = np.asarray(iq, dtype=float)
    if (a.ndim != 2 or not len(a) or a.shape[1] != 100 or not np.isfinite(a).all()
            or a.min() < -128 or a.max() > 127):
        raise ValueError("Expected 50 finite signed channel pairs per row")
    amp = np.hypot(a[:, 0::2], a[:, 1::2])
    if np.median(amp, axis=1).min() < 2:
        raise ValueError("Blank or excessively quantized channel samples")
    db = 20 * np.log10(np.maximum(amp, 1))
    return db - np.median(db, axis=1, keepdims=True)


def spectral_features(i, q, bins):
    """Stationary energy from FMCW up-ramps. Never subtract the slow-time mean."""
    if i.ndim != 2 or i.shape != q.shape or not (3 <= bins < i.shape[1] // 2):
        raise ValueError("Incompatible I/Q shapes or invalid number of bins")
    if not np.isfinite(i).all() or not np.isfinite(q).all():
        raise ValueError("Invalid I/Q")
    z = i.astype(float) + 1j * q
    if (z.std(axis=1) == 0).any():
        raise ValueError("Flat chirp")
    z -= z.mean(axis=1, keepdims=True)  # ADC bias within each chirp
    spec = abs(np.fft.fft(z * np.hanning(z.shape[1])[None, :], axis=1))
    idx = np.arange(2, 2 + bins)
    # Fold the two beat signs. Ignore DC and nearest leakage bin.
    return 20 * np.log10(np.maximum(1e-9, np.hypot(spec[:, idx], spec[:, -idx])))


def blocks(x):
    if x.ndim != 2 or len(x) < 25 or x.shape[1] < 3 or not np.isfinite(x).all():
        raise ValueError("Need at least 25 valid rows per recording")
    return np.stack([np.median(a, axis=0) for a in np.array_split(x, 5)])


@dataclass
class Capture:
    kind: str
    x: np.ndarray

    def key(self):
        return hashlib.sha256(np.ascontiguousarray(self.x).tobytes()).hexdigest()

    def save(self, path, **extras):
        blocks(self.x)
        with open(path, "xb") as f:
            np.savez_compressed(f, kind=self.kind, x=self.x, **extras)

    @staticmethod
    def read(path):
        with np.load(path, allow_pickle=False) as f:
            return Capture(str(f["kind"]), f["x"])


@dataclass
class Model:
    kind: str
    center: np.ndarray
    scale: np.ndarray
    axis: np.ndarray
    threshold: float
    max_spread: float
    reference_keys: np.ndarray
    drift_limit: float = np.inf

    def drift(self, profile):
        # Robust displacement along the main nuisance direction. A single anomalous
        # bin can dominate a dot product, so use a median of the largest loadings.
        mask = abs(self.axis) >= max(.4*abs(self.axis).max(), .01)
        if mask.sum() < 3:
            return 0.
        z = (profile - self.center) / self.scale
        # A Hann-windowed local peak can contaminate three neighboring bins.
        # Estimate drift from other bins if that peak dominates the scene.
        k = 1 + int(np.argmax(np.convolve(z*z, np.ones(3), mode="valid")))
        others = mask & (abs(np.arange(len(z)) - k) > 1)
        if others.sum() >= 3 and np.max(abs(z)) > 6 * max(1.,float(np.median(abs(z)))):
            mask = others
        return float(abs(np.median(z[mask] / self.axis[mask])))

    def residual(self, x):
        # Retain 25% of the dominant drift component so aligned changes are not lost.
        z = (x - self.center) / self.scale
        return z - 0.75 * (z @ self.axis)[:, None] * self.axis[None, :]

    def evaluate(self, capture):
        if capture.kind != self.kind or capture.x.shape[1] != len(self.center):
            raise ValueError("Capture configuration differs from reference")
        grouped = blocks(capture.x)
        b = self.residual(grouped)
        # Same feature must depart in the same direction in >=4 of 5 blocks.
        s = np.sort(b, axis=0)
        stable = np.maximum(0, np.maximum(s[1], -s[-2]))
        k = 5 if self.kind.startswith("wifi") else 1
        score = float(np.sort(stable)[-k:].mean())
        spread = float(np.max(np.sqrt(np.mean((b - np.median(b, axis=0)) ** 2, axis=1))))
        verdict = "UNSTABLE" if spread > self.max_spread else (
            "CHANGE" if score > self.threshold else "NO_EVIDENCE")
        extra = {}
        if np.isfinite(self.drift_limit):
            drift = self.drift(np.median(grouped,axis=0))
            extra = dict(drift=drift, drift_limit=float(self.drift_limit))
            if drift > self.drift_limit:
                verdict = "RECHECK_BASELINE"
        return dict(result=verdict, score=score, threshold=float(self.threshold),
                    spread=spread, limit=float(self.max_spread),
                    strongest=int(np.argmax(stable)), reference=capture.key() in self.reference_keys, **extra)

    def save(self, path):
        with open(path, "xb") as f:
            np.savez_compressed(f, **vars(self))

    @staticmethod
    def read(path):
        with np.load(path, allow_pickle=False) as f:
            return Model(str(f["kind"]), f["center"], f["scale"], f["axis"],
                         float(f["threshold"]), float(f["max_spread"]), f["reference_keys"],
                         float(f["drift_limit"]) if "drift_limit" in f else np.inf)


def fit(train, calibration, *, guard=None):
    if len(train) < 6 or len(calibration) < 4:
        raise ValueError("Use 6+ independent empty training and 4+ different empty calibration takes")
    refs = list(train) + list(calibration)
    if len({(r.kind, r.x.shape[1]) for r in refs}) != 1:
        raise ValueError("Cannot mix channel, PHY or radar settings")
    keys = [r.key() for r in refs]
    if len(set(keys)) != len(keys):
        raise ValueError("Duplicate take detected")
    profiles = np.vstack([blocks(r.x) for r in train])
    center = np.median(profiles, axis=0)
    scale = np.maximum(0.20, 1.4826 * np.median(abs(profiles - center), axis=0))
    z = np.clip((profiles - center) / scale, -6, 6)
    _, sv, vt = np.linalg.svd(z - z.mean(axis=0), full_matrices=False)
    axis = vt[0] if sv[0] > 1e-9 else np.zeros_like(center)
    model = Model(refs[0].kind, center, scale, axis, 0., np.inf, np.array(keys))
    normal = [model.evaluate(r) for r in calibration]
    model.threshold = max(1.0, 1.15 * max(r["score"] for r in normal))
    model.max_spread = max(2.0, 1.5 * max(r["spread"] for r in normal))
    if guard is None:
        guard = model.kind.startswith("urad-mode2")
    if guard:
        drifts = [model.drift(np.median(blocks(r.x),axis=0)) for r in refs]
        model.drift_limit = max(3., 1.25 * max(drifts))
    return model


def spatial_contrast(profiles):
    """Compare positions, never time points. No empty reference required."""
    if profiles.ndim != 2 or len(profiles) < 11 or not np.isfinite(profiles).all():
        raise ValueError("Need at least 11 finite profiles at distinct lateral stops")
    return profiles - np.median(profiles, axis=0, keepdims=True)


def read_ramps(folder, ns, width, bins=12):
    """Read uRAD USB SDK1.1 GUI Mode 2. Timestamps can precede or follow samples."""
    matrices, stamps = [], []
    if not (50 <= ns <= 200 and 50 <= width <= 240):
        raise ValueError("Check Mode 2 ramp sample count and bandwidth")
    for letter in "IQ":
        x, times = [], []
        path = Path(folder) / (letter + "_FMCW_sawtooth.txt")
        with open(path, encoding="utf-8-sig") as fp:
            for j, line in enumerate(fp, 1):
                if not line.strip():
                    continue
                parts = line.replace(",", " ").replace(";", " ").split()
                if len(parts) == ns:
                    values, stamp = parts, ()
                elif len(parts) == ns+2 and (":" in parts[0] or ":" in parts[1]):
                    values, stamp = parts[2:], tuple(parts[:2])
                elif len(parts) == ns+2 and (":" in parts[-1] or ":" in parts[-2]):
                    values, stamp = parts[:-2], tuple(parts[-2:])
                else:
                    raise ValueError(f"Unrecognized format at {path}, row {j}. Check Ns and timestamp format")
                times.append(stamp)
                x.append([float(v) for v in values])
        matrices.append(np.array(x))
        stamps.append(times)
    if stamps[0] != stamps[1]:
        raise ValueError("I and Q counts or timestamps differ. Export synchronized rows")
    return Capture(f"urad-mode2-n{ns}-bw{width}-k{bins}", spectral_features(*matrices, bins))


@dataclass
class Examples:
    """Optional supervised similarity check using a single profile per independent take."""
    kind: str
    profiles: np.ndarray
    labels: np.ndarray
    keys: np.ndarray

    @classmethod
    def learn(cls, empty, placed):
        if min(len(empty), len(placed)) < 6:
            raise ValueError("Need 6+ different takes with the scene empty and 6+ with an object")
        refs = list(empty) + list(placed)
        if len({(r.kind, r.x.shape[1]) for r in refs}) != 1:
            raise ValueError("Settings must match")
        keys = [r.key() for r in refs]
        if len(set(keys)) != len(keys):
            raise ValueError("Duplicate reference take")
        x = np.stack([np.median(blocks(r.x), axis=0) for r in refs])
        return cls(refs[0].kind, x, np.arange(len(refs)) >= len(empty), np.array(keys))

    def evaluate(self, take):
        if take.kind != self.kind or take.x.shape[1] != self.profiles.shape[1]:
            raise ValueError("Capture and examples do not match")
        distances = np.linalg.norm(blocks(take.x)[:, None, :] - self.profiles, axis=2)
        votes = int((self.labels[distances.argsort(axis=1)[:, :3]].sum(axis=1) >= 2).sum())
        result = "PLACED_LIKE" if votes >= 4 else ("BASELINE_LIKE" if votes <= 1 else "MIXED")
        return dict(match=result, votes=votes, known_take=take.key() in self.keys)

    def save(self, path):
        with open(path, "xb") as fp:
            np.savez_compressed(fp, **vars(self))

    @classmethod
    def read(cls, path):
        with np.load(path, allow_pickle=False) as f:
            return cls(str(f["kind"]), f["profiles"], f["labels"], f["keys"])
