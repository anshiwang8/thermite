"""Thermite V5 one-client bench check. Explicit --live only. No coordinate logging.
Requires Python 3.9 or later. Uses the controller's fixed local address only.
"""
from collections import Counter
from http.client import HTTPConnection, HTTPException
from time import monotonic, sleep
import argparse
import json

HOST = "192.168.4.1"
COUNTERS = ("seq", "bad", "rejected", "errors")
ALLOWED = ("live", "waiting", "stale", "range", "framing", "uart", "changing", "resuming")


def summary(raw):
    """Return only link diagnostics and battery. Discard all coordinate fields."""
    if not isinstance(raw, dict):
        raise ValueError("Not a V5 report")
    if raw.get("status") not in ALLOWED or raw.get("ttl") != 1000:
        raise ValueError("Missing V5 status")
    if raw.get("ok") is not (raw["status"] == "live"):
        raise ValueError("Inconsistent freshness")
    for k in COUNTERS + ("age",):
        if type(raw.get(k)) is not int or not 0 <= raw[k] <= 0xFFFFFFFF:
            raise ValueError("Bad counter")
    if type(raw.get("mv")) is not int:
        raise ValueError("Bad voltage field")
    if raw["ok"] and raw["age"] >= raw["ttl"]:
        raise ValueError("Expired report")
    return {key: raw[key] for key in COUNTERS + ("status", "age", "mv")}


def read():
    conn = HTTPConnection(HOST, timeout=1.1)
    try:
        conn.request("GET", "/state", headers={"Connection": "close", "Cache-Control": "no-cache"})
        response = conn.getresponse()
        if response.status != 200 or response.getheader("Content-Type", "").split(";")[0] != "application/json":
            raise ValueError("Unexpected response")
        data = response.read(1025)
        if len(data) > 1024:
            raise ValueError("Response too large")
        return summary(json.loads(data))
    finally:
        conn.close()


class Bench:
    def __init__(self):
        self.states = Counter()
        self.delta = Counter()
        self.resets = 0
        self.prev = None
        self.seen = None
        self.stamp = None
        self.start_mv = None
        self.end_mv = None
        self.low_mv = None
        self.worst_age = 0

    def record(self, at, report=None, problem="offline"):
        if report is None:
            self.states[problem] += 1
            return
        state = report["status"]
        if self.prev:
            if any(report[k] < self.prev[k] for k in COUNTERS):
                self.resets += 1
                self.seen = None
            else:
                for k in COUNTERS:
                    self.delta[k] += report[k] - self.prev[k]
        if state == "live":
            stamp = at - report["age"]/1000
            if self.seen == report["seq"]:
                stamp = min(self.stamp, stamp)
            self.seen = report["seq"]
            self.stamp = stamp
            if at - stamp >= 1.0:
                state = "frozen"
            else:
                self.worst_age = max(self.worst_age, round(1000*(at-stamp)))
        if 0 < report["mv"] < 10000:
            self.end_mv = report["mv"]
            self.low_mv = min(self.end_mv, self.low_mv or self.end_mv)
            if self.start_mv is None:
                self.start_mv = self.end_mv
        self.states[state] += 1
        self.prev = report

    def result(self):
        total = sum(self.states.values())
        print(f"Fresh reads    {self.states['live']} of {total}")
        for name, count in sorted(self.states.items()):
            if name != "live":
                print(f"  {name:<14} {count}")
        print("Observed increases between successful reads")
        for label, name in zip(("Frames", "Bad framing", "Filtered", "UART errors"), COUNTERS):
            print(f"  {label:<14} {self.delta[name]}")
        print(f"Counter drops  {self.resets} (restart or rollover)")
        if self.states["live"]:
            print(f"Oldest accepted sample    {self.worst_age} ms at the controller, excluding network delay")
        if self.start_mv is not None:
            print(f"Battery readout in mV     first {self.start_mv}, last {self.end_mv}, minimum {self.low_mv}")
        else:
            print("Battery readout unavailable")
        print("Link observations only. No conclusion about occupancy, range, battery life or wall performance.")
        return self.states["live"] > 0 and self.delta["seq"] > 0


def self_test():
    p = dict(status="live", ttl=1000, ok=True, mv=3960, age=15, seq=5,
             bad=0, rejected=0, errors=0, targets=[[1,1200,1600,0]])
    b = Bench()
    redacted = summary(p)
    assert "targets" not in redacted
    b.record(0, redacted)
    b.record(1.1, redacted)
    b.record(1.2)
    b.record(1.4, summary(dict(p, status="stale", ok=False, seq=6, age=1200, bad=1, mv=3820)))
    b.record(1.9, summary(dict(p, seq=8, bad=1)))
    b.record(2, summary(dict(p, seq=1)))
    assert b.states == Counter(live=3, stale=1, offline=1, frozen=1)
    assert b.delta["seq"] == 3 and b.delta["bad"] == 1 and b.resets == 1 and b.low_mv == 3820
    for case in [dict(p, age=1000), dict(p, seq=-1), dict(p, errors=True), dict(p, ok=False), {}]:
        try:
            summary(case)
        except ValueError:
            continue
        raise AssertionError("Invalid report accepted")
    print("PASS  Offline bench self-test. Redaction, repeated-frame expiry, faults, restart and voltage trend.")


def run(seconds):
    b = Bench()
    print(f"Reading local Thermite status for {seconds} seconds. Ctrl+C ends the check.")
    start = monotonic()
    try:
        while monotonic()-start < seconds:
            at = monotonic()
            try:
                result = read()
                if result["status"] == "live" and monotonic()-at+result["age"]/1000 >= 1:
                    b.record(at, problem="delayed")
                else:
                    b.record(at, result)
            except (OSError, HTTPException):
                b.record(at)
            except (ValueError, UnicodeError):
                b.record(at, problem="invalid")
            sleep(max(0, min(.25, seconds-(monotonic()-start))))
    except KeyboardInterrupt:
        print("Stopped early.")
    return b.result()


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__)
    group = a.add_mutually_exclusive_group(required=True)
    group.add_argument("--live", action="store_true", help="Read /state on the controller network")
    group.add_argument("--self-test", action="store_true", help="Run offline checks with no network access")
    a.add_argument("--seconds", type=int, default=60, help="Length of live check, 5 to 3600 seconds")
    opts = a.parse_args()
    if opts.self_test:
        self_test()
    else:
        if not 5 <= opts.seconds <= 3600:
            a.error("Use 5 through 3600 seconds.")
        raise SystemExit(0 if run(opts.seconds) else 2)
