"""Offline functional tests. These do not measure propagation or physical detection."""
import tempfile
import unittest
from pathlib import Path
import numpy as np
from bench import chirps, trial
from scene import Capture, Examples, Model, read_ramps, fit, spatial_contrast, wifi_features
from session import run
from walllab import csi, radar, scan
from scan_view import render
from replay import scores


class Lab(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(74)
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.d = Path(d.name)

    def test_stationary(self):
        refs = [trial(self.rng) for _ in range(14)]
        m = fit(refs[:8], refs[8:])
        m.save(self.d / "model")
        m = Model.read(self.d / "model")
        self.assertTrue(m.evaluate(refs[2])["reference"])
        t = trial(self.rng, 60, frequency=6)
        self.assertEqual(m.evaluate(t)["result"], "CHANGE")
        self.assertEqual(m.evaluate(t)["result"], "CHANGE")
        self.assertNotEqual(m.evaluate(trial(self.rng, 60, stop=15))["result"], "CHANGE")
        with self.assertRaises(ValueError):
            m.evaluate(Capture("different", t.x))
        with self.assertRaises(ValueError):
            fit(refs[:8], refs[7:])

    def test_export(self):
        i, q = chirps(self.rng)
        for letter, data in [("I",i), ("Q",q)]:
            with open(self.d/f"{letter}_FMCW_sawtooth.txt", "w") as fp:
                for j, row in enumerate(data):
                    fp.write("2026-01-01 10:00:01." + str(j) + "\t" + " ".join(map(str,row)) + "\n")
        t = read_ramps(self.d, 200, 200)
        self.assertEqual(t.x.shape, (75, 12))
        with self.assertRaises(ValueError):
            read_ramps(self.d, 100, 200)
        with open(self.d/"Q_FMCW_sawtooth.txt", "a") as fp:
            fp.write("1 " * 200 + "\n")
        with self.assertRaises(ValueError):
            read_ramps(self.d, 200, 200)

    def test_radar(self):
        def reports(ages=10, targets=None):
            return [(j/10, {"targets":targets or [],"age":ages}) for j in range(100)]
        gate = (500,3500)
        for index, target, result in [(0, [], "NO_EVIDENCE"),(1, [[1,0,1510,0]], "TRACK"),
                                      (2, [[1,40,490,40]], "NO_EVIDENCE")]:
            self.assertEqual(radar(reports(targets=target), 10, self.d/str(index), *gate)["status"],result)
        for rows in ([],reports(301),reports()[:30] + reports()[60:]):
            with self.assertRaises(ValueError):
                radar(rows, 10, self.d/"missing", *gate)

    def samples(self, placed):
        base = np.ones(50)*30
        if placed:
            base[5:17] *= 2
        for j in range(100):
            raw = np.zeros(100)
            raw[::2] = base + self.rng.normal(size=50)
            yield j/10, dict(seq=j+1,ch=1,mode=1,rssi=-54,age=12,iq=raw.round().tolist())

    def test_invalid_csi(self):
        with self.assertRaises(ValueError):
            wifi_features(np.zeros((2,100)))
        with self.assertRaises(ValueError):
            csi([next(self.samples(False))]*100, 10, self.d/"stale")
        with self.assertRaises(ValueError):
            csi([], 10, self.d/"empty")

    def test_blind_session(self):
        def mock(index, label, dest, seconds, delay, pair):
            csi(self.samples(label=="placed"), seconds, dest)
            return Capture.read(dest)
        f = self.d/"test"
        r = run(f, 10, 0, mock)
        self.assertEqual(r["placed"]["joint_flags"], 10)
        self.assertEqual(r["empty"]["joint_flags"], 0)
        take = Capture.read(next(f.glob("??-test-placed.npz")))
        self.assertEqual(Examples.read(f/"examples.npz").evaluate(take)["votes"],5)
        self.assertFalse(Model.read(f/"scene.npz").evaluate(take)["reference"])

    def test_scan(self):
        for i in range(15):
            trial(self.rng, 10 if 5 <= i <= 7 else 0).save(self.d / f"{i:02}.npz")
        scan(self.d, self.d/"trace.csv")
        render(self.d/"trace.csv",self.d/"view.html")
        self.assertIn("data:image/png", (self.d/"view.html").read_text(encoding="utf8"))
        self.assertTrue(np.allclose(spatial_contrast(np.ones((13,7))), 0))

    def test_spectrum(self):
        x = self.rng.normal(size=(680, 50))
        d = np.linspace(.5, 6., 50)
        low = scores(d, x)["peak"]
        x[:, 6] += np.sin(np.arange(680)*np.pi*2*.25 / 17)*10
        self.assertGreater(scores(d, x)["peak"], low*10)


if __name__ == "__main__":
    unittest.main()
