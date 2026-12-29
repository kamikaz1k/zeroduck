"""Packed list verification, fast-path preservation, and a real SQL check."""
from copy import deepcopy
from unittest.mock import patch
import os,secrets,unittest

from common import manifest
from guest import server
from guard_scale import T
from ice_catalog import OneTable,validate_snapshot,replace
from ice_guest import guest,page_session
from ice_limits import Budget,CapacityError
from ice_lists import attach,build,validate
from ice_parts import PartitionReader,DirectoryCache,reconcile,Writer
from ice_ranges import ranges
from ice_sql import selective
from ice_store import Object,connect
from native_pipe import relay
from native_reader import native
from native_study import statement
from part_scale import inventory,batches,expected,synthetic
from test_creation import upload,table_bytes
from test_parts import Meter,fake_table,fake_file,snap,batches as groups,expected as matches


class Costs(unittest.TestCase):
    def test_request_inventory_and_payload_boundary(self):
        from ice_lists import preflight
        # A list carries its own raw length, distinct files and groups.
        # Real metadata is validated before this cumulative check.
        def entry(size,files,groups):
            return [0,0,0,size,'',0,groups,files,groups,0,0]
        exact=[entry(90,2,4),entry(60,1,2)]
        preflight(exact,Budget(files=3,groups=6,manifest=150))
        for limit in (Budget(files=2),Budget(groups=5),Budget(manifest=149)):
            with self.assertRaises(CapacityError):preflight(exact,limit)
        obj=Object('p',20000,'a','tag')
        items=[(obj,0,4,0),(obj,12000,12004,1)]
        charged=[510,0]
        self.assertEqual(len(ranges(items,charged,Budget(index_bytes=8),fit=True)),2)
        self.assertEqual(charged,[512,8])
        # With only one request left, spanning the gap also has a fixed cost.
        with self.assertRaises(CapacityError):
            ranges(items,[511,0],Budget(index_bytes=12003),fit=True)
        charged=[511,0]
        self.assertEqual(len(ranges(items,charged,Budget(index_bytes=12004),fit=True)),1)
        self.assertEqual(charged,[512,12004])

    def test_scale_fixture_reverses_every_file_without_changing_the_values(self):
        from scale_change import changes,vectors,expected
        from scale_r2 import rotated
        from part_scale import batches as original
        from struct import unpack_from
        def parse(data):
            pieces=[]
            cursor=0
            while cursor<len(data):
                count=4+unpack_from('<I',data,cursor)[0]
                pieces.append(data[cursor:cursor+count])
                cursor+=count
            self.assertEqual(len(pieces),4)
            self.assertEqual(cursor,len(data))
            return pieces
        for n in (32,512,1024,2048):
            for spread in (False,True):
                moved,plus,minus=changes(n,8,spread)
                reverse={p:q for q,p in moved.items()}
                self.assertTrue(plus.keys().isdisjoint(minus))
                self.assertEqual(len(expected(n,-5,moved)),512)
                self.assertEqual(expected(n,1,moved),{next(iter(plus)):8})
                for p,q in moved.items():
                    for before,after in (
                            (vectors([p],n,{}),vectors([q],n,reverse)),
                            (original([p],n),rotated([q],n,reverse))):
                        a,b=next(before),next(after)
                        self.assertEqual((a[0],b[0]),(p,q))
                        self.assertEqual(a[2],b[2][::-1])
                        self.assertEqual(parse(a[3]),parse(b[3])[::-1])

    def test_companion_has_a_finite_capacity_before_any_writes(self):
        from types import SimpleNamespace
        from ice_lists import require_room,MIN_ENTRY
        self.assertEqual(MIN_ENTRY,88)
        require_room(11_636_352,indexed_groups=46_545_408)
        with self.assertRaisesRegex(CapacityError,'list manifest size'):require_room(11_636_353)
        with self.assertRaisesRegex(CapacityError,'list manifest size'):
            require_room(1,indexed_groups=46_545_409)
        # The first impossible file count must stop even if the spool
        # allowance has been raised. No manifest enumeration or guest work.
        w=Meter()
        s=snap(1,{})
        s.summary['total-data-files']=11_636_353
        t=SimpleNamespace(snapshot_by_id=lambda _:s)
        with patch('ice_parts.check_table'),patch('ice_catalog.descriptor_stream') as source:
            writer=Writer(w,None,None,n=4096,packed=True,with_lists=True)
            with self.assertRaisesRegex(CapacityError,'list manifest size'):
                writer.bootstrap(t,s,spill_limit=8<<30)
            source.assert_not_called()
            self.assertIsNone(writer.base)
            self.assertIsNone(writer.prior)
        with self.assertRaisesRegex(CapacityError,'list manifest size'):
            reconcile(w,T,s,4096,{}, {},None,None,packed_layout=True,with_lists=True)
        self.assertFalse(w.calls or w.blobs)

    def test_mandatory_groups_do_not_inflate_stripe_bound(self):
        w=Meter()
        part=dict(hash='1',counts=[4,2048,2048,10240],epochs=[1])
        root=dict(packed=True,parts={'0':part})
        with patch('ice_lists.validate_root'),patch('ice_lists.build_region',side_effect=RuntimeError('reached region')) as make:
            with self.assertRaisesRegex(CapacityError,'list manifest size'):
                build(w,T,None,16,root,None,budget=Budget(manifest=512))
            make.assert_not_called()
            part['epochs']=None
            with self.assertRaisesRegex(RuntimeError,'reached region'):
                build(w,T,None,16,root,None,budget=Budget(manifest=512))
            make.assert_called_once()
        self.assertFalse(w.calls or w.blobs)

    def test_abort_before_building_more_regions(self):
        root=dict(packed=True,parts={str(i):dict(hash=str(i),counts=[1,1,1,1],epochs=[1]) for i in (0,4,8,12)})
        w=Meter()
        with patch('ice_lists.validate_root'),patch('ice_lists.build_region',return_value={'data':'d'*128}) as make:
            with self.assertRaisesRegex(CapacityError,'list manifest size'):
                build(w,T,None,16,root,None,budget=Budget(manifest=300))
        self.assertEqual(make.call_count,2)
        self.assertFalse(w.blobs)

    def test_only_bridge_necessary_gaps(self):
        obj=Object('p',100000,'a','b')
        items=[(obj,a,a+10,i) for i,a in enumerate((0,10000,30000,60000))]
        spent=[1,3]
        b=Budget(index_reads=3,index_bytes=30023)
        jobs=ranges(items,spent,b,fit=True)
        self.assertEqual(len(jobs),2)
        self.assertEqual(spent,[3,30023])
        with self.assertRaises(CapacityError):ranges(items,[1,3],b)
        with self.assertRaises(CapacityError):ranges(items,[1,3],Budget(index_reads=3,index_bytes=30022),fit=True)


@unittest.skipUnless(os.getenv('ML_TEST_LOCAL_BINDING')=='1','requires offline guest')
class Lists(unittest.TestCase):
    def test_routed_and_bounded(self):
        w=Meter()
        total,n=8192,32
        s=synthetic(total,n)
        with guest('post') as fold,page_session() as proc:
            root,_=reconcile(w,T,s,n,{}, {},None,fold,initial=inventory(total,n),
                             source=lambda names:batches(names,n),packed_layout=True)
            ref,report=build(w,T,s,n,root,fold)
            self.assertEqual(report['lists'],128)
            cache=DirectoryCache.for_guest(proc,Budget(files=4096))
            try:
                v=PartitionReader(w,T,s,n,cache,root)
                for invalid in (0,17,1.5,True):
                    with self.assertRaises(ValueError):attach(v,root,ref,fan=invalid)
                with self.assertRaises(CapacityError):v.lookup(-1)
                attach(v,root,ref)
                for k in (-3,-2,1,-4):
                    cache.clear()
                    a=v.lookup(k)
                    self.assertEqual(a.masks,expected(k,n))
                    self.assertIsNone(v.lists.meta)
                cache.clear()
                a=v.lookup(-1)
                self.assertEqual(a.masks,expected(-1,n))
                self.assertEqual(v.lists.metrics['files'],2048)
                self.assertEqual(v.lookup(-1).reads,0)
                # Caller mutation must not change an immutable cached answer.
                a.masks.clear()
                self.assertEqual(v.lookup(-1).masks,expected(-1,n))
                with self.assertRaises(CapacityError):v.lookup(0)
                for change in ['parent','region','route','coverage','bool','decimal']:
                    d=deepcopy(v.lists.meta)
                    r=d['regions']['0']
                    if change=='parent':d['parent']='0'*64
                    elif change=='region':del d['regions']['0']
                    elif change=='route':r['routes'][0]['members'][0][1]=2
                    elif change=='bool':r['routes'][0]['members'][0][1]=False
                    elif change=='decimal':r['lists'][0][1]=float(r['lists'][0][1])
                    else:r['lists'][0][6]-=1
                    with self.assertRaises(ValueError):validate(d,root)
                attach(v,root,(ref[0],ref[1]+1,ref[2]),force=True)
                with self.assertRaises(ValueError):v.lookup(-1)
                attach(v,root,ref,force=True)
                with self.assertRaises(CapacityError):v.lists.admit([512,0])
            finally:cache.pages.close()

    def test_regional_changes_retention_and_interruption(self):
        from ice_parts import key_for,open_directory
        from ice_lists import REGIONAL,read_meta
        from ice_retention import references
        w=Meter()
        data=fake_table(fake_file(i) for i in range(100))
        old=snap(1,data)
        remove=fake_table([fake_file(0)])
        plus=fake_table([fake_file(1000,part=0)])
        live={p:f for p,f in data.items() if p not in remove}|plus
        new=snap(2,live)
        with guest('post') as fold,page_session() as proc:
            first,stats=reconcile(w,T,old,32,data,{},None,fold,packed_layout=True,
                                  source=groups(data),with_lists='regional')
            self.assertEqual(stats['lists']['sealed'],8)
            self.assertEqual(first['lists'][3],REGIONAL)
            parent=read_meta(w,first,first['lists'],verify_all=True)
            def update():
                # A restarted writer inherits the archived format.
                return reconcile(w,T,new,32,plus,remove,first,fold,packed_layout=True,source=groups(plus))
            real=w.span
            def damage(obj,a,b,kind):
                raw=real(obj,a,b,kind)
                return bytes([raw[0]^1])+raw[1:] if kind=='list_region' else raw
            with patch.object(w,'span',damage):
                with self.assertRaisesRegex(ValueError,'region pack checksum'):update()
            self.assertNotIn(key_for(w,new,32,True),w.blobs)
            self.assertEqual(open_directory(w,T,old,32,packed=True),first)
            second,info=update()
            self.assertEqual((info['lists']['sealed'],info['lists']['reused']),(1,7))
            after=read_meta(w,second,second['lists'],verify_all=True)
            retained=references(w,T,new,32)
            for rid,entry in after['regions'].items():
                self.assertEqual(entry==parent['regions'][rid],rid!='0')
                self.assertIn(w.prefix+'index/'+entry['physical'][0][0]+'.idx',retained)
            cache=DirectoryCache.for_guest(proc)
            try:
                for pin,root,files in ((old,first,data),(new,second,live),(old,first,data)):
                    v=attach(PartitionReader(w,T,pin,32,cache,root),root,root['lists'],force=True)
                    for key in (0,100000,-1,100001,900,1<<30):
                        self.assertEqual(v.lookup(key).masks,matches(files,key))
            finally:cache.pages.close()

    def test_split_can_publish_past_the_single_header_limit(self):
        from ice_parts import key_for
        # Exercise the same boundary on a small fixture. Lower only the
        # decoded header allowance to one byte below the flat encoding.
        data=fake_table(fake_file(i,groups=256) for i in range(256))
        s=snap(1,data)
        with guest('post') as fold,page_session() as proc:
            def create(store,layout,budget):
                return reconcile(store,T,s,32,data,{},None,fold,packed_layout=True,
                                 source=groups(data),with_lists=layout,budget=budget)
            _,control=create(Meter(),True,Budget())
            size=control['lists']['raw']
            self.assertLess(control['root'],size)
            exact=Meter()
            create(exact,True,Budget(manifest=size))
            self.assertIn(key_for(exact,s,32,True),exact.blobs)
            limited=Budget(manifest=size-1)
            store=Meter()
            with self.assertRaisesRegex(CapacityError,'list manifest size'):
                create(store,True,limited)
            self.assertNotIn(key_for(store,s,32,True),store.blobs)
            root,report=create(store,'regional',limited)
            self.assertLess(report['lists']['raw'],limited.manifest)
            self.assertIn(key_for(store,s,32,True),store.blobs)
            cache=DirectoryCache.for_guest(proc,limited)
            try:
                view=PartitionReader(store,T,s,32,cache,root)
                view.lists.force=True
                self.assertEqual(view.lookup(0).masks,matches(data,0))
                with self.assertRaises(CapacityError):view.lookup(-1)
                self.assertEqual(view.lookup(0).masks,matches(data,0))
            finally:cache.pages.close()

    def test_regional_churn_across_merges_and_empty_regions(self):
        from random import Random
        from ice_lists import read_meta
        from ice_parts import bucket
        rng=Random(891)
        w=Meter()
        # Leave region zero present across enough generations to require
        # consolidation. Region seven disappears, then returns with new files.
        seed=fake_file(1,part=0,groups=33)
        mixed=fake_file(2,part=31,groups=257)
        live={}
        root=None
        views=[]
        def source(paths):
            for p,a,rows,raw in groups(live)(paths):
                if p!=mixed.file_path:
                    yield p,a,rows,raw
                    continue
                # One unverified group between two indexed slices. The
                # synthetic vectors in test_parts have 16 bytes per group.
                yield p,0,rows[:64],raw[:64*16]
                yield p,64,rows[64:65],None
                yield p,65,rows[65:],raw[65*16:]
        with guest('post') as fold,page_session() as proc:
            cache=DirectoryCache.for_guest(proc,adaptive=True)
            try:
                for generation in range(1,17):
                    old=live.copy()
                    if generation==1:
                        live=fake_table([seed,mixed])
                    else:
                        for p in sorted(old):
                            if p not in (seed.file_path,mixed.file_path) and rng.randrange(5)==0:
                                del live[p]
                        if generation==7:del live[mixed.file_path]
                        if generation==11:live[mixed.file_path]=mixed
                        for i in range(4):
                            f=fake_file(generation*10+i,part=0 if i==0 else rng.randrange(1,28),
                                        groups=rng.choice((1,2,31,32,33,63,64,65,255,256,257)))
                            live[f.file_path]=f
                    a={k:live[k] for k in live.keys()-old.keys()}
                    b={k:old[k] for k in old.keys()-live.keys()}
                    s=snap(generation,live)
                    root,report=reconcile(w,T,s,32,a,b,root,fold,source=source,packed_layout=True,
                                          with_lists='regional' if generation==1 else False)
                    active={bucket(p,32)//4 for p in live}
                    touched={bucket(p,32)//4 for p in a.keys()|b.keys()}
                    self.assertEqual(report['lists']['sealed'],len(active&touched))
                    meta=read_meta(w,root,root['lists'])
                    self.assertEqual(set(map(int,meta['regions'])),active)
                    v=PartitionReader(w,T,s,32,cache,root)
                    v.lists.force=True
                    views.append((v,live.copy()))
                    if generation%4==0:cache.clear()
                    for pin,files in (views[-1],views[rng.randrange(len(views))],views[0]):
                        for k in (-(1<<31),-64,100,264,generation*1000,999999):
                            target=matches(files,k)
                            if mixed.file_path in files:
                                target[mixed.file_path]=target.get(mixed.file_path,0)|(1<<64)
                            self.assertEqual(pin.lookup(k).masks,target)
            finally:cache.pages.close()

    def test_regional_read_boundaries_and_invalid_pieces(self):
        from ice_limits import DEFAULT
        from ice_lists import regions_for,read_meta
        w=Meter()
        total,n=8192,32
        s=synthetic(total,n)
        with guest('post') as fold,page_session() as proc:
            root,stats=reconcile(w,T,s,n,{}, {},None,fold,initial=inventory(total,n),
                         source=lambda names:batches(names,n),packed_layout=True,with_lists='regional')
            ref=root['lists']
            meta=read_meta(w,root,ref)
            entries=meta['regions']
            self.assertEqual(len(entries),8)
            w.calls.clear()
            def read(d=meta,budget=DEFAULT,ids=entries,spent=None):
                return dict(regions_for(w,root,d,ids,budget,spent=[0,0] if spent is None else spent))
            size=sum(e['raw'] for e in entries.values())
            for limit in (Budget(manifest=size-1),Budget(index_bytes=1)):
                with self.assertRaises(CapacityError):read(budget=limit)
            with self.assertRaises(CapacityError):read(spent=[512,0])
            self.assertFalse(w.calls)
            charge=[0,0]
            self.assertEqual(read(budget=Budget(manifest=size),spent=charge).keys(),entries.keys())
            self.assertEqual(charge,[len(w.calls),sum(b for _,b in w.calls)])
            self.assertEqual(charge,[1,stats['lists']['region_packed']])
            first=entries['0']
            self.assertEqual(list(read(ids=['0'])),['0'])
            self.assertEqual(w.calls[-1],('list_region',first['packed']))
            for fault in ('missing','inputs','negative','bool','offset','count','hash','raw','swap','format'):
                with self.subTest(fault=fault):
                    d=deepcopy(meta)
                    e=d['regions']['0']
                    if fault=='missing':del d['regions']['1']
                    if fault=='inputs':e['inputs']='1'*64
                    if fault=='negative':e['packed']=-1
                    if fault=='bool':e['physical'][1]=False
                    if fault=='offset':e['physical'][1]=e['physical'][0][1]
                    if fault=='count':e['lists']+=1
                    if fault=='hash':e['hash']='0'*64
                    if fault=='raw':e['raw']+=1
                    if fault=='swap':d['regions']['0']=dict(entries['1'],inputs=first['inputs'])
                    if fault=='format':d['format']='new'
                    with self.assertRaises(ValueError):
                        validate(d,root)
                        read(d)
            with self.assertRaises(ValueError):read_meta(w,{k:v for k,v in root.items() if k!='lists'},ref[:3])
            with patch('ice_lists.fetch',return_value=[]):
                with self.assertRaisesRegex(ValueError,'missing region'):read()
            cache=DirectoryCache.for_guest(proc,Budget(files=4096))
            try:
                v=PartitionReader(w,T,s,n,cache,root)
                w.calls.clear()
                self.assertEqual(v.lookup(1).masks,expected(1,n))
                self.assertFalse(any(k.startswith('list') for k,_ in w.calls))
                key=w.prefix+'index/'+first['physical'][0][0]+'.idx'
                obj,body=w.blobs.pop(key)
                with self.assertRaises(KeyError):v.lookup(-1)
                self.assertIsNone(v.lists.previous(-1,[0,0]))
                w.blobs[key]=obj,bytes([body[0]^1])+body[1:]
                with self.assertRaisesRegex(ValueError,'header checksum'):v.lookup(-1)
                w.blobs[key]=obj,body
                self.assertEqual(v.lookup(-1).masks,expected(-1,n))
                w.calls.clear()
                self.assertEqual(v.lookup(-1).masks,expected(-1,n))
                self.assertFalse(w.calls)
            finally:cache.pages.close()

    def test_output_changes_slots_and_retained_regions(self):
        w=Meter()
        records=[fake_file(i,part=2,groups=1) for i in range(1,131)]
        records+=[fake_file(400,part=9,groups=300)]
        left=fake_table(records)
        a=snap(1,left)
        with guest('post') as fold,page_session() as proc:
            first,_=reconcile(w,T,a,32,left,{},None,fold,source=groups(left),packed_layout=True)
            ref,_=build(w,T,a,32,first,fold)
            cache=DirectoryCache.for_guest(proc)
            try:
                before=attach(PartitionReader(w,T,a,32,cache,first),first,ref,force=True)
                for k in (100,6500,12900,40291,-2,-(1<<31)):
                    self.assertEqual(before.lookup(k).masks,matches(left,k))
                remove=fake_table(records[:70])
                add=fake_table([fake_file(999,part=2)])
                right={p:f for p,f in left.items() if p not in remove}|add
                b=snap(2,right)
                second,_=reconcile(w,T,b,32,add,remove,first,fold,source=groups(add),packed_layout=True)
                new,report=build(w,T,b,32,second,fold,previous=before.lists)
                self.assertEqual((report['rebuilt'],report['reused']),(1,1))
                after=attach(PartitionReader(w,T,b,32,cache,second),second,new,force=True)
                for k in (100,6500,12900,40291,-2,-(1<<31),99901):
                    self.assertEqual(after.lookup(k).masks,matches(right,k))
                    self.assertEqual(before.lookup(k).masks,matches(left,k))
                attach(after,second,ref,force=True)
                with self.assertRaises(ValueError):after.lookup(99901)
            finally:cache.pages.close()

    def test_real_native_statements(self):
        for regional in (False,True):
            with self.subTest(regional=regional):
                self._statements(regional)

    def _statements(self,regional):
        with connect(secrets.token_hex(8),local=True) as (w,_),guest('build') as engine, \
                guest('post') as folder,page_session() as proc,server(manifest()) as db,relay() as pipe:
            keys=[[2,7,-9,52,110],[-1,1,2,None],[3,7,7,4],[123,0,None,2]]
            paths=[upload(w,table_bytes(k,plain=i==2,group=2)) for i,k in enumerate(keys)]
            t=OneTable(w).register(paths)
            s=t.current_snapshot()
            wr=Writer(w,engine,folder,packed=True)
            wr(t,s)
            ref,_=build(w,t,s,32,wr.prior,folder,regional=regional)
            self.assertEqual(len(ref),4 if regional else 3)
            inv=validate_snapshot(t)
            cache=DirectoryCache.for_guest(proc,adaptive=True)
            try:
                v=attach(PartitionReader.open(w,t,s,cache,packed=True),wr.prior,ref,force=True)
                for k in (7,42,0,123,2,-1,-9):
                    count=sum(row.count(k) for row in keys)
                    case=dict(name='lists',count=count,key=k,total=count)
                    ans,plan=native(v,t,s,statement(k),pipe=pipe)
                    self.assertEqual(ans['answer'],f'{count},{count if count else "NULL"}')
                    expected_masks=plan.masks.copy()
                    plan.masks.clear()
                    w.data.clear()
                    again,repeated=native(v,t,s,statement(k),pipe=pipe)
                    self.assertEqual(again['answer'],ans['answer'])
                    self.assertEqual((again['index_gets'],again['index_bytes']),(0,0))
                    self.assertEqual(repeated.masks,expected_masks)
                    self.assertFalse(set(w.stats())-{'query','file_head','footer','header'})
                    hit=v.lookup(k)
                    self.assertEqual(hit.masks,expected_masks)
                    idx=hit.query(w,db,s,case)
                    scan=selective(w,db,s,inv,case,{},'scan')
                    self.assertEqual(idx['volume'],ans['data_bytes'])
                    self.assertLessEqual(idx['volume'],scan['volume'])
                def run(view,target,k):
                    return native(view,t,target,statement(k),pipe=pipe)
                # A forced scan in a plain file still gives SQL an empty answer.
                self.assertEqual(run(v,s,42)[0]['answer'],'0,NULL')
                self.assertEqual(run(v,s,42)[0]['index_gets'],0)
                added=[42,42,42,5]
                new=upload(w,table_bytes(added,group=2))
                t.add_files([new])
                b=t.current_snapshot()
                pending,_=run(v,b,42)
                self.assertTrue(pending['lag'])
                self.assertEqual(pending['answer'],'3,3')
                self.assertEqual(run(v,s,42)[0]['answer'],'0,NULL')
                wr(t,b)
                refb,_=build(w,t,b,32,wr.prior,folder,previous=v.lists)
                self.assertEqual(len(refb),len(ref))
                vb=attach(PartitionReader.open(w,t,b,cache,packed=True),wr.prior,refb,force=True)
                base,prior=run(vb,b,42)
                self.assertIn(new,prior.masks)
                self.assertEqual(base['answer'],'3,3')
                self.assertEqual(run(vb,b,42)[0]['index_gets'],0)
                files=validate_snapshot(t)
                merged=upload(w,table_bytes(keys[0]+added,group=3))
                c=replace(t,[files[paths[0]],files[new]],[merged])
                waiting,moved=run(vb,c,42)
                self.assertTrue(waiting['lag'])
                self.assertEqual(waiting['answer'],'3,3')
                self.assertNotIn(new,moved.masks)
                self.assertIn(merged,moved.masks)
                wr(t,c)
                refc,_=build(w,t,c,32,wr.prior,folder,previous=vb.lists)
                vc=attach(PartitionReader.open(w,t,c,cache,packed=True),wr.prior,refc,force=True)
                for view,snap,want,retired in ((vc,c,merged,new),(vb,b,new,merged)):
                    latest,seen=run(view,snap,42)
                    self.assertEqual(latest['answer'],'3,3')
                    self.assertNotIn(retired,seen.masks)
                    self.assertIn(want,seen.masks)
                    self.assertEqual(run(view,snap,42)[0]['index_gets'],0)
            finally:cache.pages.close()


if __name__=='__main__':unittest.main()
