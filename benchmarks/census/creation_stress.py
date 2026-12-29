"""Offline stress with real ZeroLang builders, guest cache and a metered RAM store."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from struct import pack
from threading import Event
from time import perf_counter, sleep

from common import write
from guard_scale import T
from ice_guest import guest, page_session
from ice_parts import DirectoryCache, File, PartitionReader, open_directory, reconcile
from test_parts import Meter, snap

MIN, MAX = -(1<<31), (1<<31)-1


def inputs(seq, n, groups=1):
    # Every range contains the missing key. Only bucket 0 has -2 and only
    # bucket 1 has -1. Distinct positive keys prevent content deduplication.
    files, rows = {}, {}
    for i in range(n):
        path = f"{(i*(1<<256)//n)+seq:064x}.parquet"
        keys = [MIN] + ([-2+i] if i<2 else []) + [seq*n+i, MAX]
        files[path] = File(path, 65536, len(keys)*groups, tuple(4+32*j for j in range(groups)))
        rows[path] = keys
    def source(paths):
        for p in paths:
            keys = rows[p]
            raw = pack("<I4s"+"i"*len(keys), 4+4*len(keys), b"ZDK1", *keys)
            yield p, 0, [len(keys)]*groups, raw*groups
    return files, source


def trial(w, folder, cache, n, turns, *, packed=True, groups=1, options=None):
    files, expected, prior = {}, {}, None
    for seq in range(1, turns+1):
        incoming, source = inputs(seq,n,groups)
        files.update(incoming)
        expected[min(incoming)] = (1<<groups)-1
        s = snap(seq,files)
        w.calls.clear()
        start = perf_counter()
        prior, report = reconcile(w,T,s,n,incoming,{},prior,folder,source=source,
                                  packed_layout=packed,**(options or {}))
        ms = (perf_counter()-start)*1000
        writer = dict(gets=len(w.calls), received=sum(r[1] for r in w.calls), ms=round(ms,3))
        cache.clear()
        doc = open_directory(w,T,s,n,cache.budget,packed=packed)
        view = PartitionReader(w,T,s,n,cache,doc)
        writer.update(merged=report["merged"],refreshed=report["refreshed"],
                      assembled=report["rebuilt"])
        row = dict(seq=seq,writer=writer,blocks=report["blocks"],fallback=report["fallback"])
        for key,name in [(-2,"rare"),(-3,"absent")]:
            cache.clear()
            w.calls.clear()
            hit = view.lookup(key)
            assert hit.masks==(expected if key==-2 else {})
            assert (hit.reads,hit.size)==(len(w.calls),sum(r[1] for r in w.calls))
            row[name] = dict(partitions=len(hit.candidates),gets=hit.reads,received=hit.size)
        yield row,view


class Delayed(Meter):
    def __init__(self):
        super().__init__()
        self.started = Event()
        self.lag = 0

    def span(self,obj,a,b,kind):
        if self.lag:
            self.started.set()
            sleep(self.lag)
        return super().span(obj,a,b,kind)


def contention(w, view, lag=0.3):
    hot = view.lookup(-2)
    def measure():
        at = perf_counter()
        warm = view.lookup(-2)
        elapsed = perf_counter()-at
        assert warm.masks==hot.masks and not warm.reads
        return round(elapsed*1000,3)
    baseline = measure()
    with ThreadPoolExecutor(max_workers=1) as pool:
        w.lag = lag
        req = pool.submit(view.lookup,-1)
        assert w.started.wait(5)
        parallel = measure()
        assert len(req.result().masks)==1
        w.lag = 0
    return dict(idle_ms=baseline, during_cold_ms=parallel, simulated_ms=lag*1000)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--save",type=Path)
    p.add_argument("--turns",type=int,default=12)
    p.add_argument("--partitions",type=int,default=32)
    p.add_argument("--legacy",action="store_true",help="disable writer consolidation for comparison")
    args = p.parse_args()
    with guest("post") as folder, page_session() as reader:
        cache = DirectoryCache.for_guest(reader)
        w = Delayed()
        results = []
        for row,view in trial(w,folder,cache,args.partitions,args.turns,
                              options=dict(consolidate=not args.legacy)):
            results.append(row)
            print("commit",row["seq"],"rare",row["rare"],"absent",row["absent"],flush=True)
        cache.clear()
        w = Delayed()
        _,view = next(trial(w,folder,cache,32,1))
        latency = contention(w,view)
        print(latency)
        cache.pages.close()
        if args.save:write(args.save,dict(partitions=args.partitions,consolidate=not args.legacy,
                                          rows=results,contention=latency))


if __name__=="__main__":main()
