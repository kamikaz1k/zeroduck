"""Verify the complete trial matrix and summarize warm wall times."""
from pathlib import Path
from statistics import median
import csv,sys
path=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent/'results/public'
cases='fhv_scan yellow_scan hits_scan fhv_group yellow_group hits_group fhv_time fhv_null yellow_one hits_one'.split()
with (path/'runs.csv').open() as f:
    names={row['case'] for row in csv.DictReader(f)}
if 'sparse' in names: cases=['sparse','dense','uneven','different']
elif 'click_scan' in names: cases=['click_scan','click_group']
elif 'taxi_scan' in names: cases+=['taxi_scan','taxi_group','original_scan','original_group']
engines=['zero1','zero8','duck1','duck8']
runs={(c,e):[] for c in cases for e in engines}
with (path/'runs.csv').open() as f:
    for row in csv.DictReader(f):
        series=runs[row['case'],row['engine']]
        if len(series)!=int(row['run']) or float(row['ms'])<0: raise ValueError(row)
        series.append(float(row['ms']))
if any(len(x)!=8 for x in runs.values()): raise ValueError('incomplete matrix')
print('case',*engines)
for c in cases:
    print(c,*(f'{median(runs[c,e][1:]):.2f}' for e in engines))
