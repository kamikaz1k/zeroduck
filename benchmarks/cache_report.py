"""Alternating trials. Report per-engine medians and paired comparisons."""
import csv,sys
from statistics import median
from collections import defaultdict
from pathlib import Path

path=Path(sys.argv[1])
configs={'cache':['control-v12','aligned','compact','batch','duck'],
         'cache-affinity':['table','pinned','duck'],
         'cache-final':['control-v12','table','duck']}
configs['cache-eight']=configs['cache-affinity']
configs['cache-window']=['compact','window','duck']
engines=configs[path.stem]
series=defaultdict(dict)
with path.open() as f:
    for row in csv.DictReader(f):
        trial=series[row['case'],row['engine']]
        if float(row['ms'])<=0 or int(row['run'])!=len(trial) or row['engine'] not in engines:
            raise ValueError(row)
        trial[len(trial)]=float(row['ms'])
cases=set(c for c,_ in series)
base={'taxi','taxigroup','hits','sparse','dense','one'}
if path.stem in ('cache','cache-final','cache-window'): base.update(('serialgroup','serialscan'))
if path.stem=='cache-final': base.update(('null','click','clickgroup'))
if cases!=base: raise ValueError(cases ^ base)
print('| Case | '+' | '.join(engines)+' | first / last Zero | Duck / last Zero | Wins vs first | Wins vs Duck |')
print('|---|'+'---:|'*(len(engines)+4))
for case in dict.fromkeys(c for c,e in series):
    runs=[series[case,k] for k in engines]
    if any(len(t)!=8 for t in runs): raise ValueError(case)
    def paired(a):
        return [runs[a][i]/runs[-2][i] for i in range(1,8)]
    print('|',case,'|',*(f'{median(t[i] for i in range(1,8)):.2f} |' for t in runs),
          *(f'{median(paired(a)):.2f}× |' for a in (0,-1)),
          *(f'{sum(x>1 for x in paired(a))}/7 |' for a in (0,-1)))
