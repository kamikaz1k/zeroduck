"""An actual local Iceberg commit interleaved with pre-commit index capture."""
import os,secrets,unittest
from dataclasses import replace as amend
import pyarrow as pa
import pyarrow.parquet as pq
from ice_store import connect,digest
from ice_guest import guest,page_session
from ice_catalog import OneTable,SCHEMA,replace,validate_snapshot
from ice_pages import update,open_root
from ice_cache import PageCache,reader
from ice_stage import Capture,finish
from ice_limits import Budget,CapacityError

@unittest.skipUnless(os.getenv('ML_TEST_LOCAL_BINDING')=='1','local Wrangler and offline guest')
class Stage(unittest.TestCase):
    def test_commit_lost_draft_and_recovery(self):
        with connect(secrets.token_hex(8),local=True) as (w,_),guest('build') as build,guest('post') as post,page_session() as probe:
            def data(start,stop,n,tagged=False):
                schema=pa.schema([f.with_metadata({'PARQUET:field_id':str(i)})
                                  for i,f in enumerate(SCHEMA,1)]) if tagged else SCHEMA
                buf=pa.BufferOutputStream()
                pq.write_table(pa.table([list(range(start,stop)),list(range(start,stop)),[2]*(stop-start)],schema=schema),
                                  buf,compression='snappy',row_group_size=n)
                raw=buf.getvalue().to_pybytes()
                key=w.root+'/data/'+digest(raw)+'.parquet'
                w.put(key,raw,'write')
                return key,raw
            paths=[data(i,i+30,5)[0] for i in (0,30,60)]
            t=OneTable(w).register(paths)
            s=t.current_snapshot()
            files=validate_snapshot(t)
            update(w,t,s,files,None,build,post,namespace='pages')
            base=open_root(w,t,s,files,namespace='pages')
            path,body=data(0,60,3,True)
            with Capture(build,Budget(staging=1)) as cap,self.assertRaises(CapacityError):
                cap.add(path,body)
            with Capture(build) as cap:
                with self.assertRaises(ValueError):cap.add(path,body+b'!')
                cap.add(path,body)
                self.assertEqual(cap.groups,20)
                draft,_=cap.prepare(w,t,s,files,set(paths[:2]),[path],base,post)
                self.assertEqual(w.stats()['root']['PUT'],1)
                self.assertNotIn(b'"identity"',draft.content)
            self.assertFalse(cap.work.exists())
            self.assertEqual(t.current_snapshot(),s)
            target=replace(t,[files[p] for p in paths[:2]],[path])
            after=validate_snapshot(t)
            missed=amend(draft,sha='f'*64)
            with self.assertRaises(ValueError):missed.bind(t,s,target,after)
            with self.assertRaises(ValueError):draft.bind(t,s,target,files)
            before=w.stats()['dictionary']['GET']
            cache=PageCache(probe)
            for ticket,ns in [(draft,'staged'),(missed,'queue')]:
                descriptors,result=finish(w,t,s,files,target,base,ticket,build,post,namespace=ns)
                self.assertEqual(descriptors.keys(),after.keys())
                self.assertEqual(result['staged'],ns=='staged')
                self.assertEqual(result['rebuilt'],0 if ns=='staged' else 20)
                view=reader(w,t,target,after,cache=cache,namespace=ns)
                self.assertEqual(view.lookup(11)[path],1<<3)
                self.assertEqual(view.lookup(70)[paths[2]],1<<2)
                self.assertFalse(any(view.lookup(-4).values()))
                self.assertEqual(w.stats()['dictionary']['GET'],before+(0 if ns=='staged' else 20))
            cache.close()

if __name__=='__main__':unittest.main()
