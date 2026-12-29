"""Partitioned directory boundaries, recovery and exact-mask tests."""
from copy import deepcopy
from struct import pack
from types import SimpleNamespace as S
from unittest.mock import patch
from random import Random
import os,secrets,unittest
from common import manifest
from guard_scale import Store,T
from ice_guest import guest,page_session
from ice_limits import Budget,CapacityError
from ice_cache import PageCache
from ice_parts import (bucket,File,Writer,PartitionReader,DirectoryCache,open_directory,
                       totals,reconcile,key_for,child_key,validate_root,MAX_LAYERS)
from ice_catalog import OneTable,validate_snapshot,replace
from ice_store import connect,digest
from ice_ranges import ranges
from guest import server
from test_capacity import fixture

def fake_file(i,part=None,groups=3):
    letter=(part if part is not None else i%32)<<251
    name=f'{letter+i:064x}.parquet'
    return File(name,50000,groups*2,tuple(range(4,groups*48+4,48)))

def fake_table(records):
    return {f.file_path:f for f in records}

def snap(seq,files):
    n,_,rows,size=totals(files)
    return S(snapshot_id=8010+seq,sequence_number=seq,manifest_list=f'fake-{seq}',
             summary={'total-data-files':n,'total-records':rows,'total-files-size':size})

def batches(files):
    def source(paths):
        for p in paths:
            i=int(p[:-8],16)&0xffff
            g=len(files[p].split_offsets)
            body=b''.join(pack('<I4sii',12,b'ZDK1',-(1<<31) if j==0 else -j,100*i+j) for j in range(g))
            yield p,0,[2]*g,body
    return source

def expected(files,key):
    out={}
    for p,f in files.items():
        i=int(p[:-8],16)&0xffff
        val=sum(1<<j for j in range(len(f.split_offsets))
                if key in (-(1<<31) if j==0 else -j,100*i+j))
        if val:out[p]=val
    return out

class Meter(Store):
    def __init__(self):
        super().__init__()
        self.calls=[]
    def read(self,p,kind):
        obj,b=super().read(p,kind)
        with self.lock:self.calls.append((kind,len(b)))
        return obj,b
    def span(self,obj,a,b,kind):
        buf=super().span(obj,a,b,kind)
        with self.lock:self.calls.append((kind,len(buf)))
        return buf

class PartitionMetadata(unittest.TestCase):
    def test_filenames_and_totals(self):
        for i in range(32):self.assertEqual(bucket(fake_file(i).file_path,32),i)
        with self.assertRaises(ValueError):bucket('bad.parquet',32)
        with self.assertRaises(ValueError):key_for(Store(),snap(1,{}),12)

    def test_unordered_manifest_inventory(self):
        from ice_spool import inventory
        from tempfile import TemporaryDirectory
        from pathlib import Path
        files=fake_table(fake_file(i) for i in range(100))
        values=list(files.values())
        Random(414).shuffle(values)
        s=snap(1,files)
        with TemporaryDirectory() as d:
            def check():
                self.assertEqual(list(Path(d).iterdir()),[])
            with inventory(iter(values),s,64,Budget(files=4),parent=d) as (parts,info):
                data=list(parts)
                self.assertLessEqual(info['peak_handles'],32)
                self.assertEqual([i for i,_ in data],sorted({bucket(p,64) for p in files}))
                self.assertEqual(files,{k:v for _,part in data for k,v in part.items()})
            check()
            for opts in (dict(limit=1),dict(budget=Budget(files=1)),dict(budget=Budget(groups=5))):
                with self.assertRaises(CapacityError),inventory(values,s,64,parent=d,**opts):
                    self.fail('bad inventory admitted')
                check()
            with self.assertRaisesRegex(ValueError,'incomplete'),inventory(values[:-1],s,64,parent=d):
                self.fail('missing file admitted')
            check()
            # Same length and totals, but the same path twice.
            with self.assertRaisesRegex(ValueError,'duplicate'),inventory(
                    values[:-1]+values[:1],s,64,parent=d) as (parts,_):
                list(parts)
            check()
            with self.assertRaisesRegex(ValueError,'inconsistent'),inventory(values,s,64,parent=d) as (parts,_):
                path=next(Path(d).glob('*/*'))
                body=path.read_bytes().replace(b'50000',b'50001',1)
                path.write_bytes(body)
                list(parts)
            check()

    def test_gap_bytes_are_charged(self):
        obj=S(key='part',size=4096)
        items=[(obj,100,200,1),(obj,300,400,2),(obj,410,420,3)]
        for limit,calls,n in [(320,1,320),(220,2,220),(210,3,210)]:
            used=[0,0]
            self.assertEqual(len(ranges(items,used,Budget(index_bytes=limit))),calls)
            self.assertEqual(used,[calls,n])
        with self.assertRaises(CapacityError):ranges(items,[1,0],Budget(index_reads=1))
        with self.assertRaises(CapacityError):ranges(items,[0,1],Budget(index_bytes=210))
        with self.assertRaises(ValueError):ranges(items+items,[0,0],Budget())

@unittest.skipUnless(os.getenv('ML_TEST_LOCAL_BINDING')=='1','offline guest')
class PartitionTests(unittest.TestCase):
    def setUp(self):
        self.store=Meter()
        self.folder=self.enterContext(guest('post'))
        self.guest=self.enterContext(page_session())
        self.cache=DirectoryCache(PageCache(self.guest))
        self.files=fake_table(fake_file(i) for i in range(65))

    def build(self,seq=1,before=None,prior=None,files=None,packed=False):
        w=self.store
        if files is None:files=self.files
        if before is None:before={}
        add={k:files[k] for k in files.keys()-before.keys()}
        drop={k:before[k] for k in before.keys()-files.keys()}
        return reconcile(w,T,snap(seq,files),32,add,drop,prior,self.folder,
                         source=batches(files),packed_layout=packed)

    def open(self,seq=1,files=None,packed=False):
        s=snap(seq,self.files if files is None else files)
        doc=open_directory(self.store,T,s,32,self.cache.budget,packed=packed)
        return PartitionReader(self.store,T,s,32,self.cache,doc)

    def test_grouped_reads_and_updates(self):
        doc,_=self.build(packed=True)
        old=self.open(packed=True)
        self.store.calls.clear()
        first=old.lookup(-1)
        self.assertEqual(first.masks,expected(self.files,-1))
        self.assertEqual((len(first.candidates),first.reads),(32,3))
        self.assertEqual(sum(v for _,v in self.store.calls),first.size)
        self.assertEqual(old.lookup(-1).reads,0)
        live=self.files.copy()
        del live[fake_file(3).file_path]
        f=fake_file(107,part=10)
        live[f.file_path]=f
        new,info=self.build(2,self.files,doc,live,packed=True)
        self.assertEqual(info['unchanged'],30)
        current=self.open(2,live,packed=True)
        for key in (-2,300,10702,-(1<<31)):
            for view,table in ((current,live),(old,self.files)):
                self.assertEqual(view.lookup(key).masks,expected(table,key))
        self.cache.clear()
        entry=new['parts']['10']
        h=entry['physical'][0][0]
        k=self.store.prefix+'index/'+h+'.idx'
        obj,data=self.store.blobs[k]
        self.store.blobs[k]=(obj,bytes(len(data)))
        with self.assertRaises(ValueError):current.lookup(10702)

    def test_cold_and_hot_routing(self):
        doc,report=self.build()
        self.assertEqual(report['rebuilt'],195)
        view=self.open()
        self.assertEqual(len(self.store.calls),1)
        key=100*35+1
        r=view.lookup(key)
        self.assertEqual(r.candidates,(3,))
        self.assertEqual(r.masks,expected(self.files,key))
        self.assertEqual([k for k,_ in self.store.calls],['part_root','page','directory','page'])
        self.assertEqual(r.size,sum(n for _,n in self.store.calls[1:]))
        self.assertEqual(r.reads,3)
        again=view.lookup(key)
        self.assertEqual((again.reads,again.size),(0,0))
        self.assertEqual(len(self.store.calls),4)
        self.assertEqual(view.lookup(2**31-1).masks,{})
        self.assertEqual(view.lookup(-2**31).masks,expected(self.files,-2**31))
        self.assertEqual(self.cache.loads,32)
        with self.assertRaises(ValueError):view.lookup(2**31)
        with self.assertRaises(ValueError):r.query(None,None,snap(2,self.files),{'key':key})

    def test_dropped_vectors_and_old_reader(self):
        original,_=self.build()
        old=self.open()
        files=dict(self.files)
        for i in [3,11,43]:del files[fake_file(i).file_path]
        files.update(fake_table([fake_file(103,3),fake_file(200,9)]))
        self.store.calls.clear()
        new,info=self.build(2,self.files,original,files)
        self.assertEqual(info['rebuilt'],6)
        self.assertEqual(info['changed'],3)
        self.assertEqual(len(self.store.calls),3)
        self.assertEqual(info['unchanged'],29)
        self.assertEqual(new['parts']['0'],original['parts']['0'])
        self.assertNotIn('11',new['parts'])
        current=self.open(2,files)
        for key in [300,4302,1100,3502,10301,20000,-1,-(1<<31),99999]:
            for table,view in [(files,current),(self.files,old)]:
                self.assertEqual(view.lookup(key).masks,expected(table,key))

    def test_whole_query_limits_and_eviction(self):
        self.build()
        def reset(**limits):
            self.cache.pages.close()
            self.cache=DirectoryCache(PageCache(self.guest,Budget(**limits)),slots=1)
            return self.open()
        normal=self.open().lookup(101)
        v=reset(index_reads=2)
        with self.assertRaisesRegex(CapacityError,'request budget'):v.lookup(101)
        self.assertEqual(v.lookup(101).reads,1)
        with self.assertRaises(CapacityError):v.lookup(-1)
        v=reset(index_bytes=normal.size-1)
        with self.assertRaises(CapacityError):v.lookup(101)
        v=reset(files=5)
        with self.assertRaises(CapacityError):v.lookup(-1)
        self.assertEqual(self.cache.loads,0)
        for key in [101,202,101]:self.assertEqual(v.lookup(key).masks,expected(self.files,key))
        self.assertEqual(self.cache.evicted,2)
        # Any one bucket fits, but two or more would exceed the limit.
        v=reset(groups=9)
        with self.assertRaisesRegex(CapacityError,'inventory'):v.lookup(-1)
        self.assertEqual(self.cache.loads,0)
        self.assertEqual(v.lookup(101).masks,expected(self.files,101))
        v=reset(index_reads=3)
        with self.assertRaises(CapacityError):v.lookup(101,spent=[1,30])
        with self.assertRaises(CapacityError):v.lookup(1<<25,spent=[4,0])

    def test_guest_cache_respects_explicit_limits(self):
        self.cache.pages.close()
        self.cache=DirectoryCache.for_guest(self.guest)
        self.assertEqual(self.cache.budget.pages,256)
        self.assertEqual(self.cache.budget.cache,4<<20)
        self.cache.pages.close()
        cap=Budget(pages=2,cache=2048)
        self.cache=DirectoryCache.for_guest(self.guest,cap)
        self.assertEqual(self.cache.budget,cap)
        self.build(packed=True)
        for key in (-1,101,-1,300,101):
            self.assertEqual(self.open(packed=True).lookup(key).masks,expected(self.files,key))
        self.assertLessEqual(self.cache.pages.peak,cap.cache)
        self.assertLessEqual(self.cache.pages.high,cap.pages)
        self.cache.pages.close()
        self.cache=DirectoryCache.for_guest(self.guest,Budget(cache=512))
        with self.assertRaisesRegex(CapacityError,'page exceeds'):
            self.open(packed=True).lookup(-1)
        self.assertEqual(self.cache.loads,0)

    def test_compressed_cache_churn_and_generations(self):
        self.cache.pages.close()
        with self.assertRaises(ValueError):
            DirectoryCache.for_guest(self.guest,Budget(cache=1024),compressed=1024)
        budget=Budget(pages=2,cache=65536)
        self.cache=DirectoryCache.for_guest(self.guest,budget,compressed=32768)
        first,_=self.build(packed=True)
        view=self.open(packed=True)
        answer=view.lookup(-1)
        self.assertEqual(answer.masks,expected(self.files,-1))
        self.store.calls.clear()
        # More live pages than slots, but all of the encoded pages fit.
        repeated=view.lookup(-1)
        self.assertEqual(repeated.masks,answer.masks)
        self.assertEqual(repeated.reads,0)
        self.assertFalse(self.store.calls)
        self.assertGreater(self.cache.compressed.hits,0)
        self.assertLessEqual(self.cache.pages.peak+self.cache.compressed.peak,budget.cache)
        live=self.files.copy()
        del live[fake_file(0).file_path]
        added=fake_file(109)
        live[added.file_path]=added
        self.build(2,self.files,first,live,packed=True)
        fresh=self.open(2,live,packed=True)
        for key in (0,-1,10902):
            self.assertEqual(fresh.lookup(key).masks,expected(live,key))
            self.assertEqual(view.lookup(key).masks,expected(self.files,key))
        self.cache.clear()
        self.assertFalse(self.cache.compressed.entries)
        self.assertGreater(view.lookup(-1).reads,0)

    def test_adaptive_rebalances_after_capacity_eviction_only(self):
        self.build(packed=True)
        self.cache.pages.close()
        with self.assertRaises(ValueError):
            DirectoryCache.for_guest(self.guest,Budget(cache=128),adaptive=True)
        with self.assertRaises(ValueError):
            DirectoryCache.for_guest(self.guest,adaptive=True,compressed=96)
        self.cache=DirectoryCache.for_guest(self.guest,Budget(pages=4),adaptive=True)
        view=self.open(packed=True)
        for _ in range(5):
            self.assertEqual(view.lookup(101).masks,expected(self.files,101))
            self.assertIsNone(self.cache.compressed)
            self.assertEqual(self.cache.pages.budget.cache,4<<20)
        self.cache.clear()
        self.assertIsNone(self.cache.compressed)
        self.assertEqual(view.lookup(-1).masks,expected(self.files,-1))
        self.assertEqual(self.cache.pages.budget.cache,2<<20)
        self.assertEqual(self.cache.compressed.limit,2<<20)
        for _ in range(3):
            self.assertEqual(view.lookup(-1).masks,expected(self.files,-1))
        self.assertEqual(view.lookup(-1).reads,0)
        self.cache.clear()
        self.assertEqual(self.cache.pages.budget.cache,4<<20)
        self.assertGreater(view.lookup(101).reads,0)
        self.assertIsNone(self.cache.compressed)

    def test_encoded_cache_eviction(self):
        self.cache.pages.close()
        self.cache=DirectoryCache.for_guest(self.guest,Budget(pages=1,cache=4096),compressed=200)
        self.build(packed=True)
        view=self.open(packed=True)
        for key in (-1,101,-1,201,101):
            self.assertEqual(view.lookup(key).masks,expected(self.files,key))
        self.assertGreater(self.cache.compressed.evicted,0)
        self.assertLessEqual(self.cache.compressed.peak,200)

    def test_check_child_offsets_before_read(self):
        doc,_=self.build(packed=True)
        self.store.calls.clear()
        s=snap(1,self.files)
        for corrupt in ('missing','negative','extent','layout','hash'):
            d=deepcopy(doc)
            child=d['parts']['1']
            if corrupt=='missing':del child['physical']
            if corrupt=='negative':child['physical'][1]=-1
            if corrupt=='extent':child['physical'][1]=child['physical'][0][1]
            if corrupt=='layout':del d['packed']
            if corrupt=='hash':child['physical'][0][0]='bad'
            with self.assertRaises(ValueError):PartitionReader(self.store,T,s,32,self.cache,d)
        self.assertFalse(self.store.calls)

    def test_wrong_identity_or_damaged_partition(self):
        doc,_=self.build()
        with self.assertRaises(ValueError):validate_root(doc,T,snap(2,self.files),32)
        for corrupt in ('missing','duplicate','total','range','wrong'):
            d=deepcopy(doc)
            if corrupt=='missing':d['routes'].pop()
            if corrupt=='duplicate':d['routes'][0]['members']*=2
            if corrupt=='total':d['parts']['0']['counts'][2]+=1
            if corrupt=='range':d['parts']['0']['hi']=-2**31-1
            if corrupt=='wrong':d['identity']['uuid']='stale'
            with self.assertRaises(ValueError):validate_root(d,T,snap(1,self.files),32)
        p=child_key(self.store,doc['parts']['1'])
        obj,data=self.store.blobs[p]
        self.store.blobs[p]=(obj,data[:-1]+bytes([data[-1]^1]))
        with self.assertRaisesRegex(ValueError,'digest'):self.open().lookup(101)
        self.store.blobs[p]=(obj,data)
        self.assertEqual(self.open().lookup(101).masks,expected(self.files,101))

    def test_routing_vocabulary_boundary(self):
        # Each group fits the extractor. The union can be wider than a
        # single routing vector. Keep a hole before the last signed key.
        import numpy as np
        path=fake_file(1).file_path
        maximum=(1<<31)-1
        for seq,tail in [(10,1),(11,2)]:
            values=[np.arange(131071,dtype='<i4'),np.arange(maximum-tail+1,maximum+1,dtype='<i4')]
            rowcounts=list(map(len,values))
            body=b''.join(pack('<I4s',4+a.nbytes,b'ZDK1')+a.tobytes() for a in values)
            files={path:File(path,1_000_000,sum(rowcounts),(4,800000))}
            def source(paths):
                self.assertEqual(paths,[path])
                yield path,0,rowcounts,body
            doc,report=reconcile(self.store,T,snap(seq,files),32,files,{},None,self.folder,
                                 source=source,packed_layout=True)
            self.assertEqual(report['fallback'],tail-1)
            self.assertEqual(len(doc['routes']),2-tail)
            view=self.open(seq,files,packed=True)
            for key,mask in [(-1,0),(0,1),(131070,1),(131071,0),
                             (maximum-1,2 if tail==2 else 0),(maximum,2)]:
                self.assertEqual(view.lookup(key).masks,{path:mask} if mask else {})
            self.cache.clear()

    def test_random_changes_and_bounded_history(self):
        self._churn(packed=False)

    def test_packed_changes_and_bounded_history(self):
        self._churn(packed=True)

    def _churn(self,packed):
        rng=Random(272)
        files=fake_table([fake_file(1,part=0)])
        doc,_=self.build(files=files,packed=packed)
        pinned=self.open(1,files,packed=packed)
        first=files.copy()
        keys=[-1,-(1<<31),100,101,102]
        for seq in range(2,MAX_LAYERS+5):
            new=dict(files)
            if seq%2==0:
                for p in sorted(new):
                    if bucket(p,32)>0 and rng.random()<.55:del new[p]
            for j in range(4):
                f=fake_file(100*seq+j,part=0 if j==0 else rng.randrange(1,8))
                new[f.file_path]=f
            doc,report=self.build(seq,files,doc,new,packed=packed)
            if seq>MAX_LAYERS:self.assertIsNotNone(doc['parts']['0']['epochs'])
            v=self.open(seq,new,packed=packed)
            samples=[-1,-(1<<31),10000*seq,10000*seq+102,100,201,111111]
            for key in samples:
                self.assertEqual(v.lookup(key).masks,expected(new,key))
            files=new
        # Pinned readers and fresh readers of the first snapshot must
        # agree even after later generations consolidate the index.
        self.cache.clear()
        reopened=self.open(1,first,packed=packed)
        for old in (pinned,reopened):
            for key in keys:self.assertEqual(old.lookup(key).masks,expected(first,key))

    def test_stale_drop_and_no_partial_publication(self):
        old,_=self.build()
        files=self.files.copy()
        path=next(iter(files))
        wrong=fake_file(0,groups=2)
        with self.assertRaisesRegex(ValueError,'retired'):
            reconcile(self.store,T,snap(2,files),32,{}, {path:wrong},old,self.folder)
        self.assertNotIn(key_for(self.store,snap(2,files),32),self.store.blobs)

    def test_iceberg_missed_commit_and_failed_publish(self):
        self._recovery(packed=False)

    def test_packed_iceberg_missed_commit_and_failed_publish(self):
        self.cache.pages.close()
        self.cache=DirectoryCache.for_guest(self.guest,adaptive=True)
        self._recovery(packed=True)

    def _recovery(self,packed):
        from ice_queue import Latest
        with connect(secrets.token_hex(8),local=True) as (w,_),guest('build') as engine,server(manifest()) as db:
            def raw_file(a,b):
                body=fixture(a,b,3)
                path=w.root+'/data/'+digest(body)+'.parquet'
                w.put(path,body,'write')
                return path
            paths=[raw_file(i,i+1) for i in range(4)]
            t=OneTable(w).register(paths[:3])
            a=t.current_snapshot()
            writer=Writer(w,engine,self.folder,packed=packed)
            with Latest(writer) as queue:
                queue.submit(t,a).result(90)
                old=PartitionReader.open(w,t,a,self.cache,packed=packed)
                # Rebuilding the same snapshot from a bounded external
                # grouping must generate the identical immutable root.
                streamed=Writer(w,engine,self.folder,packed=packed)
                with self.assertRaises(CapacityError):streamed.bootstrap(t,a,spill_limit=1)
                self.assertIsNone(streamed.base)
                meta=streamed.bootstrap(t,a)
                self.assertEqual(meta['staging']['files'],3)
                self.assertEqual(streamed.prior,writer.prior)
                t.add_files([paths[3]])
                b=t.current_snapshot()
                more=validate_snapshot(t)
                put=w.put
                def stop(p,raw,kind,*args,**kwargs):
                    if kind=='part_root':raise OSError('simulated publication failure')
                    return put(p,raw,kind,*args,**kwargs)
                with patch.object(w,'put',stop),self.assertRaises(OSError):
                    queue.submit(t,b).result(90)
                self.assertEqual(writer.base,a)
                with self.assertRaises(FileNotFoundError):PartitionReader.open(w,t,b,self.cache,packed=packed)
                merged=raw_file(0,2)
                c=replace(t,[more[p] for p in paths[:2]],[merged])
                self.assertIs(old.follow(t,a),old)
                pending=old.follow(t,c)
                self.assertEqual(pending.hops,2)
                self.assertEqual(pending.lookup(-2).masks,{merged:63,paths[3]:7})
                self.assertEqual(old.lookup(-2).masks,{paths[1]:1})
                for key,count,total in [(-2,1,2),(7,12,30),(-55,0,0)]:
                    case=dict(name='test',key=key,count=count,total=total)
                    wait=pending.lookup(key)
                    with self.assertRaises(ValueError):wait.query(w,db,a,case)
                    out=wait.query(w,db,c,case)
                    self.assertEqual(sorted(out['sql']),['D','Z'])
                result=queue.submit(t,c).result(90)
                self.assertEqual(result['hops'],2)
                self.assertEqual(result['rebuilt'],9)
            copy=Writer(w,engine,self.folder,packed=packed)
            copy.restore(t,c)
            self.assertEqual(copy.prior,writer.prior)
            with patch.object(t,'scan',side_effect=AssertionError('reader enumerated table')):
                new=PartitionReader.open(w,t,c,self.cache,packed=packed)
                with self.assertRaises(ValueError):new.follow(t,a)
                self.assertEqual(new.lookup(-2).masks,{merged:1<<3})
                self.assertEqual(old.lookup(-2).masks,{paths[1]:1})
                for key,count,total in [(-2,1,2),(7,12,30),(-55,0,0)]:
                    case=dict(name='test',key=key,count=count,total=total)
                    q=new.lookup(key)
                    out=q.query(w,db,c,case)
                    if count:self.assertEqual(sorted(out['sql']),['D','Z'])
                    else:self.assertEqual(out['volume'],0)

if __name__=='__main__':unittest.main()
