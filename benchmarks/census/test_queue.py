"""Deterministic burst, recovery, cache isolation and publication checks."""
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from types import SimpleNamespace as S
from unittest.mock import Mock,patch
import os,secrets,unittest
from ice_queue import Latest,Writer,Superseded
from ice_traffic import ReadPriority
from ice_limits import Budget,CapacityError
from ice_cache import PageCache,reader
from ice_pages import open_root,validate_pages
from ice_catalog import OneTable,replace,validate_snapshot
from ice_store import connect,digest
from ice_guest import guest
from test_capacity import fixture

def table(name='test'):
    return S(metadata=S(table_uuid=name))

def snap(i,ident=None):
    return S(sequence_number=i,snapshot_id=ident or 10*i)

class Queue(unittest.TestCase):
    def test_burst(self):
        entered=Event()
        resume=Event()
        received=[]
        def consume(t,s):
            received.append(s.sequence_number)
            entered.set()
            if not resume.wait(8):raise TimeoutError('test worker stalled')
            return s.sequence_number
        t=table()
        with Latest(consume) as jobs:
            try:
                old=jobs.submit(t,snap(1))
                self.assertTrue(entered.wait(5))
                self.assertIs(jobs.submit(t,snap(1)),old)
                with self.assertRaises(TimeoutError):old.result(0)
                ticket=jobs.submit(t,snap(2))
                for i in range(3,1002):
                    last=ticket
                    ticket=jobs.submit(t,snap(i))
                    with self.assertRaises(Superseded):last.result(1)
                self.assertIs(jobs.submit(t,snap(1001)),ticket)
                with self.assertRaises(ValueError):jobs.submit(t,snap(1000))
                with self.assertRaises(ValueError):jobs.submit(t,snap(1001,82))
                with self.assertRaises(ValueError):jobs.submit(table('other'),snap(1002))
                self.assertEqual(jobs.metrics()['pending'],1)
            finally:resume.set()
            self.assertEqual(ticket.result(5),1001)
            self.assertIs(jobs.submit(t,snap(1001)),ticket)
        self.assertEqual(old.result(),1)
        self.assertEqual(received,[1,1001])
        self.assertEqual(jobs.metrics(),dict(running=0,pending=0,peak=2,published=2,coalesced=999,failed=0))
        with self.assertRaises(RuntimeError):jobs.submit(t,snap(1002))

    def test_failure_is_not_success(self):
        t=table()
        consume=Mock(side_effect=[ValueError('incomplete'),8])
        with Latest(consume) as jobs:
            with self.assertRaisesRegex(ValueError,'incomplete'):jobs.submit(t,snap(8)).result(2)
            again=jobs.submit(t,snap(8))
        self.assertEqual(again.result(),8)
        self.assertEqual(jobs.metrics()['failed'],1)

    @unittest.skipUnless(os.getenv('ML_TEST_LOCAL_BINDING')=='1','requires isolated local R2 and guest')
    def test_readers_during_replacement(self):
        with connect(secrets.token_hex(8),local=True) as (w,_),guest('build') as build,guest('post') as post,guest('post') as probe:
            def put(i,j):
                raw=fixture(i,j,3)
                path=w.root+'/data/'+digest(raw)+'.parquet'
                w.put(path,raw,'write')
                return path
            paths=[put(i,i+1) for i in range(4)]
            t=OneTable(w).register(paths[:3])
            a=t.current_snapshot()
            fs=validate_snapshot(t)
            gate=ReadPriority(2)
            writer=Writer(gate.wrap(w),build,post,namespace='queue')
            cache=PageCache(probe)
            with Latest(writer) as jobs:
                jobs.submit(t,a).result(90)
                old=reader(w,t,a,fs,namespace='queue',cache=cache)
                self.assertEqual(old.lookup(-2)[paths[1]],1)
                # Partial upload cannot move the checkpoint or make S2 visible.
                t.add_files([paths[3]])
                b=t.current_snapshot()
                more=validate_snapshot(t)
                real=w.put
                def abort(p,raw,kind,*args,**kwargs):
                    if kind=='root':raise OSError('lost publication')
                    return real(p,raw,kind,*args,**kwargs)
                with gate.reading(),patch.object(w,'put',abort),self.assertRaises(OSError):
                    jobs.submit(t,b).result(90)
                self.assertEqual(gate.metrics()['active'],0)
                self.assertEqual(gate.metrics()['readers'],0)
                self.assertEqual(writer.checkpoint.snapshot,a)
                with self.assertRaises(FileNotFoundError):open_root(w,t,b,more,namespace='queue')
                self.assertEqual(old.lookup(-2)[paths[1]],1)
                merged=put(0,2)
                c=replace(t,[more[paths[0]],more[paths[1]]],[merged])
                live=validate_snapshot(t)
                with gate.reading():value=jobs.submit(t,c).result(90)
                self.assertGreater(gate.metrics()['busy_requests'],0)
                self.assertLessEqual(gate.metrics()['busy_peak'],2)
                self.assertEqual(gate.metrics()['waiting'],0)
                self.assertEqual(value['hops'],2)
                self.assertEqual(value['result']['rebuilt'],9)
                self.assertEqual(value['result']['unchanged'],1)
            current=reader(w,t,c,live,namespace='queue',cache=cache)
            with ThreadPoolExecutor(max_workers=4) as pool:
                def lookup(i):
                    if i%2:
                        hits=current.lookup(-2)
                        self.assertEqual(hits[merged],1<<3)
                        self.assertNotIn(paths[1],hits)
                    else:self.assertEqual(old.lookup(-2)[paths[1]],1)
                list(pool.map(lookup,range(80)))
            self.assertEqual(current.lookup(-4)[paths[3]],1)
            self.assertEqual(current.lookup(-3)[paths[2]],1)
            same=Writer(w,build,post,namespace='queue')
            same.restore(t,c)
            self.assertEqual(same.checkpoint.root,current.doc)
            # Corruption and partial mappings must raise, never signal absence.
            cache.clear()
            realspan=w.span
            def bad(*args):return realspan(*args)[:-1]+b'bad'
            with patch.object(w,'span',bad),self.assertRaisesRegex(ValueError,'checksum'):
                current.lookup(-2)
            self.assertEqual(current.lookup(-2)[merged],1<<3)
            stripes=current.doc['stripes']
            edited=dict(current.doc,stripes=[dict(stripes[0],objects=[])]+stripes[1:])
            with self.assertRaises(ValueError):validate_pages(edited,t,c,live)
            with self.assertRaises(CapacityError):open_root(w,t,c,live,namespace='queue',budget=Budget(manifest=32))
            cache.close()

if __name__=='__main__':unittest.main()
