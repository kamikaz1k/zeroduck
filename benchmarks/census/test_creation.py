"""Proof boundaries, completeness, incremental publication and cache contention."""
from concurrent.futures import ThreadPoolExecutor
from random import Random
from struct import pack
from threading import Barrier,Event
from types import SimpleNamespace as S
from unittest.mock import Mock,patch
import os,secrets,unittest

import pyarrow as pa
import pyarrow.parquet as pq

from common import manifest
from creation_stress import MIN,MAX,trial
from guest import server
from ice_cache import PageCache,reader
from ice_catalog import OneTable,SCHEMA,validate_snapshot
from ice_guest import guest,page_session
from ice_index import checked_build,file_spans,NeedsScan,runs
from ice_pages import checked_fold,update
from ice_parts import DirectoryCache,PartitionReader,Writer,key_for
from ice_sql import selective
from ice_stage import Capture
from ice_store import connect,digest
from test_parts import Meter


def frame(*keys):
    return pack('<I4s'+'i'*len(keys),4+4*len(keys),b'ZDK1',*keys)


def compressed(*keys):
    body=pa.Codec('snappy').compress(pack('<'+'i'*len(keys),*keys)).to_pybytes()
    return pack('<II',len(keys),len(body))+body


class Guard(unittest.TestCase):
    def test_wrong_keys_and_boundaries(self):
        inp=compressed(4,MIN,1,MAX,1,4)+compressed(-1)
        expected=frame(MIN,1,4,MAX)+frame(-1)
        def check(raw,body=inp):
            return checked_build(S(build=lambda n,b:raw),2,body)
        self.assertEqual(check(expected),expected)
        for bad in [frame(MIN,4,MAX)+frame(-1),frame(MIN,4,1,MAX)+frame(-1),
                    frame(MIN,1,4,MAX)+frame(0),expected+b'!',expected[:-1]]:
            with self.assertRaises(ValueError):check(bad)
        for bad in [b'',inp+b'!',inp[:-2],pack('<II',131073,12)+inp]:
            with self.assertRaises(ValueError):check(expected,bad)

    def test_swapped_missing_extra_bit_and_padding(self):
        lists=frame(-1,1)+frame(1,3)
        def check(a,b,c,body=lists):
            block=pack('<4sIIIiIiIiI',b'ZDI1',2,8,3,-1,a,1,b,3,c)
            self.assertEqual(checked_fold(S(fold=lambda *args:block),2,body),block)
        check(1,3,2)
        for values in [(0,3,2),(1,1,2),(2,3,1),(3,3,2),(1,3,2|(1<<31))]:
            with self.assertRaises(ValueError):check(*values)
        with self.assertRaises(ValueError):check(1,3,2,frame(1,-1)+frame(1,3))

    def test_run_breaks(self):
        unit=(1,9)
        self.assertEqual(list(runs([unit]*31+[None]*30+[unit])),[(0,30),(30,31),(31,61),(61,62)])

    def test_cold_fetch_does_not_serialize_or_reinstall(self):
        # The second call finishes before allowing the cold GET to resume.
        # Two racing GETs must still occupy only one cache slot.
        guest=S(load_page=Mock(),drop_page=Mock(),probe_pages=lambda slots,k:[1]*len(slots))
        cache=PageCache(guest)
        start,end=Barrier(3),Event()
        def read(*_):
            start.wait(5)
            if not end.wait(6):raise TimeoutError('barrier')
            return bytes(24)
        def query(ref,fn):
            return cache.probe(1,{(ref,1):(None,(1,1,0,12,24,ref))},fn)
        hot=query('hot',lambda *_:bytes(24))
        with ThreadPoolExecutor(max_workers=3) as pool:
            futures=[pool.submit(query,'cold',read) for _ in range(2)]
            try:
                start.wait(5)
                self.assertEqual(pool.submit(query,'hot',self.fail).result(3),hot)
            finally:end.set()
            self.assertEqual(futures[0].result(),futures[1].result())
        self.assertEqual((cache.loads,cache.size,guest.load_page.call_count),(2,48,2))
        cache.close()

    def test_close_during_download(self):
        guest=S(load_page=Mock(),drop_page=Mock(),probe_pages=Mock())
        cache=PageCache(guest)
        started,release=Event(),Event()
        def read(*_):
            started.set()
            if not release.wait(5):raise TimeoutError('shutdown')
            return bytes(24)
        with ThreadPoolExecutor(max_workers=2) as pool:
            f=pool.submit(cache.probe,0,{('p',1):(None,(1,1,0,12,24,'p'))},read)
            try:
                self.assertTrue(started.wait(4))
                pool.submit(cache.close).result(3)
            finally:release.set()
            with self.assertRaises(RuntimeError):f.result()
        guest.load_page.assert_not_called()


def table_bytes(keys,*,plain=False,limit=None,canonical=False,group=4096):
    schema=SCHEMA
    if canonical:
        schema=pa.schema([f.with_metadata({'PARQUET:field_id':str(i)}) for i,f in enumerate(SCHEMA,1)])
    tbl=pa.table([range(len(keys)),keys,[1]*len(keys)],schema=schema)
    buf=pa.BufferOutputStream()
    pq.write_table(tbl,buf,row_group_size=group,compression='snappy',use_dictionary=not plain,
                   dictionary_pagesize_limit=limit,write_batch_size=32,data_page_size=512)
    return buf.getvalue().to_pybytes()


def upload(w,body):
    path=w.root+'/data/'+digest(body)+'.parquet'
    w.put(path,body,'write')
    return path


@unittest.skipUnless(os.getenv('ML_TEST_LOCAL_BINDING')=='1','needs Apple VM and loopback R2 binding')
class Creation(unittest.TestCase):
    def test_signed_values_ordinal_and_page_boundaries(self):
        r=Random(1337)
        with guest('build') as engine,guest('post') as folder:
            for n in (1,31,32,33,255,256):
                sets=[]
                for i in range(n):
                    row=[MIN,MAX]+[r.randrange(-5000,5000) for _ in range(3+i%11)]
                    if i==n-1:row+=list(range(10000,12049))
                    sets.append(row)
                frames=b''.join(frame(*sorted(set(row))) for row in sets)
                # Production slices never have more than 30 dictionaries.
                actual=b''.join(checked_build(engine,len(sets[i:i+30]),b''.join(
                    compressed(*row) for row in sets[i:i+30])) for i in range(0,n,30))
                self.assertEqual(actual,frames)
                checked_fold(folder,n,frames)

    def test_history_and_directory_lock(self):
        with guest('post') as folder,page_session() as proc:
            w=Meter()
            cache=DirectoryCache.for_guest(proc,adaptive=True)
            try:
                reports=[]
                for row,v in trial(w,folder,cache,32,13):
                    reports.append(row)
                    self.assertEqual(row['rare']['partitions'],1)
                    self.assertEqual(row['absent']['partitions'],0)
                self.assertLessEqual(max(row['rare']['gets'] for row in reports),7)
                self.assertTrue(any(row['writer']['merged'] for row in reports))
                cache.clear()
                hot=v.lookup(-2)
                start,end=Event(),Event()
                span=w.span
                def block(*args):
                    start.set()
                    if not end.wait(8):raise TimeoutError('blocked')
                    return span(*args)
                with patch.object(w,'span',block),ThreadPoolExecutor(max_workers=2) as pool:
                    cold=pool.submit(v.lookup,-1)
                    try:
                        self.assertTrue(start.wait(4))
                        hit=pool.submit(v.lookup,-2).result(3)
                        self.assertEqual(hit.masks,hot.masks)
                        self.assertEqual(hit.reads,0)
                    finally:end.set()
                    self.assertEqual(len(cold.result().masks),13)
                cache.clear()
                full=[row for row,v in trial(Meter(),folder,cache,2,11,groups=256)]
                self.assertTrue(any(r['writer']['refreshed'] for r in full))
                self.assertTrue(all(r['rare']['partitions']==1 and r['absent']['partitions']==0
                                    for r in full))
            finally:cache.pages.close()

    def test_partial_index_and_query(self):
        data=[7]*4096+list(range(10000,14096))+[None]*4096+[11]*4096
        plain=[-1,7,None,42]
        body=table_bytes(data,limit=128,canonical=True)
        with connect(secrets.token_hex(8),local=True) as (w,_),guest('build') as engine, \
                guest('post') as folder,page_session() as proc,server(manifest()) as db:
            a=upload(w,body)
            b=upload(w,table_bytes(plain,plain=True))
            t=OneTable(w).register([a,b])
            s=t.current_snapshot()
            files=validate_snapshot(t)
            for p,expected in [(a,[False,True,True,False]),(b,[True])]:
                with self.assertRaises(NeedsScan):file_spans(w,files[p],30)
                parts=file_spans(w,files[p],30,partial=True)[2]
                self.assertEqual([x is None for x in parts],expected)
            with Capture(engine) as cap:
                cap.add(a,body)
                self.assertEqual([(i,len(rows),raw is None) for _,i,rows,raw in cap.source([a])],
                                 [(0,1,False),(1,2,True),(3,1,False)])
            writer=Writer(w,engine,folder,packed=True)
            fold=folder.fold
            def corrupt(*args):
                block=bytearray(fold(*args))
                block[20]^=1
                return bytes(block)
            with patch.object(folder,'fold',corrupt),self.assertRaises(ValueError):writer(t,s)
            self.assertIsNone(writer.base)
            with self.assertRaises(FileNotFoundError):w.read(key_for(w,s,32,True),'part_root')
            writer(t,s)
            cache=DirectoryCache.for_guest(proc)
            try:
                view=PartitionReader.open(w,t,s,cache,packed=True)
                self.assertEqual(update(w,t,s,files,None,engine,folder)['kind'],'paged')
                paged=reader(w,t,s,files,cache=cache.pages,budget=cache.pages.budget)
                for key in [-1,7,11,42,14095,8888888]:
                    expected={a:6+(key==7)+8*(key==11),b:1}
                    q=view.lookup(key)
                    self.assertEqual(q.masks,expected)
                    self.assertEqual(paged.lookup(key),expected)
                    count=data.count(key)+plain.count(key)
                    case=dict(key=key,name='mixed',count=count,total=count)
                    for out in (q.query(w,db,s,case),selective(w,db,s,files,case,{},'scan')):
                        self.assertEqual(sorted(out['sql']),['D','Z'])
            finally:cache.pages.close()


if __name__=='__main__':unittest.main()
