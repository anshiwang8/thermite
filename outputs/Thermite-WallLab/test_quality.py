"""Additional firmware input and model regression tests. Offline, deterministic."""
import csv
import json
import shutil
import tempfile
import unittest
from pathlib import Path

import numpy as np

import frozen
import qualify
import walllab
from bench import trial
from scene import Capture, Examples, Model, wifi_features
from train_offline import train_human


class QA(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.dir = Path(d.name)
        self.model = Model.read(frozen.ROOT/"synthetic.npz")
        self.rng = np.random.default_rng(85901)

    def test_corrupt_model_detected(self):
        frozen.verify()
        root = self.dir/"models"
        shutil.copytree(frozen.ROOT, root)
        with (root/"box-empty.npz").open("ab") as f:
            f.write(b"x")
        with self.assertRaises(ValueError):
            frozen.verify(root)

    def test_reproduce_fit_and_groups(self):
        data = qualify.rows_from_csv()
        dev = [r for r in data if r["split"]=="dev"]
        test = [r for r in data if r["split"]=="test"]
        self.assertFalse({r['group'] for r in dev}&{r['group'] for r in test})
        fresh = train_human(dev)
        saved = json.loads((frozen.ROOT/"human.json").read_text())
        for k in ("mean","scale","weights","bias","peak_threshold"):
            np.testing.assert_allclose(fresh[k], saved[k], rtol=1e-9)
        report = qualify.human_report(data)
        self.assertEqual(report["test"]["decision"],dict(hits=47,misses=2,correct_negatives=10,false_alerts=2))
        self.assertEqual(report["test"]["logistic"]["hits"],43)

    def test_human_only_uses_signal(self):
        saved = json.loads((frozen.ROOT/"human.json").read_text())
        for row in qualify.rows_from_csv():
            no_labels = {k: row[k] for k in frozen.KEYS}
            self.assertEqual(frozen.human(row,saved),frozen.human(no_labels,saved))
        with self.assertRaises(ValueError):
            frozen.human(dict(peak=np.nan,band=3,variation=4),saved)

    def test_unrelated_csv_rejected(self):
        file = self.dir/"wrong.csv"
        np.savetxt(file,np.zeros((766,109)),delimiter=",")
        with self.assertRaises(ValueError):
            frozen.from_csv(file,json.loads((frozen.ROOT/"human.json").read_text()))

    def test_demo_cannot_score_live_data(self):
        live = trial(self.rng)
        for mod in (self.model, Model.read(frozen.ROOT/"box-empty.npz"),
                    Examples.read(frozen.ROOT/"box-examples.npz")):
            with self.assertRaises(ValueError):
                mod.evaluate(live)

    def test_varying_phase_and_removal(self):
        def read(amplitude):
            t = trial(self.rng,amplitude=amplitude,frequency=6.)
            return self.model.evaluate(Capture(self.model.kind,t.x))["result"]
        for _ in range(30):
            self.assertEqual(read(10), "CHANGE")
        self.assertEqual(read(0), "NO_EVIDENCE")

    def test_fixed_object_persistence_and_removal(self):
        # Change reflection phase between placements. Keep it fixed throughout each one.
        for phase in np.arange(8) * (np.pi/4):
            rng=np.random.default_rng(85901)
            for i in range(31):
                t=trial(rng,amplitude=10 if i<30 else 0,frequency=6.,phase=phase)
                r=self.model.evaluate(Capture(self.model.kind,t.x))
                self.assertEqual(r["result"],"CHANGE" if i<30 else "NO_EVIDENCE")

    def test_drift_abstention(self):
        for sign in (-1,1):
            t=trial(self.rng,drift=sign*.12)
            self.assertEqual(self.model.evaluate(Capture(self.model.kind,t.x))["result"],"RECHECK_BASELINE")

    def test_reject_broken_csi(self):
        for k,v in [("iq", [128]*100), ("age", True), ("ok",False), ("mode", "1"),("seq",[]),("ch",0)]:
            def samples():
                for i in range(100):
                    r=dict(iq=[12]*100,age=1,seq=i+1,ch=1,mode=1,rssi=-50)
                    r[k]=v
                    yield i/10,r
            with self.assertRaises(ValueError):
                walllab.csi(samples(),10,self.dir/"bad")
        for v in (-129,128,np.nan,np.inf):
            with self.assertRaises(ValueError):
                wifi_features(np.full((10,100),v))

    def test_clock_or_stream_reset(self):
        def samples():
            for i in range(100):
                yield i/10,dict(iq=[18]*100,age=1,seq=200+i if i<50 else i,ch=1,mode=1,rssi=-50)
        with self.assertRaisesRegex(ValueError,"restarted"):
            walllab.csi(samples(),10,self.dir/"reset")
        with self.assertRaises(ValueError):
            walllab.quality([0.1]*120,10,3)

    def test_duplicate_radar_frame(self):
        rows = [(i/10,dict(age=1, frame=413,targets=[[1,0,1000,0]])) for i in range(100)]
        with self.assertRaises(ValueError):
            walllab.radar(rows,10,self.dir/"frozen",500,3500)

    def test_corrupt_reports_cannot_mean_empty(self):
        bad = [None,{"age":0}, {"ok":False,"age":0,"targets":[]},
               {"age":1,"targets":[[1,1,1500]]}, {"age":1,"targets":[[2,0,1200,0]]*2},
               {"age":1,"targets":[[1,1,"0",1]]}]
        for row in bad:
            with self.assertRaises(ValueError):
                walllab.radar([(i/10,row) for i in range(100)],10,self.dir/"bad",500,3500)

    def test_recovery_with_sparse_losses(self):
        rows = [(i/10,dict(frame=i, age=0, targets=[[1,0,1000,0]] if 30<=i<60 else []))
                for i in range(100) if i%8]
        out = self.dir/"recovered"
        result = walllab.radar(rows,10,out,500,3500)
        self.assertEqual(result["status"],"TRACK")
        self.assertEqual(result["fraction"],.30)
        with self.assertRaises(FileExistsError):
            walllab.radar(rows,10,out,500,3500)


if __name__ == "__main__":
    unittest.main()
