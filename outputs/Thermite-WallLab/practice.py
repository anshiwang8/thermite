"""Build the offline exercise from saved Wall Lab recordings. Requires Python and NumPy."""
import csv
import json
from pathlib import Path
import sys
import replay
import zipfile
import hashlib
import numpy as np

base = Path(__file__).resolve().parent
archive = Path(sys.argv[1]) if len(sys.argv)>1 else base.parents[1]/'tmp/walllab/uwb.zip'
durations = (20, 30, 40, 60)
parts = {d: [] for d in (*durations, 'vote')}
with archive.open('rb') as fp:
    if hashlib.file_digest(fp,'md5').hexdigest() != replay.MD5:
        raise ValueError("Expected the original Zenodo 10779256 archive")
with zipfile.ZipFile(archive) as z, (base/'replay_results.csv').open() as labels:
    names = sorted(p for p in z.namelist() if 'Overlapped' not in p and p.endswith('.csv'))
    for name,meta in zip(names,csv.DictReader(labels),strict=True):
        with z.open(name) as f:
            a = np.loadtxt(f,delimiter=',',max_rows=1+65*17)
        x = a[1+5*17:]
        if len(x)!=60*17 or hashlib.sha256(x[:40*17].tobytes()).hexdigest()[:12]!=meta['block']:
            raise ValueError("Unexpected input or mismatched labels")
        def score(y):
            return replay.scores(a[0],y)['peak']
        def add(key,value):
            parts[key].append(dict(peak=value, occupied=int(meta['occupied']),
                                   scene=meta['scene'],split=meta['split']))
        for d in durations:
            add(d,score(x[:d*17]))
        add('vote',sorted(score(w) for w in np.split(x,3))[1])
profiles = {}
for duration,sessions in parts.items():
    dev = [x for x in sessions if x['split']=='dev']
    test = [x for x in sessions if x['split']=='test']
    assert (len(dev), len(test)) == (82,61)
    threshold = profiles[20]['threshold'] if duration=='vote' else replay.fit(dev, 'peak')
    profiles[duration] = dict(threshold=threshold)
    for k,rows in [('dev',dev), ('test',test)]:
        profiles[duration][k] = [[r['peak'],r['occupied'],r['scene']] for r in rows]
        print(duration,k,round(threshold,2),replay.counts(rows,'peak',threshold),flush=True)
metrics = json.loads((base/'ResultsV2/metrics.json').read_text())
with (base/'static_results.csv').open() as f:
    radio = list(csv.DictReader(f))
summary = {}
for label in sorted({r['label'] for r in radio}):
    rows = [r for r in radio if r['label']==label]
    summary[label] = [sum(r['result']=='CHANGE' for r in rows),
                      sum(r['result']=='CHANGE' and r['match']=='PLACED_LIKE' for r in rows),
                      len(rows)]
data = json.dumps(dict(profiles=profiles,metrics=metrics,static=summary),separators=(',',':')).replace('<',r'\u003c')
template=base/'practice.template.html'
(base/'Practice.html').write_text(template.read_text(encoding='utf8').replace('/*PACKED*/null',data),encoding='utf8')

