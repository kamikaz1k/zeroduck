"""Fast tests on synthetic integer groups. No VM or remote access needed."""
import unittest
import json
import os
from hashlib import sha256
from struct import pack
import dictionary as dc
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
from guest import files_for,bits,string
from planning import plan,payload,selected,CAP,GAP
from storage import encode,decode,root_payload,root_ids
from packs import packet,unpack,make_root,parse_root,cuts
from pipeline import check_vectors
from writer import examine
from remote_data import Groups,Part
import closed,rolling,bulk,exposure,compaction

def small():
    groups=[]
    for i in range(5):
        start=4+(i%3)*100
        groups.append(dict(lo=start,hi=start+90,index_bytes=12,rows=4))
    files=[dict(first=0,groups=3,bytes=350,index_bytes=36),dict(first=3,groups=2,bytes=250,index_bytes=24)]
    return dict(groups=groups,files=files,expected=dict(low='11',miss='00'))

class Invariants(unittest.TestCase):
    def test_verified_group_relocation(self):
        schema=pa.schema([(k,pa.int32()) for k in ('cell_id','feature_id','value_count')])
        output=pa.BufferOutputStream()
        groups=[]
        raw=b''
        with pq.ParquetWriter(output,schema,compression='snappy',use_dictionary=True,
                              data_page_size=262144,data_page_version='1.0',write_statistics=True) as writer:
            for row,keys in enumerate(([7,42],[7,9])):
                writer.write_table(pa.table([[row,row],keys,[1,2]],schema=schema))
                data=b'ZDK1'+pack('<ii',*keys)
                groups.append(dict(rows=2,index_bytes=4+len(data),sha=sha256(data).hexdigest()))
                raw+=pack('<I',len(data))+data
        body=output.getvalue().to_pybytes()
        metadata=pq.ParquetFile(pa.BufferReader(body)).metadata
        groups[0]['hi']=metadata.row_group(1).column(0).dictionary_page_offset
        f=dict(groups=2,bytes=len(body),sha=sha256(body).hexdigest(),first=0,index_bytes=len(raw))
        l=dict(files=[f],groups=groups)
        receipt=compaction.compact_pair(body,f,groups,raw)
        cache=compaction.old_cache(l,[receipt],raw)
        wire,digest=compaction.pointers([f],[receipt],cache)
        self.assertEqual(sha256(wire).hexdigest(),digest)
        compaction.check_locations(l,[f],wire)
        self.assertEqual(list(compaction.resolve([f],wire,cache)),[raw])
        check_vectors(raw,0,f,l)
        with self.assertRaises(AssertionError):
            compaction.pointers([f],[dict(receipt,parts=receipt['parts'][:1]*2)],cache)
        with self.assertRaises(AssertionError):
            list(compaction.resolve([dict(f,sha='wrong')],wire,cache))
        shifted=json.loads(wire)
        shifted[0][1][1][3]+=1
        with self.assertRaises(AssertionError):
            compaction.check_locations(l,[f],json.dumps(shifted))
        partial=json.loads(wire)
        partial[0][1].pop()
        with self.assertRaises(AssertionError):
            list(compaction.resolve([f],json.dumps(partial),cache))
        # Valid sizes and positions cannot guarantee that membership survived.
        swapped=json.loads(wire)
        a,b=swapped[0][1]
        a[0],b[0]=b[0],a[0]
        [wrong]=compaction.resolve([f],json.dumps(swapped),cache)
        with self.assertRaises(ValueError):check_vectors(wrong,0,f,l)

    def test_mixed_missing_and_unused_dictionary(self):
        stats=[{1:2,2:0,3:1},{1:0,2:8,3:2}]
        self.assertTrue(dc.all_encoded(stats))
        for incomplete in [None,[],stats[:1],stats[1:],stats*2,stats+[{}],
                           stats+[{1:0,2:0,3:1}],stats+[{1:1,2:8,3:3}]]:
            self.assertFalse(dc.all_encoded(incomplete))
        # Leave dictionary value 2 unused. Modify only the bit-packed IDs
        # in this short Snappy literal, keeping the page sizes unchanged.
        fields=[pa.field(n,pa.int32(),nullable=False) for n in ('cell_id','feature_id','value_count')]
        table=pa.table([pa.array(range(8),type=pa.int32())]*3,schema=pa.schema(fields))
        out=pa.BufferOutputStream()
        pq.write_table(table,out,compression='snappy',write_statistics=False)
        src=out.getvalue().to_pybytes()
        meta=pq.ParquetFile(pa.BufferReader(src)).metadata
        col=meta.row_group(0).column(1)
        page=dc.Cursor(src[col.data_page_offset:])
        h=page.read()
        start=col.data_page_offset+page.at
        codec=pa.Codec('snappy')
        body=codec.decompress(src[start:start+h[3]],h[2],asbytes=True)
        self.assertEqual(body[:2],b'\x03\x03')
        ids=[0,1,1,3,4,5,6,7]
        patch=codec.compress(body[:2]+sum(v<<(3*i) for i,v in enumerate(ids)).to_bytes(3,'little'),asbytes=True)
        self.assertEqual(len(patch),h[3])
        edited=src[:start]+patch+src[start+len(patch):]
        rows=pq.ParquetFile(pa.BufferReader(edited)).read_row_group(0)['feature_id'].to_pylist()
        self.assertEqual(rows,ids)
        chunk=edited[col.dictionary_page_offset:col.data_page_offset]
        keys=pq.ParquetFile(pa.BufferReader(dc.as_column([chunk]))).read_row_group(0)
        self.assertEqual(set(keys['feature_id'].to_pylist())-set(rows),{2})
        self.assertTrue(set(rows).issubset(keys['feature_id'].to_pylist()))

    def test_dictionary_transport(self):
        for mode in ('v1','v2','plain','mixed','zstd','different'):
            vals=[None if j%7==0 else j-900 for j in range(10000)] if mode=='mixed' else (
                [0,100,None,-40,-(1<<31),(1<<31)-1]*600)
            sink=pa.BufferOutputStream()
            table=pa.table({'cell_id':pa.array(range(len(vals)),type=pa.int32()),
                            'feature_id':pa.array(vals,type=pa.int64() if mode=='different' else pa.int32()),
                            'value_count':pa.array([5]*len(vals),type=pa.int32())})
            pq.write_table(table,sink,use_dictionary=mode!='plain',compression='zstd' if mode=='zstd' else 'snappy',
                dictionary_pagesize_limit=128 if mode=='mixed' else 1048576,
                data_page_version='2.0' if mode=='v2' else '1.0',write_batch_size=32,
                write_page_checksum=True,data_page_size=256,row_group_size=2600)
            buf=sink.getvalue().to_pybytes()
            pf=pq.ParquetFile(pa.BufferReader(buf))
            footer=buf[-pf.metadata.serialized_size-8:]
            groups=[]
            for j in range(pf.num_row_groups):
                col=pf.metadata.row_group(j).column(1)
                lo=col.dictionary_page_offset if col.has_dictionary_page else col.data_page_offset
                groups.append(Part(0,lo,lo+col.total_compressed_size,b''))
            if mode=='mixed':
                stats=dc.Cursor(footer).read()[4][0][1][1][3][13]
                self.assertTrue(any(x[1]==0 and x[2]==0 for x in stats))
            selected=dc.spans(footer,groups,len(buf))
            if mode not in ('v1','v2'):
                self.assertIsNone(selected)
                self.assertEqual(closed.projection(buf,groups,True),(buf,0,0))
                continue
            self.assertIsNone(dc.spans(footer[:-1],groups,len(buf)))
            blocks=[buf[lo:hi] for lo,hi in selected]
            column=dc.as_column(blocks)
            self.assertEqual(closed.projection(buf,groups,False),(column,len(groups),sum(map(len,blocks))))
            body,count,_=closed.projection(buf,groups,True)
            self.assertEqual(count,len(groups))
            off=0
            for chunk in blocks:
                n,raw=dc.page(chunk)
                self.assertEqual(body[off:off+8],pack('<II',n,len(raw)))
                self.assertEqual(body[off+8:off+8+len(raw)],raw)
                off+=8+len(raw)
            self.assertEqual(off,len(body))
            out=pq.ParquetFile(pa.BufferReader(column))
            for j,block in enumerate(blocks):
                got=out.read_row_group(j)['feature_id'].to_pylist()
                expect=set(pf.read_row_group(j)['feature_id'].to_pylist())-{None}
                self.assertEqual(set(got),expect)
                self.assertIn(dc.page(block)[1],bytes(column))
            last=blocks[-1]
            with self.assertRaises(dc.Unsupported):dc.page(last[:-1]+bytes([last[-1]^1]))

    def test_versions_and_skip(self):
        layout=small()
        self.assertEqual(bits('0010'),4096)
        self.assertEqual(string(17,5),'10001')
        self.assertEqual(selected(layout,'miss',31),31)
        for k in range(32):
            pick=selected(layout,'low',k)
            self.assertEqual(pick|k,31)
            self.assertEqual(pick&17,17)
            self.assertEqual(pick&k,17&k)
            self.assertGreaterEqual(files_for(pick,layout),1)
        self.assertEqual(payload(layout,17),dict(bytes=180,gets=2,files=2,groups=2))
        self.assertEqual(plan(layout,31),[(0,4,294),(1,4,194)])
        self.assertEqual(plan(layout,5),[(0,4,94),(0,204,294)])
        with self.assertRaises(AssertionError):selected(layout,'low',32)
        self.assertEqual(string(0,1),'0')
        self.assertEqual(string(31,5),'11111')
        self.assertEqual(string(1<<64,65),'0'*64+'1')
        for mask,width in [(-1,5),(32,5),(1<<65,65),(0,0),(0,-1),(True,5),(0,True),(0.0,5)]:
            with self.subTest(mask=mask,width=width),self.assertRaisesRegex(ValueError,'mask outside'):
                string(mask,width)

    def test_index_replay(self):
        # One retained file, then 81 new ones with two groups per file.
        # The highlighted group is the first new one. It may be skipped
        # for one key, read alone for another, or merged with its neighbor.
        files=[dict(first=i*2,groups=2,bytes=200,name=str(i)) for i in range(82)]
        groups=[dict(lo=4+i*100,hi=94+i*100,index_bytes=16,rows=4)
                for _ in files for i in (0,1)]
        masks=dict(low=1,new=4,broad=(1<<len(groups))-1)
        layout=dict(files=files,groups=groups,input=dict(groups_per_file=2,reference='checked'),
                    jobs=dict(bulk=dict(first=1,files=81,first_group=2)),cases=[dict(name='new',first=2)],
                    expected={k:v.to_bytes(21,'little').hex() for k,v in masks.items()})
        stream=dict(mode='stream',rows=[dict(id=i,verified=i*10**9) for i in range(1,82)],
                    uploads=[dict(done=i*10**9,bytes=i) for i in (23,49,82)],absent_before_publish=True,
                    root=dict(done=83*10**9,bytes=188),elapsed=83*10**9,
                    recovery=dict(reference='checked',root_bytes=188,rows=[dict(bytes=i) for i in (12,23,49,82)]))
        model={k:exposure.change(layout,stream,k) for k in masks}
        replay=exposure.index_guide(layout,stream,model)
        self.assertEqual(replay['focus']['keys'],2)
        self.assertEqual(replay['directory'],dict(manifest=188,reused=1,batches=166,added=154))
        a,b,c,d=replay['frames']
        self.assertEqual([(v['installed'],v['batches']) for v in (a,b,c,d)],[(0,0),(48,1),(81,2),(81,3)])
        self.assertEqual(a['plans']['low']['span'],[4,194])
        self.assertIsNone(b['plans']['low']['span'])
        self.assertEqual(b['plans']['new']['span'],[4,94])
        self.assertEqual(b['plans']['broad']['span'],[4,194])
        self.assertEqual(c['plans'],d['plans'])
        self.assertEqual(d['plans']['new']['groups'],1)
        stream['absent_before_publish']=False
        with self.assertRaises(AssertionError):exposure.index_guide(layout,stream,model)

    def test_caps(self):
        layout=small()
        layout['files'][0]['bytes']=CAP*2
        first,second=layout['groups'][:2]
        first.update(lo=4,hi=9)
        second.update(lo=9+GAP,hi=4+CAP)
        self.assertEqual(plan(layout,3),[(0,4,CAP+4)])
        second['hi']+=1
        self.assertEqual(len(plan(layout,3)),2)
        second.update(lo=10+GAP,hi=4+CAP)
        self.assertEqual(len(plan(layout,3)),2)
        second['hi']=second['lo']+CAP+1
        with self.assertRaisesRegex(ValueError,'range outside query budget'):plan(layout,3)
        self.assertEqual(cuts(1,34),[(1,17),(17,33),(33,34)])

    def test_reordered_and_incomplete(self):
        hashes=[sha256(bytes([n])).hexdigest() for n in range(2)]
        files=[dict(index_bytes=12,sha=h) for h in hashes]
        raw=pack('<I4si',8,b'ZDK1',139)
        for compressed in [True,False]:
            root=root_payload(files,hashes,compressed)
            self.assertEqual(root_ids(files,root,compressed),hashes)
            with self.assertRaises(AssertionError):root_ids(files[::-1],root,compressed)
            with self.assertRaises(AssertionError):root_ids(files,root[:-1],compressed)
            blob=encode(0,files[0],raw,compressed)
            self.assertEqual(decode(0,files[0],blob,compressed),raw)
            with self.assertRaises(AssertionError):decode(1,files[0],blob,compressed)
            with self.assertRaises(AssertionError):decode(0,files[1],blob,compressed)
        data=packet(0,2,[encode(i,f,raw,True) for i,f in enumerate(files)])
        self.assertEqual(unpack(0,2,files,data),2*raw)
        with self.assertRaises(AssertionError):unpack(0,2,files[::-1],data)
        with self.assertRaises(AssertionError):unpack(0,2,files,data[:-1])
        with self.assertRaises(AssertionError):unpack(0,2,files,data+b'.')
        parts=[(0,1,20,hashes[0]),(1,2,132,hashes[1])]
        root=make_root(2,parts)
        self.assertEqual(parse_root(root,2),parts)
        for broken in [root[:-1],make_root(1,parts[:1]),make_root(2,parts[::-1]),
                       make_root(2,parts[:1]),make_root(2,2*parts[:1])]:
            with self.assertRaises(AssertionError):parse_root(broken,2)

    def test_returned_vectors(self):
        layout=small()
        raw=pack('<I4si',8,b'ZDK1',139)
        for g in layout['groups']:g.update(sha=sha256(raw[4:]).hexdigest())
        check_vectors(raw*3,0,layout['files'][0],layout)
        with self.assertRaises(ValueError):
            check_vectors((raw*3)[:-1]+b'X',0,layout['files'][0],layout)

    def test_footer_first_middle_last(self):
        sink=pa.BufferOutputStream()
        with pq.ParquetWriter(sink,pa.schema([('a',pa.int32()),('b',pa.int32())])) as writer:
            sizes=list(range(1,20))
            for n in sizes:
                a=pa.array(range(n),type=pa.int32())
                writer.write_table(pa.table({'a':a,'b':a}))
        data=sink.getvalue().to_pybytes()
        n=pq.ParquetFile(pa.BufferReader(data)).metadata.serialized_size+8
        footer=Groups(data[-n:],sizes)
        for ids in [[0],[18],[1,3,4,17],list(range(1,17))]:
            out=pq.ParquetFile(pa.BufferReader(data[:-n]+footer.choose(ids)))
            self.assertEqual(out.metadata.num_rows,sum(sizes[i] for i in ids))
            self.assertEqual(out.read()['a'].to_pylist(),[x for i in ids for x in range(sizes[i])])
        for invalid in [[],[0,0],[5,3]]:
            with self.assertRaises(AssertionError):footer.choose(invalid)

    def test_arrivals_independent_of_service(self):
        l=small()
        spec=dict(first=3,rounds=2,rate=0,period_ms=100)
        times=(np.array([0,12,106,112])[:,None]+np.array([0,1,3,4,5]))*1_000_000
        stats=examine(l,spec,times)
        self.assertEqual((stats['seconds'],stats['peak'],stats['pending']),(.2,2,0))
        self.assertEqual([r['complete_ms'] for r in stats['rounds']],[16,16])
        times[1:]+=110_000_000
        stats=examine(l,spec,times)
        self.assertEqual([r['pending'] for r in stats['rounds']],[1,2])
        self.assertEqual(stats['drain_ms'],27)
        self.assertTrue(all(not r['in_window'] for r in stats['rounds']))
        times[2,0]=0
        with self.assertRaises(AssertionError):examine(l,spec,times)

    def test_newest_snapshot_has_its_own_deadline(self):
        self.assertEqual(bulk.exposure([0,0],[90,40,10],10),10)
        self.assertEqual(bulk.exposure([2,6],[90,40,10],10),38)
        self.assertEqual(bulk.exposure([6,12],[90,40,10],10),70)
        self.assertEqual(bulk.exposure([10,12],[90,40,10],10),90)
        with self.assertRaises(AssertionError):bulk.exposure([7,5],[90,40,10],10)
        with self.assertRaises(AssertionError):bulk.exposure([1,5],[90,40],10)

    def test_disjoint_replacements(self):
        # A single group in each mock file. A stale hit in a partition that
        # has been replaced must disappear from the current query.
        files=[dict(first=i,groups=1) for i in range(107)]
        hits=[5,27,54,81]
        l=dict(files=files,expected=dict(low=sum(1<<j for j in hits).to_bytes(14,'little').hex()))
        seen=set()
        for j in range(rolling.BATCH):
            lo=26+j%3*27
            mask=set(range(26))|set(range(lo,lo+27))
            a=rolling.ARMS[j%4]
            seen.add((a,j%3))
            if a.endswith('I'):mask={5,lo+1}|set(range(lo+13,lo+27))
            self.assertEqual(rolling.expected_files(l,j,a),sum(1<<i for i in mask))
        self.assertEqual(len(seen),12)

    @unittest.skipUnless(os.environ.get('ML_TEST_LOCAL_BINDING')=='1','optional local binding')
    def test_private_storage_contract(self):
        from storage import remote,name,check_head,send,retrieve
        from r2_private import request
        with remote(local=True) as (ep,*_):
            self.assertEqual(ep.mode,'local-test')
            for suffix in ['idx','parquet']:
                src=b'private test '+suffix.encode()
                h=sha256(src).hexdigest()
                key=name(h,suffix)
                self.assertIsNone(check_head(ep,key,h,len(src)))
                self.assertEqual(send(ep,src,suffix,h)['attempts'],[201])
                self.assertTrue(send(ep,src,suffix,h)['reused'])
                self.assertEqual(request(ep,'PUT',key,src)[0],412)
                self.assertEqual(retrieve(ep,key,h,len(src)),src)
                self.assertEqual(request(ep,'GET',key,extra={'Range':'bytes=0-1','If-Match':'"old"'})[0],412)
            self.assertEqual(request(ep,'HEAD','objects/'+h+'.parquet')[0],404)
            self.assertEqual(request(ep,'HEAD','indexes-v1/'+h+'.zdi')[0],404)
            self.assertEqual(request(ep,'GET','ready',extra={'X-Session':'invalid'})[0],403)

if __name__=='__main__':unittest.main()
