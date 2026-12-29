"""Synthetic snapshot and routing checks. The integration test uses local storage."""
import os,secrets,unittest,struct,tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import pyarrow as pa
import pyarrow.parquet as pq
from pyiceberg.manifest import ManifestContent
from ice_store import connect,Conflict,digest
from ice_catalog import OneTable,SCHEMA,validate_snapshot,descriptors,replace
from ice_guest import guest
from ice_index import advance,read_index,publish,lists,validate
from ice_read import install,masks,check_probes
from ice_sql import mask,metadata,query,mapped_groups

class Iceberg(unittest.TestCase):
    def test_read_does_not_create_run(self):
        from ice_study import init
        with tempfile.TemporaryDirectory() as temp,patch('ice_study.BASE',Path(temp)):
            with self.assertRaises(FileNotFoundError):init()
            self.assertFalse((Path(temp)/'run').exists())
            new=init(create=True)
            self.assertEqual(new,init())
            (Path(temp)/'run').write_text('invalid')
            with self.assertRaises(ValueError):init()

    def test_noncontiguous_coverage_costs(self):
        import numpy as np
        from planning import feature_costs,payload
        # Live files can be in any order. Known and unknown groups alternate.
        layout=dict(groups=[dict(lo=4+j*12,hi=14+j*12) for j in range(4)],
                    files=[dict(first=0,groups=4,bytes=100)])
        present=np.array([[1,0,0],[1,1,0],[0,1,0],[0,0,1]],dtype=bool)
        for known in range(16):
            _,_,_,volumes,gets,files,_=feature_costs(layout,present,known)
            for k in range(3):
                bits=sum(1<<j for j in range(4) if present[j,k] or not (known>>j)&1)
                p=payload(layout,bits)
                self.assertEqual((p['bytes'],p['gets'],p['files']),(volumes[k],gets[k],files[k]))

    def test_mixed_ids_preserve_columns(self):
        def projected(ids):
            schema=pa.schema([f if id_ is None else f.with_metadata({'PARQUET:field_id':str(id_)})
                              for f,id_ in zip(SCHEMA,ids,strict=True)])
            buf=pa.BufferOutputStream()
            rows=pa.table([[7,12],[0,10],[13,19]],schema=schema)
            pq.write_table(rows,buf,row_group_size=1)
            data=buf.getvalue().to_pybytes()
            start=len(data)-8-int.from_bytes(data[-8:-4],'little')
            g=mapped_groups(data[start:],[1,1])
            received=pq.ParquetFile(pa.BufferReader(data[:start]+g.choose([1])))
            self.assertTrue(received.read().equals(rows.slice(1)))
            return g.legacy,g.raw[:g.start]
        legacy,a=projected([None]*3)
        tagged,b=projected([1,2,3])
        self.assertTrue(legacy and not tagged and a==b)
        for bad in ([1,3,2],[None,2,None],[1,7,3]):
            with self.assertRaisesRegex(ValueError,'field IDs'):projected(bad)

    def test_uncovered_file_cannot_be_skipped(self):
        layout=dict(groups=[{}, {}, {}],files=[dict(first=0,groups=1,path='A'),dict(first=1,groups=2,path='C')])
        self.assertEqual(mask(layout,{'A':0,'B':2}),6)
        self.assertEqual(mask(layout,{'A':1,'B':0}),7)
        self.assertEqual(mask(layout,{'A':0,'C':2}),4)
        self.assertEqual(mask(layout,{'A':0,'C':0}),7)
        self.assertEqual(mask(layout,{'A':0,'C':0},allow_empty=True),0)
        self.assertEqual(mask(layout,{'A':0,'B':0},allow_empty=True),6)
        with self.assertRaises(ValueError):mask(layout,{'C':4})

    def test_bad_vectors_rejected(self):
        wire=struct.pack('<I4si',8,b'ZDK1',42)
        self.assertEqual(list(lists(wire,[1])),[wire[4:]])
        for other in (wire[:-1],wire+wire,wire[:4]+b'bad!'+wire[8:],struct.pack('<I',1)+b'X'):
            with self.assertRaises(ValueError):list(lists(other,[1]))

    def test_missing_or_wrong_descriptor(self):
        f=SimpleNamespace(file_size_in_bytes=320,record_count=12,split_offsets=[4])
        d=dict(sha='abc',bytes=320,rows=[12],index_bytes=16)
        validate({'abc.parquet':d},{'abc.parquet':f})
        for entry in ({},{'abc.parquet':dict(d,sha='changed')},{'abc.parquet':dict(d,rows=[3])}):
            with self.assertRaises(ValueError):validate(entry,{'abc.parquet':f})

    def test_unsupported_delete_manifest(self):
        s=SimpleNamespace(manifests=lambda io:[SimpleNamespace(content=ManifestContent.DELETES)])
        with patch('ice_catalog.check_table'):
            with self.assertRaisesRegex(ValueError,'delete-aware'):
                descriptors(SimpleNamespace(io=None),s,changed=True)

    def test_rollback(self):
        # The checkpoint is outside the retained lineage. Fall back to
        # the entire pinned live set, never the old positive postings.
        first=SimpleNamespace(parent_snapshot_id=None,snapshot_id=1)
        late=SimpleNamespace(parent_snapshot_id=1,snapshot_id=2)
        with patch('ice_index.descriptors',return_value=({'current':1},{})):
            self.assertEqual(advance(None,late,{'stale':2},first),({'current':1},0))

    @unittest.skipUnless(os.environ.get('ML_TEST_LOCAL_BINDING')=='1','local Wrangler and offline guest')
    def test_local_iceberg_and_zerolang(self):
        with connect(secrets.token_hex(8),local=True) as (w,_),guest('build') as writer,guest('read') as reader:
            def stage(a,b,group=4,tagged=False):
                schema=pa.schema([f.with_metadata({'PARQUET:field_id':str(i)})
                                  for i,f in enumerate(SCHEMA,1)]) if tagged else SCHEMA
                buf=pa.BufferOutputStream()
                pq.write_table(pa.table([list(range(a,b)),[j%11 for j in range(a,b)],[1]*(b-a)],schema=schema),
                               buf,row_group_size=group,compression='snappy')
                raw=buf.getvalue().to_pybytes()
                path=w.root+'/data/'+digest(raw)+'.parquet'
                w.put(path,raw,'write')
                return path
            paths=[stage(0,12),stage(12,20),stage(20,40)]
            catalog=OneTable(w)
            table=catalog.register(paths)
            f1=validate_snapshot(table)
            s1=table.current_snapshot()
            publish(w,table,s1,f1,{},writer)
            old=read_index(w,table,s1,f1)
            initial,_=install(w,reader,{},old,1)
            check_probes(initial,masks(reader,initial,[0,7,10,11]))
            tag,loc=catalog.current()
            merged=stage(0,20,7,tagged=True)
            replace(table,[f1[k] for k in paths[:2]],[merged])
            t2=OneTable(w).load_table()
            s2=t2.current_snapshot()
            f2,hops=advance(t2,s1,f1,s2)
            self.assertEqual((set(f2),hops),({merged,paths[-1]},1))
            self.assertEqual(set(f2),set(validate_snapshot(t2)))
            with self.assertRaises(Conflict):w.put(catalog.pointer,b'{}','catalog',tag)
            with self.assertRaises(FileNotFoundError):read_index(w,t2,s2,f2)
            r=publish(w,t2,s2,f2,old,writer)
            self.assertEqual((r['reused'],r['added'],r['retired']),(1,1,2))
            new=read_index(w,t2,s2,f2)
            current,info=install(w,reader,initial,new,2)
            self.assertEqual(info['loaded'],1)
            key_masks=masks(reader,current,[0,7,10,11])
            check_probes(current,key_masks)
            self.assertEqual(key_masks[10][merged],2)
            self.assertEqual(key_masks[11][merged],0)
            from common import manifest
            from guest import server
            control=dict(key=10,name='synthetic',count=3,total=3)
            cache={p:metadata(w,f) for p,f in f2.items()}
            with server(manifest()) as sql,patch('ice_sql.step'):
                prior_masks=masks(reader,current,[10])[10].copy()
                prior_masks.pop(merged)
                for label,selections in [('current',key_masks[10]),('waiting',prior_masks),('scan',{})]:
                    r=query(w,sql,s2,cache,f2,control,selections,label)
                    self.assertEqual(set(r['sql']),{'Z','D'})
                    self.assertEqual((r['mapped'],r['files']),(1,2))
                    self.assertEqual(r['expected'],[3,3])
            self.assertEqual(read_index(w,t2,s1,f1),old)
            with self.assertRaises(ValueError):read_index(w,t2,s1,f2)
            with self.assertRaises(Conflict):
                w.put(w.prefix+'index/'+str(s1.snapshot_id)+'.json',b'{}','root')
            self.assertEqual(set(validate_snapshot(catalog.open(loc))),set(paths))
            final=stage(0,40,13)
            replace(t2,list(f2.values()),[final])
            t3=catalog.load_table()
            f3,hops=advance(t3,s1,f1,t3.current_snapshot())
            self.assertEqual((set(f3),hops),({final},2))
            self.assertEqual(set(f3),set(validate_snapshot(t3)))
            self.assertEqual(t3.current_snapshot().summary.operation.value,'replace')

if __name__=='__main__':unittest.main()
