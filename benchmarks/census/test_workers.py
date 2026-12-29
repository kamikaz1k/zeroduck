"""Races, corrupt replies and a retry through the real worker protocol."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace as modify
from pathlib import Path
from threading import Barrier,Event
from unittest.mock import patch
import argparse,os,secrets,unittest

from common import manifest,now,write
from guest import server
from ice_catalog import OneTable,replace,validate_snapshot
from ice_fence import claim,read,seal,install
from ice_guest import guest,page_session
from ice_limits import Budget,CapacityError
from ice_parts import DirectoryCache,PartitionReader,Writer,key_for,File
from ice_sql import selective
from ice_store import connect,Conflict,Wire
from ice_workers import (Workers,Results,Reply,Job,Segment,verify,packet,assemble,finish,plan,Retry,FileReads)
from live_roles import stats,total,ReadWire
from test_creation import upload,table_bytes


class AssignmentRules(unittest.TestCase):
    def test_segments(self):
        job=Job('a','b','p',3,5)
        first=Segment(0,(1,2),8,'a'*64)
        last=Segment(2,(2,),0,None)
        def check(parts):
            verify(job,Reply(job,parts,packet(job,parts)))
        check([first,last])
        for parts in [[first],[last,first],[first,last,last],[first,modify(last,start=3)],
                      [modify(first,rows=(0,3)),last],[first,modify(last,rows=(3,))],
                      [first,modify(last,sha='b'*64)],[modify(first,sha=''),last]]:
            with self.subTest(p=parts),self.assertRaises(ValueError):check(parts)
        with self.assertRaises(ValueError):verify(job,Reply(modify(job,label='other'),(first,last),packet(job,[first,last])))
        with self.assertRaises(ValueError):verify(job,Reply(job,(first,last),'0'*64))

    def test_integral_receipts(self):
        # Dataclass equality accepts 1 == True and 0 == 0.0. An integer
        # position is used as part of the scratch filename on readback.
        job=Job('version','task','file',1,1)
        full=Segment(0,(1,),8,'a'*64)
        skipped=Segment(0,(1,),0,None)
        for row in (full,skipped):
            verify(job,Reply(job,(row,),packet(job,[row])))
        for field in ("groups","rows"):
            for value in (True,1.0):
                proposed=modify(job,**{field:value})
                with self.subTest(job=proposed),self.assertRaises(ValueError):
                    verify(job,Reply(proposed,(full,),packet(proposed,[full])))
        for row in (modify(full,start=False),modify(full,start=0.0),modify(full,size=8.0),
                    modify(full,rows=(True,)),modify(skipped,size=False),modify(skipped,size=0.0)):
            with self.subTest(part=row),self.assertRaises(ValueError):
                verify(job,Reply(job,(row,),packet(job,[row])))

    def test_concurrency_and_memory_limits(self):
        for count,fan in [(0,1),(3,2),(2,0),(4,16)]:
            with self.assertRaises(CapacityError):Workers(count,fan)
        with Results(type('Stub',(),{'budget':Budget(staging=8)})()) as r:
            r.reserve('a',8)
            with self.assertRaises(CapacityError):r.reserve('b',1)


    def test_layout_charged_to_shared_limit(self):
        # A footer and a dictionary compete for one slot. Only the
        # submitting worker waits. A dictionary never submits more I/O.
        entered,release,started=Event(),Event(),Event()
        def slow(*args,**kw):
            entered.set()
            if not release.wait(10):raise TimeoutError()
            return 'layout'
        with ThreadPoolExecutor(1) as io,ThreadPoolExecutor(1) as caller, \
             FileReads(io,True) as a,FileReads(io,True) as b,patch('ice_workers.file_spans',slow):
            first=caller.submit(a.layout,None,None,10)
            try:
                self.assertTrue(entered.wait(10))
                second=b.submit(lambda item:started.set() or item,'dictionary')
                self.assertFalse(started.is_set())
            finally:release.set()
            self.assertEqual(first.result(10),'layout')
            self.assertEqual(second.result(10),'dictionary')

    def test_failed_reads_drain_without_cancelling_another_file(self):
        entered,release,draining=Event(),Event(),Event()
        def hold(item):
            entered.set()
            if not release.wait(10):raise TimeoutError()
            return item
        import ice_workers
        drain=ice_workers.wait
        def observe(futures):
            draining.set()
            return drain(futures)
        with ThreadPoolExecutor(1) as io,ThreadPoolExecutor(1) as caller, \
             patch('ice_workers.wait',observe),FileReads(io,True) as other:
            sent=[]
            def broken():
                with FileReads(io,True) as reads:
                    sent.append(reads.submit(hold,1))
                    self.assertTrue(entered.wait(10))
                    sent.append(reads.submit(hold,2))
                    raise ValueError('bad dictionary')
            failed=caller.submit(broken)
            try:
                self.assertTrue(draining.wait(10))
                self.assertFalse(failed.done())
                self.assertTrue(sent[1].cancelled())
                good=other.submit(lambda n:n,3)
            finally:release.set()
            with self.assertRaisesRegex(ValueError,'bad dictionary'):failed.result(10)
            self.assertEqual(sent[0].result(10),1)
            self.assertEqual(good.result(10),3)


def exercise(w,*,with_lists=False,shared=False):
    """Local binding and private R2 share this exact scenario."""
    test=unittest.TestCase()
    out=dict(at=now(),storage=w.ep.mode,with_lists=with_lists)
    source=ReadWire(w.ep,w.run,w.base.split('/')[2])
    with Workers(2,shared=shared) as pool,guest('post') as folder,page_session() as proc,server(manifest(),reuse=False) as db:
        cache=DirectoryCache.for_guest(proc,adaptive=True)
        try:
            rows=[[i,11,None,i,11] for i in range(6)]
            files=[upload(w,table_bytes(k,plain=i==5,group=2)) for i,k in enumerate(rows)]
            t=OneTable(w).register(files[:4])
            a=t.current_snapshot()
            wr=Writer(w,None,folder,packed=True,with_lists=with_lists)
            jobs,_,_=plan(t,a,wr)
            with Results(jobs) as results:
                fail={files[0]:'partial',files[1]:'ack'}
                with test.assertRaises(Retry):pool.run(source,results,faults=fail,retries=0)
                test.assertEqual(len(results.done),3)
                with test.assertRaises(ValueError):assemble(wr,t,a,results)
                out['restarted']=pool.run(source,results)
                test.assertEqual(sum(c['reused'] for c in out['restarted']['distribution']),3)
                reply=results.done[files[0]]
                results.accept(reply)
                with test.assertRaises(ValueError):results.accept(modify(reply,check='0'*64))
                item=results.path/(reply.job.task+'-0')
                raw=item.read_bytes()
                item.write_bytes(raw[:-1]+bytes([raw[-1]^1]))
                with test.assertRaises(ValueError):assemble(wr,t,a,results)
                item.write_bytes(raw)
                doc,report=assemble(wr,t,a,results)
                # Two would-be owners attempt the initial conditional write.
                race=Barrier(2)
                def compete(i):
                    race.wait(10)
                    try:return claim(w,t,a,wr.n,jobs.label)
                    except Conflict:return None
                with ThreadPoolExecutor(max_workers=2) as e:
                    wins=[v for v in e.map(compete,range(2)) if v]
                test.assertEqual(len(wins),1)
                stale=wins[0]
                current=claim(w,t,a,wr.n,jobs.label,replace=stale)
                with test.assertRaises(Conflict):seal(w,t,a,wr.n,stale,jobs.label,doc)
                with test.assertRaises(ValueError):install(w,t,a,wr.n)
                with test.assertRaises(FileNotFoundError):w.read(key_for(w,a,wr.n,True))
                winner=seal(w,t,a,wr.n,current,jobs.label,doc)
                test.assertEqual(seal(w,t,a,wr.n,current,jobs.label,doc),winner)
                with test.assertRaises(ValueError):claim(w,t,a,wr.n,jobs.label,replace=winner)
                with test.assertRaises(Conflict):claim(w,t,a,wr.n,jobs.label,replace=current)
                # Sealed is recoverable but readers still see no root.
                with test.assertRaises(FileNotFoundError):w.read(key_for(w,a,wr.n,True))
                put=w.put
                def interrupted(path,raw,kind,*args,**kwargs):
                    r=put(path,raw,kind,*args,**kwargs)
                    if kind=='part_root':raise OSError('simulated lost ACK')
                    return r
                with patch.object(w,'put',side_effect=interrupted),test.assertRaises(OSError):
                    install(w,t,a,wr.n)
                test.assertIsNone(wr.base)
                test.assertEqual(install(w,t,a,wr.n),doc)
                wr.restore(t,a)
                out['race']=dict(initial_winners=len(wins),term=winner.term,late_seal_rejected=True,
                                 before_root_unreadable=True,ack_recovered=True)
            pinned=PartitionReader.open(w,t,a,cache,packed=True)
            def check(view,s,inventory,data,keys):
                if with_lists:
                    test.assertIsNotNone(view.lists)
                    test.assertIsNone(view.lists.meta)
                    view.lists.force=True
                for k in keys:
                    n=sum(r.count(k) for r in data)
                    case=dict(name='worker',key=k,count=n,total=n)
                    choice=view.lookup(k)
                    choice.query(w,db,s,case)
                    selective(w,db,s,inventory,case,{},'scan')
                out['comparisons']=out.get('comparisons',0)+len(keys)
            inv=validate_snapshot(t)
            t.add_files(files[4:])
            b=t.current_snapshot()
            b_inv=validate_snapshot(t)
            jobs,_,_=plan(t,b,wr)
            with Results(jobs) as results:
                ticket=claim(w,t,b,wr.n,jobs.label)
                out['append']=pool.run(source,results,faults={files[4]:'partial',files[5]:'ack'})
                test.assertEqual(sum(c['retries'] for c in out['append']['distribution']),2)
                with test.assertRaises(ValueError):results.accept(reply)
                out['append_root']=finish(wr,t,b,results,ticket)
            vb=PartitionReader.open(w,t,b,cache,packed=True)
            check(vb,b,b_inv,rows,[11,5,42])
            combined=upload(w,table_bytes(rows[1]+rows[4],canonical=True,group=3))
            replace(t,[b_inv[files[1]],b_inv[files[4]]],[combined])
            c=t.current_snapshot()
            jobs,minus,_=plan(t,c,wr)
            test.assertEqual((len(jobs.tasks),len(minus)),(1,2))
            with Results(jobs) as results:
                ticket=claim(w,t,c,wr.n,jobs.label)
                out['replace']=pool.run(source,results)
                out['replace_root']=finish(wr,t,c,results,ticket)
            vc=PartitionReader.open(w,t,c,cache,packed=True)
            check(vc,c,validate_snapshot(t),rows,[4,11,5,42])
            check(pinned,a,inv,rows[:4],[1,4,11,42])
            out['last_term']=read(w,t,c,wr.n).term
        finally:cache.pages.close()
    out.update(builder=total(stats(source)),study=total(stats(w)),finished=now())
    return out


@unittest.skipUnless(os.getenv('ML_TEST_LOCAL_BINDING')=='1','needs local R2 test binding and guests')
class WorkerPilot(unittest.TestCase):
    def test_publication(self):
        with connect(secrets.token_hex(8),local=True) as (w,_):exercise(w)
    def test_publication_with_lists(self):
        with connect(secrets.token_hex(8),local=True) as (w,_):exercise(w,with_lists=True)
    def test_publication_with_regions(self):
        with connect(secrets.token_hex(8),local=True) as (w,_):exercise(w,with_lists='regional')
    def test_shared_reads_through_publication(self):
        with connect(secrets.token_hex(8),local=True) as (w,_):exercise(w,with_lists=True,shared=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--save',type=Path,required=True)
    p.add_argument('--r2',action='store_true')
    p.add_argument('--lists',action='store_true')
    a=p.parse_args()
    if a.save.exists():raise FileExistsError(a.save)
    with connect(secrets.token_hex(8),local=not a.r2) as (w,_):
        out=exercise(w,with_lists=a.lists)
        write(a.save,out)
        print(out['race'],out['comparisons'],out['builder'])
