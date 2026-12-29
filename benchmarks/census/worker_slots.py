"""Time fixed versus shared GET slots. All file checks and probes run in Study."""
from collections import Counter
from contextlib import ExitStack
from pathlib import Path
from threading import Lock
import argparse
import os
from common import now,progress_message,write
from ice_store import clock
from ice_workers import Workers
from worker_study import Study


class Requests:
    """Observe logical I/O from entry to return, including transport retries."""
    def __init__(self,source):
        self.source=source
        self.lock=Lock()
        self.peak=self.active=0
        self.calls=Counter()
        self.ns=Counter()

    def one(self,kind,fn,*args):
        with self.lock:
            self.active+=1
            self.peak=max(self.active,self.peak)
            self.calls[kind]+=1
            begin=clock()
        try:
            return fn(*args)
        finally:
            end=clock()
            with self.lock:
                self.ns[kind]+=end-begin
                self.active-=1

    def head(self,path):
        return self.one('head',self.source.head,path)

    def span(self,obj,a,b,kind):
        return self.one(kind,self.source.span,obj,a,b,kind)

    def finish(self):
        with self.lock:
            if self.active or not 0<self.peak<=16:raise ValueError('unbounded or unfinished requests')
            if self.calls!=Counter(head=45,footer=45,dictionary=1439):
                raise ValueError('unexpected work for pinned 45-file input')
            return dict(peak=self.peak,calls=dict(self.calls),ns=dict(self.ns))


def compare(a,stack):
    bench=Study(a,stack)
    shared=stack.enter_context(Workers(4,4,shared=True))
    modes={'A':(1,bench.pool[1]),'B':(4,bench.pool[4]),'C':(4,shared)}
    order=(['AAA','BBB','CCC','CCC','BBB','AAA'] if a.continuous
           else ['ABC','BCA','CAB','CBA','ACB','BAC'])
    doc=bench.out
    doc.update(orders=order,modes={'A':'one','B':'fixed','C':'shared'})
    if a.continuous:doc['blocks']=[]

    def announce(k,number):
        label={'A':'one worker, 16 slots','B':'four workers, four slots each',
               'C':'four workers, 16 shared slots'}[k]
        task='Three consecutive builds · block' if a.continuous else 'Network slots · round'
        msg=f"{task} {number} of 6 · {label}"
        print(now(),msg,flush=True)
        if a.progress:progress_message(msg)

    def sample(k):
        n,pool=modes[k]
        meter=Requests(bench.src)
        load=os.getloadavg()[0]
        row=bench.once(n,pool=pool,meter=meter)
        row.update(mode=k,load=load,requests=meter.finish())
        return row

    for block,sequence in enumerate(order,1):
        if a.continuous:
            announce(sequence[0],block)
            # Include all work between jobs. Save the entire block outside
            # the measured interval, after all three probes have returned.
            start=clock()
            rows=[sample(key) for key in sequence]
            elapsed=clock()-start
            doc['blocks'].append(dict(mode=sequence[0],ns=elapsed,groups=3*doc['groups']))
            doc['builds'].extend(rows)
            write(a.save,doc)
            print(now(),sequence,round(elapsed/1e9,3),'s',flush=True)
            continue
        for key in sequence:
            announce(key,block)
            row=sample(key)
            doc['builds'].append(row)
            write(a.save,doc)
            busy=sum(row['requests']['ns'].values())/row['build']['ns']
            print(now(),key,round(row['elapsed_ns']/1e9,3),'s, mean active',round(busy,2),flush=True)
    doc['finished']=now()
    write(a.save,doc)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--area',type=Path,required=True)
    p.add_argument('--save',type=Path,required=True)
    p.add_argument('--r2',action='store_true')
    p.add_argument('--progress',action='store_true')
    p.add_argument('--continuous',action='store_true',help='time three successive builds per mode in ABCCBA order')
    a=p.parse_args()
    if a.save.exists():raise FileExistsError(a.save)
    a.workers=[1,4]
    a.limit=16
    with ExitStack() as stack:compare(a,stack)


if __name__=='__main__':main()
