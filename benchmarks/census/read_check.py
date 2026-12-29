"""Fresh local performance checks. Leaves both the archived and live runs intact."""
import os
from tempfile import mkdtemp
from pathlib import Path
from common import read,write
from guard_audit import compare,triplet_stats,slot_stats,read_gate
from guard_baseline import HOME
from guard_compare import trial
from guard_triplet import run
from guard_slots import verify

def evaluate(folder):
    plans=read(folder/'plans.json',{})
    answers=read(folder/'move.json',{})
    assert plans['rounds']>=160 and answers['cleanup']=='move' and not answers['restarts']
    # Check the assembled values again from disk, including paired volumes.
    slots=slot_stats(read(folder/'slots.json',[]))
    a=compare(plans)
    b=triplet_stats(answers)
    result=read_gate(a,b)
    write(folder/'comparison.json',dict(slots=slots,gate=result,plans=a,sql=b))
    for row in result['tests']:
        print(row['name'],f"{row['shift']:+.3f}% {row['change']:+.4f} ms",
              'investigate' if row['investigate'] else 'ok')
    if not result['passed']:raise SystemExit('investigate read performance')

def check():
    os.environ['CENSUS_SILENT']='1'
    HOME.mkdir(exist_ok=True,parents=True)
    folder=Path(mkdtemp(prefix='read-check-',dir=HOME))
    print('Local traces:',folder)
    write(folder/'slots.json',[verify(k) for k in ('fresh','link','move','parent')])
    trial('plans',160,12,home=folder)
    run('move',home=folder)
    evaluate(folder)

if __name__=='__main__':check()
