"""Local measurements and fixed-scene comparisons for Thermite. Run with --help."""
import argparse
from collections import Counter
import http.client
import json
from pathlib import Path
import time
import numpy as np
from scene import Capture, Examples, Model, blocks, fit, read_ramps, spatial_contrast, wifi_features

ADDRESS = "192.168.4.1"


def poll(endpoint, seconds, delay):
    if not 10 <= seconds <= 600 or not 0 <= delay <= 600:
        raise ValueError("Use 10 to 600 seconds of data and a 0 to 600 second delay")
    print(f"Settle for {delay}s. Recording /{endpoint} for {seconds}s.", flush=True)
    time.sleep(delay)
    t0 = time.monotonic()
    while time.monotonic() - t0 < seconds:
        start = time.monotonic()
        conn = http.client.HTTPConnection(ADDRESS, timeout=0.7)
        try:
            conn.request("GET", "/" + endpoint, headers={"Connection": "close"})
            r = conn.getresponse()
            if r.status == 404:
                raise RuntimeError(f"Missing /{endpoint}. Check firmware")
            if r.status == 503:
                raise RuntimeError("Check CSI init and connect only one client")
            if r.status == 200:
                info = json.loads(r.read(2048))
                if isinstance(info, dict) and info.get("ok") is True:
                    yield time.monotonic() - t0, info
        except (OSError, http.client.HTTPException, json.JSONDecodeError):
            pass
        finally:
            conn.close()
        time.sleep(max(0.0, 0.10 - (time.monotonic() - start)))


def quality(t, seconds, min_rate):
    if (not t or not np.isfinite(t).all() or min(t)<0 or max(t)>seconds+1 or
            np.any(np.diff(t)<=0) or len(t) < seconds * min_rate or
            max(np.diff([0, *t, seconds])) > 1.5):
        raise ValueError("Insufficient fresh data or long gap. Check the link. Trial is invalid")


def integer(value, lo, hi):
    return type(value) is int and lo <= value <= hi


def valid_report(r, age):
    return isinstance(r,dict) and r.get("ok", True) is True and integer(r.get("age"),0,age)


def csi(rows, seconds, output):
    seen, valid = set(), []
    for t, r in rows:
        if (not valid_report(r,400) or not integer(r.get("seq"),1,2**32-1) or
                r["seq"] in seen or not integer(r.get("mode"),0,1) or
                not integer(r.get("ch"),1,14) or not integer(r.get("rssi"),-128,0) or
                not isinstance(r.get("iq"),list) or len(r["iq"]) != 100 or
                not all(type(v) in (int,float) and -128 <= v <= 127 and int(v)==v for v in r["iq"])):
            continue
        if valid and r["seq"] < valid[-1][1]["seq"]:
            raise ValueError("CSI stream restarted during recording")
        valid.append((t, r))
        seen.add(r["seq"])
    if not valid:
        raise ValueError("No fresh CSI. Confirm one associated 2.4 GHz OFDM client and Lab firmware")
    layout = lambda r: (r["ch"], r["mode"])
    (ch, mode), _ = Counter(layout(r) for _, r in valid).most_common(1)[0]
    valid = [(t, r) for t, r in valid if layout(r) == (ch, mode)]
    ts, data = zip(*valid)
    quality(ts, seconds, 3)
    raw = np.array([r["iq"] for r in data], dtype=float)
    kind = f"wifi-ht20-ch{ch}-mode{mode}"
    take = Capture(kind, wifi_features(raw))
    take.save(output, iq=raw, seconds=ts, rssi=[r["rssi"] for r in data])
    return {"samples": len(ts), "config": kind, "file": str(output)}


def radar(rows, seconds, output, low, high):
    if not 0 <= low < high <= 8000:
        raise ValueError("Check forward gate (millimeters)")
    events, frames = [], set()
    for t, r in rows:
        if not valid_report(r,300):
            continue
        targets = r.get("targets")
        if (not isinstance(targets,list) or len(targets)>3 or
                not all(isinstance(p,list) and len(p)==4 and integer(p[0],1,3)
                        and all(integer(v,-32767,32767) for v in p[1:]) for p in targets)
                or len({p[0] for p in targets})!=len(targets)):
            continue
        if "frame" in r:
            if not integer(r["frame"],0,2**32-1) or r["frame"] in frames:
                continue
            frames.add(r["frame"])
        valid = [p for p in targets if low <= p[2] <= high]
        # Speed zero is deliberately allowed. Count only observed states, not people.
        events.append((t, bool(valid)))
    quality([t for t, _ in events], seconds, 3)
    # One vote per 0.5 s with a 3-of-4 rule. HTTP polling can repeat a frame.
    windows = []
    for j in range(seconds * 2):
        samples = [v for t, v in events if j <= t * 2 < j + 1]
        windows.append(int(sum(samples) * 2 >= len(samples)) if len(samples) >= 2 else None)
    if windows.count(None) > 0.1 * len(windows):
        raise ValueError("Too many missing radar windows")
    valid = [v for v in windows if v is not None]
    hit = any(None not in windows[i:i+4] and sum(windows[i:i+4]) >= 3
              for i in range(len(windows)-3))
    result = dict(status="TRACK" if hit else "NO_EVIDENCE", y_mm=[low, high],
                  fraction=round(sum(valid) / len(valid), 3), valid_windows=len(valid))
    with open(output, "x", encoding="utf8") as f:
        json.dump(dict(**result, half_second_votes=windows), f, indent=2)
    return result


def folder(d):
    return [Capture.read(p) for p in sorted(Path(d).glob("*.npz"))]


def scan(directory, dest):
    paths = sorted(Path(directory).glob("*.npz"))
    takes = [Capture.read(p) for p in paths]
    if len(takes) < 11 or len({t.kind for t in takes}) != 1 or not takes[0].kind.startswith("urad"):
        raise ValueError("Use >=11 matching uRAD position captures. Zero-pad names in scan order")
    if len(set(t.key() for t in takes)) != len(takes):
        raise ValueError("Duplicate capture in scan")
    y = np.stack([np.median(blocks(t.x), axis=0) for t in takes])
    a = spatial_contrast(y)
    with open(dest, "x", encoding="utf8") as f:
        f.write("position_index," + ",".join(f"bin{j+2}_dB" for j in range(y.shape[1])) + "\n")
        for j, row in enumerate(a):
            f.write(str(j) + "," + ",".join(f"{d:.4f}" for d in row) + "\n")
    return {"status":"SPATIAL_CONTRAST_ONLY", "order":[p.name for p in paths]}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cmd = cli.add_subparsers(dest="action", required=True)
    for name in ("csi", "radar"):
        p = cmd.add_parser(name, help="Record the connected Thermite over its private Wi-Fi")
        p.add_argument("output")
        p.add_argument("--seconds", type=int, default=20)
        p.add_argument("--delay", type=int, default=15)
        if name == "radar":
            p.add_argument("--low", type=int, default=500)
            p.add_argument("--high", type=int, default=3500)
    p = cmd.add_parser("urad", help="Read one Mode 2 I/Q folder")
    p.add_argument("folder")
    p.add_argument("output")
    p.add_argument("--ns", required=True, type=int)
    p.add_argument("--bw", required=True, type=int, help="actual sampled bandwidth in MHz")
    for name in ("fit", "learn"):
        p = cmd.add_parser(name, help="Learn empty scene" if name == "fit" else "Fit supervised examples")
        p.add_argument("empty")
        p.add_argument("calibration" if name == "fit" else "placed")
        p.add_argument("model")
    p = cmd.add_parser("check", help="Check a new take against frozen references")
    p.add_argument("model")
    p.add_argument("take")
    p.add_argument("--examples")
    p = cmd.add_parser("scan", help="Compare lateral radar stops without an empty baseline")
    p.add_argument("directory")
    p.add_argument("csv")
    a = cli.parse_args()
    for field in ("output", "csv"):
        if hasattr(a, field):
            p = Path(getattr(a, field))
            if p.exists():
                raise FileExistsError(str(p))
            p.parent.mkdir(parents=True, exist_ok=True)
    if a.action == "csi":
        return csi(poll("csi", a.seconds, a.delay), a.seconds, a.output)
    if a.action == "radar":
        return radar(poll("state", a.seconds, a.delay), a.seconds, a.output, a.low, a.high)
    if a.action == "urad":
        take = read_ramps(a.folder, a.ns, a.bw)
        take.save(a.output)
        return {"config":take.kind, "chirps":len(take.x)}
    if a.action == "scan":
        return scan(a.directory, a.csv)
    if a.action == "check":
        take = Capture.read(a.take)
        result = Model.read(a.model).evaluate(take)
        if a.examples:
            result.update(Examples.read(a.examples).evaluate(take))
        if result["reference"] or result.get("known_take"):
            raise ValueError("This is a training or calibration recording. Use a fresh take")
        if a.examples:
            result["agreement"] = (result["result"] == "CHANGE" and result["match"] == "PLACED_LIKE")
        return result
    if a.action == "fit":
        model = fit(folder(a.empty), folder(a.calibration))
    else:
        model = Examples.learn(folder(a.empty), folder(a.placed))
    model.save(a.model)
    return dict(model=a.model, kind=model.kind)


if __name__ == "__main__":
    try:
        print(json.dumps(main(), indent=2))
    except (KeyError, ValueError, RuntimeError, OSError) as error:
        raise SystemExit(f"INVALID: {error}")
