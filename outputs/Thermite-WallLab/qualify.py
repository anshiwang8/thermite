"""Re-evaluate frozen models. Run without arguments for the portable checks."""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import zipfile
import numpy as np
import replay
from frozen import ROOT, verify, human, from_csv
from scene import Model, Examples, Capture
from static_replay import load
from bench import trial
from train_offline import train_human, CSI_SHA

HERE = Path(__file__).resolve().parent


def matrix(pairs):
    counts = Counter((int(y),int(a)) for y,a in pairs)
    return dict(hits=counts[1,1], misses=counts[1,0], false_alerts=counts[0,1],
                correct_negatives=counts[0,0])


def rows_from_csv():
    with (HERE/"replay_results.csv").open() as f:
        return [dict(r, occupied=int(r["occupied"]), group=int(r["group"]),
                     **{k:float(r[k]) for k in ("variation","peak","band")}) for r in csv.DictReader(f)]


def human_report(records):
    model = json.loads((ROOT/"human.json").read_text())
    dev = [r for r in records if r["split"]=="dev"]
    test = [r for r in records if r["split"]=="test"]
    if (len(test)!=61 or model["train_keys"]!=sorted(r["block"] for r in dev)
            or set(model["train_keys"]).intersection(r["block"] for r in test)):
        raise ValueError("Split or integrity mismatch")
    report = {}
    def compare(label, evaluated):
        report[label]={k:matrix((r["occupied"],out[k]=="FLAG") for r,out in evaluated)
                       for k in ("decision","logistic")}
    compare("test",[(r,human(r,model)) for r in test])
    for scene in ("Standing","Lying Down"):
        alt = train_human([r for r in dev if r["scene"]!=scene])
        compare("transfer_to_"+scene,[(r,human(r,alt)) for r in test if r["scene"]==scene])
    cv=[]
    for i in sorted({r["group"] for r in dev}):
        fold = train_human([r for r in dev if r["group"]!=i])
        cv.extend((r,human(r,fold)) for r in dev if r["group"]==i)
    compare("dev_leave_one_group_out",cv)
    return report


def radio_report(path):
    with path.open("rb") as fp:
        if hashlib.file_digest(fp,"sha256").hexdigest()!=CSI_SHA:
            raise ValueError("StaticSense archive mismatch")
    m = Model.read(ROOT/"box-empty.npz")
    e = Examples.read(ROOT/"box-examples.npz")
    outcomes = []
    with zipfile.ZipFile(path) as z:
        for name in sorted(z.namelist()):
            if "/data_sample/dataset_test/" not in name or not name.endswith(".csv"):
                continue
            t = load(z,name)
            a,b = m.evaluate(t), e.evaluate(t)
            if a["reference"] or b["known_take"]:
                raise ValueError("Start over with independent groups")
            outcomes.append(("/empty/" not in name, a["result"], b["match"]))
    if len(outcomes)!=35:
        raise ValueError("Missing StaticSense trials")
    return dict(change=matrix((y,a=="CHANGE") for y,a,b in outcomes),
                both=matrix((y,a=="CHANGE" and b=="PLACED_LIKE") for y,a,b in outcomes),
                unstable=sum(a=="UNSTABLE" for y,a,b in outcomes),
                mixed=sum(b=="MIXED" for y,a,b in outcomes))


def simulate():
    conditions = {
        "empty":{}, "drift_in_range":{"drift":.02}, "drift_beyond_training":{"drift":.12},
        "drift_reverse":{"drift":-.12}, "drift_mid":{"drift":.06},
        "brief":{"amplitude":10,"stop":15}, "early_removal":{"amplitude":10,"stop":45},
        "weak":{"amplitude":1}, "moderate":{"amplitude":3}, "strong":{"amplitude":10},
        "weak_near_wall":{"amplitude":1,"frequency":2.3},
        "strong_near_wall":{"amplitude":10,"frequency":2.3},
        "strong_with_drift":{"amplitude":10,"drift":.02},
        "strong_with_severe_drift":{"amplitude":10,"drift":.12},
        "strong_with_reverse_drift":{"amplitude":10,"drift":-.12},
        "strong_outside_gate":{"amplitude":10,"frequency":25.0}
    }
    model = Model.read(ROOT/"synthetic.npz")
    stats = []
    # Pair the random nuisance terms across conditions. No seed was used in fitting.
    for seed in range(71021,71031):
        for name, params in conditions.items():
            rng = np.random.default_rng(seed)
            counts = Counter()
            unguarded=0
            for _ in range(50):
                # Consume one frequency draw even for fixed-bin conditions.
                kw = dict(frequency=rng.uniform(2.5,10.5))
                kw.update(params)
                take = Capture(model.kind,trial(rng,**kw).x)
                result = model.evaluate(take)
                if result["reference"]:
                    raise ValueError("Duplicate reference")
                counts[result["result"]] += 1
                unguarded+=int(result["spread"]<=model.max_spread and result["score"]>model.threshold)
            stats.append(dict(seed=seed,condition=name,change=counts["CHANGE"], unguarded=unguarded,
                              recheck=counts["RECHECK_BASELINE"],
                              no_evidence=counts["NO_EVIDENCE"],unstable=counts["UNSTABLE"]))
    return stats


def run(out, data=None):
    before = verify()
    records = rows_from_csv()
    report = {}
    if data:
        new = list(replay.recordings(data/"uwb.zip",40))
        for old,actual in zip(records,new,strict=True):
            for k in actual:
                if k in replay.METHODS:
                    if not np.isclose(actual[k],old[k],rtol=1e-9,atol=0):
                        raise ValueError("Feature drift")
                elif str(old[k])!=str(actual[k]):
                    raise ValueError("Archive label or recording mismatch")
        records = new
        model = json.loads((ROOT/"human.json").read_text())
        with zipfile.ZipFile(data/"uwb.zip") as z:
            names = sorted(n for n in z.namelist() if n.endswith(".csv") and "Overlapped" not in n)
            for name, row in zip(names, records, strict=True):
                with z.open(name) as stream:
                    if from_csv(stream, model) != human(row, model):
                        raise ValueError(f"Inconsistent single-file prediction for {name}")
        report["checked_session_files"] = len(records)
        report["static"]=radio_report(data/"static.zip")
    report["human"]=human_report(records)
    stats=simulate()
    report["synthetic"]={case:{k:sum(r[k] for r in stats if r["condition"]==case)
                              for k in ("change","no_evidence","unstable","recheck","unguarded")}
                         for case in sorted({r["condition"] for r in stats})}
    if before!=verify():
        raise ValueError("Frozen models changed")
    out.mkdir(exist_ok=True,parents=True)
    with (out/"stress.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=stats[0].keys())
        w.writeheader()
        w.writerows(stats)
    (out/"metrics.json").write_text(json.dumps(report,indent=2))
    print(json.dumps(report))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data",type=Path)
    parser.add_argument("--out",type=Path,default=Path("local-check"))
    args=parser.parse_args()
    run(args.out,args.data)
