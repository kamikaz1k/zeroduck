"""Deterministic corruption probes. Some mutations leave a valid file."""
from pathlib import Path
import random

root=Path(__file__).resolve().parents[1]/'.build/query-tests'
out=root/'damage'
out.mkdir(exist_ok=True)
rng=random.Random(2911)
cases=[]
def probe(data, query, reject):
    name=f'damage/{len(cases)}.parquet'
    (root/name).write_bytes(data)
    cases.append(f'{int(reject)} {query} {name}\n')

for name,args in [('sample','amount ge 50 amount'),('arrow-2.0-snappy-fallback','id ge -3 amount'),
                  ('zstd-2-2000','k ge 0 k'),('stringszstddict','s eq :blue v')]:
    raw=(root/(name+'.parquet')).read_bytes()
    for offset in sorted(set([*range(12),len(raw)//2,*range(len(raw)-12,len(raw))])):
        probe(raw[:offset],args,True)
    for pos in list(range(4,36))+rng.sample(range(36,len(raw)),96):
        data=bytearray(raw)
        data[pos]^=rng.choice([1,128,255])
        probe(data,args,False)
(out/'cases').write_text(''.join(cases))
