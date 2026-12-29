"""Boundaries, stale data, paged lookup, overflow and partial SQL results."""
import os,secrets,unittest
from types import SimpleNamespace as S
from unittest.mock import patch,Mock
import pyarrow as pa
import pyarrow.parquet as pq
from common import manifest
from guest import server
from ice_limits import Budget,CapacityError,DEFAULT,directory,resident_size
from ice_store import connect,digest
from ice_catalog import OneTable,SCHEMA,validate_snapshot
from ice_index import publish,read_index,validate
from ice_cache import PageCache,reader
from ice_pages import update,validate_pages
from ice_guest import guest
from ice_read import install,masks,Resident
from ice_sql import query,metadata,selective,Pinned

def record(groups=32):
    return S(file_size_in_bytes=512,record_count=groups,split_offsets=list(range(groups)))

def fake_files(n,groups=32):return {str(i)+'.parquet':record(groups) for i in range(n)}

def fixture(a,b,groups=33):
    # One rare negative ID per file and a match in every group. The
    # positive count column deliberately has different values per file.
    col=[[],[],[]]
    for i in range(a,b):
        for j in range(groups):
            col[0].extend((i*100+j,)*2)
            col[1].extend((7,-(i+1) if j==0 else j+100))
            col[2].extend((i+1,2))
    buf=pa.BufferOutputStream()
    pq.write_table(pa.table(col,schema=SCHEMA),buf,row_group_size=2,compression='snappy')
    return buf.getvalue().to_pybytes()

class Capacity(unittest.TestCase):
    def test_broken_guest_reply_requires_fresh_session(self):
        needed={('page',1):(None,(1,1,0,12,24,'digest'))}
        for error in ('load','drop','truncated','invalid-mask'):
            proc=S(load_page=Mock(),drop_page=Mock(),probe_pages=Mock(return_value=[1]))
            cache=PageCache(proc)
            def lookup():return cache.probe(1,needed,lambda *args:b'x'*24)
            if error=='load':proc.load_page.side_effect=OSError('lost ack')
            if error=='drop':
                lookup()
                proc.drop_page.side_effect=OSError('lost ack')
            if error=='truncated':proc.probe_pages.return_value=[]
            if error=='invalid-mask':proc.probe_pages.return_value=[2]
            with self.assertRaises((ValueError,OSError)):
                if error=='drop':cache.clear()
                else:lookup()
            with self.assertRaises(RuntimeError):lookup()
            with self.assertRaises(ValueError):PageCache(proc)

    def test_exclusive_scratch_slots(self):
        for move in [True,False]:
            with self.subTest(move=move):self.exercise_slot(move)

    def exercise_slot(self,move):
        from scratch import Scratch
        from tempfile import TemporaryDirectory
        from pathlib import Path
        from common import SHARED
        with TemporaryDirectory(dir=SHARED) as tmp:
            names=[Path(tmp)/str(i) for i in range(6)]
            names[0].write_bytes(b'keep')
            with Scratch(1,move=move) as work:
                with self.assertRaises(FileExistsError):
                    with work.lease(0,names[0]):self.fail('reused unrelated file')
                self.assertEqual(names[0].read_bytes(),b'keep')
                with work.lease(0,names[1]) as fd:
                    inode=os.fstat(fd).st_ino
                    self.assertEqual(os.pwrite(fd,b'abc',50),3)
                    with self.assertRaises(RuntimeError):
                        with work.lease(0,names[2]):self.fail('simultaneous access')
                    with self.assertRaises(ValueError):
                        with work.lease(1,names[3]):self.fail('unbounded slots')
                self.assertFalse(names[1].exists())
                with self.assertRaisesRegex(OSError,'interrupted'):
                    with work.lease(0,names[4]) as fd:
                        self.assertEqual(names[4].read_bytes(),b'')
                        self.assertEqual(os.fstat(fd).st_ino,inode)
                        os.pwrite(fd,b'abc',0)
                        raise OSError('interrupted')
                self.assertFalse(names[4].exists())
                with work.lease(0,names[5]) as fd:self.assertEqual(os.fstat(fd).st_size,0)
            self.assertFalse(work.directory.exists())
            with self.assertRaises(RuntimeError):
                with work.lease(0,names[5]):self.fail('used after close')

    def test_latency_gate_requires_both_thresholds(self):
        from guard_audit import SHORT,read_gate
        c=dict(probes={s:dict(plan=dict(shift=5.001,change=.05)) for s in ('1','5')})
        a=dict(cases={name:{e:dict(shift=5,change=20) for e in 'ZD'} for name in SHORT})
        result=read_gate(c,a)
        self.assertTrue(result['passed'])
        self.assertEqual(len(result['tests']),8)
        c['probes']['1']['plan']['change']=.051
        a['cases']['low']['Z']['shift']=5.1
        self.assertEqual([r['name'] for r in read_gate(c,a)['tests'] if r['investigate']],['plan S1','low Z'])
        del a['cases']['rare']
        with self.assertRaises(KeyError):read_gate(c,a)

    def test_v1_publication_stops_before_io(self):
        for count,n in [(129,1),(1,33),(1,0)]:
            wire=Mock()
            files=fake_files(count,n)
            with self.assertRaises(CapacityError):publish(wire,None,None,files,{},None)
            with self.assertRaises(CapacityError):read_index(wire,None,None,files)
            self.assertEqual(wire.mock_calls,[])
        self.assertEqual(directory(fake_files(128),resident=True),4096)
        with self.assertRaises(CapacityError):directory(fake_files(128),Budget(groups=4000))

    def test_frame_and_memory_limits(self):
        for size in (15999996,16000000):
            index={'0.parquet':dict(rows=[1]*32,bytes=512,index_bytes=size,sha='0')}
            if size<16000000:validate(index,fake_files(1))
            else:
                with self.assertRaises(CapacityError):validate(index,fake_files(1))
        with self.assertRaises(CapacityError):
            resident_size({'f':dict(rows=[1],index_bytes=12)},Budget(resident=11))
        with self.assertRaises(CapacityError):
            install(None,None,{},dict.fromkeys(range(129),{}),1)

    def test_no_early_download(self):
        class Dummy:
            nf=107
            def __init__(self):self.calls=0
            def sql(self,*args,**kwargs):self.calls+=1;return 1
        def case(n,budget,allow,choices=None):
            db=Dummy()
            cache={str(i):(S(size=32),S(counts=[1],legacy=False,raw=b'',choose=lambda _:b'PAR1'),28,[(4,8)])for i in range(n)}
            with patch('ice_sql.step'),patch('ice_sql.fetch',return_value=4*(1 if choices else n)) as fetch:
                def run():return query(S(stats=lambda:{}),db,S(sequence_number=6),cache,cache,
                              dict(count=1,total=1),choices or {},'scan',budget=budget)
                if allow:run()
                else:
                    with self.assertRaises(CapacityError):run()
                self.assertEqual((fetch.call_count,db.calls),(1,2) if allow else (0,0))
        case(107,DEFAULT,True)
        case(108,DEFAULT,False)
        case(129,DEFAULT,True,{str(i):int(i==128) for i in range(129)})
        case(4,Budget(reads=3),False)
        case(4,Budget(data=15),False)
        case(4,Budget(fetch_files=3),False)
        case(4,Budget(files=3),False)
        case(4,Budget(footers=32),True)
        case(4,Budget(footers=31),False)

    def test_metadata_limits_pin_and_lazy_paths(self):
        f=(S(size=100),S(raw=b'1234',counts=[1,1]),88,[(4,8),(8,12)])
        data={'a':f,'b':f}
        with self.assertRaises(CapacityError):Pinned(data,data,budget=Budget(per_file=1))
        with self.assertRaises(CapacityError):Pinned(data,data,budget=Budget(groups=3))
        bound=Pinned(data,data,budget=Budget(footers=24))
        db=S(nf=107)
        strict=Budget(footers=23)
        with self.assertRaisesRegex(CapacityError,'footer budget'):
            query(None,db,None,bound,bound,{}, {},'scan',budget=strict)
        with patch('ice_sql.metadata',return_value=f),patch('ice_sql.fetch') as fetch:
            with self.assertRaisesRegex(CapacityError,'footer budget'):
                selective(None,db,None,fake_files(2,2),{}, {},'current',budget=strict)
            fetch.assert_not_called()

    def test_stop_at_first_unaffordable_range(self):
        from planning import plan
        # The third range has no offsets. It must never be materialized.
        layout=dict(files=[dict(groups=5,first=0,bytes=80)],
                    groups=[dict(lo=4,hi=9),{},dict(lo=16,hi=20),{},{}])
        with self.assertRaisesRegex(CapacityError,'request budget'):
            plan(layout,0b10101,max_ranges=1)

    def test_failed_install_cannot_serve_stale_bits(self):
        r=S(install=Mock(side_effect=ValueError('io')))
        initial={'a':Resident(0,{},b'')}
        r.active=initial
        with patch('ice_read.retrieve',return_value=b'fake'),self.assertRaises(ValueError):
            install(None,r,initial,{'b':dict(rows=[1],index_bytes=4)},2)
        with self.assertRaises(ValueError):masks(r,initial,[7])

    def test_release_projected_blocks_even_with_open_guest_handle(self):
        from contextlib import ExitStack
        cache={'a':(S(size=1<<20),S(counts=[12],legacy=False,raw=b'',choose=lambda _:b'PAR1'),
                    (1<<20)-4,[(4,8)])}
        db=S(nf=1,sql=lambda *args,**kw:1)
        for fail in (False,True):
            copies=[]
            with ExitStack() as cleanup:
                def fetch(w,ranges,files,meta,handles):
                    fd=os.dup(handles[0])
                    cleanup.callback(os.close,fd)
                    copies.append(fd)
                    self.assertEqual(os.fstat(fd).st_size,1<<20)
                    if fail:raise OSError('incomplete download')
                    return 4
                def run():
                    query(S(stats=lambda:{}),db,S(sequence_number=1),cache,cache,dict(count=1,total=9),{},'scan')
                with patch('ice_sql.step'),patch('ice_sql.fetch',fetch):
                    if fail:
                        with self.assertRaises(OSError):run()
                    else:run()
                self.assertEqual(os.fstat(copies[0]).st_size,0)
                self.assertEqual(os.fstat(copies[0]).st_nlink,0)

    @unittest.skipUnless(os.getenv('ML_TEST_LOCAL_BINDING')=='1','offline guest and local binding')
    def test_dynamic_snapshot_and_sql(self):
        with connect(secrets.token_hex(8),local=True) as (w,_),guest('build') as engine,guest('post') as post,guest('read') as small:
            def put(i):
                data=fixture(i,i+1,32 if i<3 else 33)
                path=w.root+'/data/'+digest(data)+'.parquet'
                w.put(path,data,'write')
                return path
            paths=[put(i) for i in range(130)]
            t=OneTable(w).register(paths[:3])
            old=validate_snapshot(t)
            a=t.current_snapshot()
            self.assertEqual(update(w,t,a,old,None,engine,post)['kind'],'resident')
            warm=reader(w,t,a,old,resident=small)
            self.assertEqual(sum(v.bit_count() for v in warm.lookup(7).values()),96)
            t.add_files(paths[3:])
            live=validate_snapshot(t)
            b=t.current_snapshot()
            self.assertEqual(len(live),130)
            pages=update(w,t,b,live,warm.doc,engine,post)
            self.assertEqual(pages['kind'],'paged')
            self.assertEqual(pages['result']['rebuilt'],4287)
            cache=PageCache(post)
            wide=reader(w,t,b,live,cache=cache)
            every=wide.lookup(7)
            self.assertEqual(sum(v.bit_count() for v in every.values()),4287)
            first=cache.metrics()['loads']
            self.assertGreater(first,0)
            self.assertEqual(wide.lookup(7),every)
            self.assertEqual(cache.metrics()['loads'],first)
            self.assertEqual(warm.lookup(7).keys(),old.keys())
            self.assertEqual(wide.lookup(-130)[paths[129]],1)
            for key in [-1,-129,7,115,-1000]:
                hits=wide.lookup(key)
                for i,path in enumerate(paths):
                    groups=len(live[path].split_offsets)
                    want=(1<<groups)-1 if key==7 else (1<<15 if key==115 else int(key==-i-1))
                    self.assertEqual(hits[path],want)
            # The old snapshot remains usable. A changed manifest must stop.
            bad=dict(wide.doc,stripes=wide.doc['stripes'][1:])
            with self.assertRaises(ValueError):validate_pages(bad,t,b,live)
            before=w.stats()['page']['GET']
            denied=Budget(index_reads=1,cache=256,pages=1)
            with self.assertRaises(ValueError):PageCache(post,denied)
            cache.close()
            with self.assertRaises(RuntimeError):wide.lookup(7)
            restrictive=PageCache(post,denied)
            limited=reader(w,t,b,live,cache=restrictive,budget=denied)
            with self.assertRaises(CapacityError):limited.lookup(7)
            self.assertEqual(w.stats()['page']['GET'],before)
            restrictive.close()
            cache=PageCache(post)
            wide=reader(w,t,b,live,cache=cache)
            meta={p:metadata(w,f) for p,f in live.items()}
            with server(manifest()) as db,patch('ice_sql.step'):
                for key,count,total,batches in [(7,4287,33*sum(range(1,131))-6,2),(-130,1,2,1),
                                                (-1000,0,0,0),(-1,1,2,2)]:
                    terms={} if key==-1 else wide.lookup(key)
                    r=query(w,db,b,meta,live,dict(name='dynamic',key=key,count=count,total=total),terms,'current')
                    self.assertEqual(r['batches'],batches)
                miss=dict(name='verified miss',key=-1000,count=0,total=0)
                self.assertEqual(query(w,db,b,meta,live,miss,{},'scan')['batches'],2)
                before=w.stats()
                r=selective(w,db,b,live,miss,wide.lookup(-1000),'current')
                self.assertEqual((r['expected'],r['gets'],r['sql']),([0,None],0,{}))
                self.assertEqual(before,w.stats())
                rare=dict(name='one result',key=-130,count=1,total=2)
                partial=wide.lookup(-130)
                del partial[paths[129]]
                r=selective(w,db,b,live,rare,partial,'waiting')
                self.assertEqual((r['files'],r['groups']),(1,33))
                bound=Pinned(meta,live)
                self.assertEqual(query(w,db,b,bound,bound,rare,wide.lookup(-130),'current')['groups'],1)
            cache.clear()

if __name__=='__main__':unittest.main()
