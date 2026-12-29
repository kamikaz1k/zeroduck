"""Offline invariants for the published R2 measurements and private replay."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import os
import tempfile
import unittest

from live import RESULTS, read
from remote_audit import summarize, compare_preflight, same_ranges
from remote_data import Case, movie_clocks, movie_pin, Source, Part
from remote_guest import route
from remote_impact import audit

CONTROLS=RESULTS/'remote-controls'

class RemoteTests(unittest.TestCase):
    def test_missing_versions_cannot_be_dropped(self):
        for hit in range(16):
            case=Case('test',1,'',tuple(range(4)),hit,{})
            for known in range(16):
                expected=hit | (15^known)
                def reply(_):return 'mask',str(expected),'1'
                self.assertEqual(route(reply,case,known)[0],expected or 15)
                if expected!=hit:
                    with self.assertRaises(AssertionError):
                        route(lambda _:('mask',str(hit),'1'),case,known)

    def test_observations_must_stay_paired(self):
        original=read(RESULTS/'remote/01-orders.json',{})
        self.assertEqual(summarize(original),original['summary'])
        for field,change in [('route','local'),('dataset','movie'),('queries',7)]:
            with self.subTest(field=field),self.assertRaises(AssertionError):
                summarize({**original,field:change})
        for field,change in [('bytes',1),('retry',1),('sql_ns',0),('uncovered',10),('step',0)]:
            data=deepcopy(original)
            row=next(r for r in data['runs'] if r['lag']=='1')
            row[field]=change
            with self.subTest(field=field),self.assertRaises(AssertionError):
                summarize(data)
        with self.assertRaises(AssertionError):
            summarize({**original,'runs':original['runs'][:-1]})

    def test_stream_coverage_and_origin(self):
        for rate in (100,500):
            local=read(CONTROLS/f'movie-observed-{rate}.json',{})
            self.assertEqual(summarize(local),local['summary'])
            with self.assertRaises(AssertionError):
                summarize({**local,'route':'r2'})
            local['pins'][0]['covered']['repeat']+=1
            with self.assertRaises(AssertionError):summarize(local)
            clocks=movie_clocks(rate,True)
            pins=[movie_pin(i,rate,clocks) for i in range(20)]
            self.assertEqual({p['at_ns']//6_000_000_000 for p in pins},set(range(20)))
            for pin in pins:
                for label,ack in clocks.items():
                    count=pin['covered'][label]
                    if count:self.assertLessEqual(ack[count-1],pin['at_ns'])
                    if count<len(ack):self.assertGreater(ack[count],pin['at_ns'])
                for lag in (0,10,100,1000):
                    self.assertEqual(pin['covered'][str(lag)],max(0,pin['revision']-rate*lag//1000))

    def test_update_cost_is_bounded(self):
        data=audit()
        for mix in data.values():
            for sample in mix['exposure']:
                edges=sample['checkpoints']
                for name in ('pending','extra_bytes','extra_gets'):
                    series=[edges[k][name] for k in sorted(edges,key=int)]
                    self.assertEqual(series,sorted(series,reverse=True))
                    self.assertEqual(series[-1],0)
                self.assertAlmostEqual(edges['0']['extra_bytes']+mix['fresh']['bytes'],12871747,places=2)
                self.assertAlmostEqual(edges['0']['extra_gets']+mix['fresh']['gets'],16,places=4)

    def test_range_retry_and_wrong_version(self):
        from types import SimpleNamespace
        from unittest.mock import Mock,patch
        from remote_store import Transport
        obj=Source(Path('unused'),'fixture',9,'',b'',[])
        client=SimpleNamespace(etags={'fixture':'"bound"'},headers={})
        def resp(status,body,etag='"bound"'):
            h={'ETag':etag,'Content-Range':'bytes 1-3/9','Content-Length':'3','X-Storage':'R2'}
            return SimpleNamespace(status=status,read=lambda:body,getheader=h.get)
        # A bounded transport retry may recover a failed GET. The received
        # error body must count, and a stale version must stop immediately.
        store=Transport([obj],'r2',1,client)
        try:
            chunk=Part(0,1,4,b'')
            conn=Mock()
            store.conn.c=conn
            conn.getresponse.side_effect=[resp(503,b'busy'),resp(206,b'abc')]
            with patch('remote_store.sleep'):
                self.assertEqual(store.get(chunk),(b'abc','R2',1,4))
            conn.getresponse.side_effect=[resp(206,b'abc','"wrong"')]
            with self.assertRaises(ValueError):store.get(chunk)
            self.assertEqual(conn.getresponse.call_count,3)
        finally:store.pool.shutdown()

    def test_private_matches_frozen_cases(self):
        for rate in (100,500):
            path=RESULTS/f'remote/private-{rate}.json'
            if not path.exists():continue
            d=read(path,{})
            local=read(CONTROLS/f'movie-observed-{rate}.json',{})
            self.assertEqual(summarize(d),d['summary'])
            compare_preflight(d,local)
            self.assertGreater(same_ranges(d)['n'],0)
            d['runs'][0]['bytes']+=1
            with self.assertRaises(AssertionError):compare_preflight(d,local)

    def test_matched_compaction_layouts(self):
        from remote_window import OBSERVATIONS,audit as verify
        if not OBSERVATIONS.is_file():self.skipTest('no private layout measurements yet')
        d=read(OBSERVATIONS,{})
        self.assertEqual(verify(d),d['summary'])
        d['panels']['append'][0]['mask']='0'
        with self.assertRaises(AssertionError):verify(d)

    def test_writer_and_backfill_clocks(self):
        from remote_burst import RECORD,audit as verify
        if not RECORD.is_file():self.skipTest('no private refresh measurements yet')
        d=read(RECORD,{})
        self.assertEqual(verify(d),d['summary'])
        d['trials'][0]['entries'][2]['start']=1
        with self.assertRaises(AssertionError):verify(d)

    def test_private_native_uses_same_selections(self):
        from remote_native import PATH,summarize as verify
        from remote_window import OBSERVATIONS
        if not PATH.is_file():self.skipTest('no private httpfs control yet')
        d=read(PATH,{})
        ref=read(OBSERVATIONS,{})
        self.assertEqual(verify(d,ref),d['summary'])
        d['rows'][1]['mask']='0'
        with self.assertRaises(AssertionError):verify(d,ref)

    def test_extra_traffic_during_catch_up(self):
        from statistics import mean
        from remote_burst import RECORD,exposure
        from remote_window import OBSERVATIONS
        if not (RECORD.is_file() and OBSERVATIONS.is_file()):self.skipTest('missing burst controls')
        d,ref=read(RECORD,{}),read(OBSERVATIONS,{})
        results=exposure(d,ref)
        masks=[int(r['mask'],16) for r in ref['panels']['append']
               if r['arm']=='ZI' and r['lag']=='0']
        for item in results['rows']:
            trials=[t for t in d['trials'] if (t['rate'],t['workers'])==(item['rate'],item['workers'])]
            for field in ('bytes','gets'):
                loads=ref['spans'][:64] if field=='bytes' else [1]*64
                def cost(t,hit,after):
                    end=64*10**9//t['rate']
                    return sum(loads[j] * after(r['done']-end)
                               for j,r in enumerate(t['entries']) if not hit>>j&1)
                def expected(after):return mean(cost(t,hit,after) for t in trials for hit in masks)
                for k,val in item['extra'].items():
                    want=expected(lambda n:n>int(k)*10**6)
                    self.assertAlmostEqual(val[field],want,delta=.0006)
                got=item['per_qps'][field]
                self.assertAlmostEqual(got,expected(lambda n:max(0,n))/10**9,delta=.0006)

    def test_segment_rejects_mixed_sources_and_wrong_versions(self):
        from types import SimpleNamespace
        from remote_publish import segment,decode,SIZE
        obj=SimpleNamespace(sha='af'*32)
        raw=b'ZDK1'+SIZE.pack(24)
        epoch=b'x'*32
        encoded=segment(epoch,0,[(obj,raw)])
        def unpack(data):return decode(data,epoch,0,1,[obj],[sha256(raw).hexdigest()])
        self.assertEqual(unpack(encoded),SIZE.pack(len(raw))+raw)
        for i in (0,4,36,40,44,76,len(encoded)-1):
            corrupted=bytearray(encoded)
            corrupted[i]^=1
            with self.subTest(position=i),self.assertRaises(AssertionError):unpack(corrupted)
        with self.assertRaises(AssertionError):unpack(encoded+b'extra')
        with self.assertRaises(AssertionError):unpack(encoded[:-1])

    def test_persisted_acknowledgements(self):
        from remote_publish import PATH,known,capacity,audit as verify
        if not PATH.exists():self.skipTest('no index publication data yet')
        d=read(PATH,{})
        self.assertEqual(verify(d),d['summary'])
        for row in capacity(d):
            self.assertAlmostEqual(row['slots']*row['files_per_s'],4*row['rate'],delta=6)
        # Completion order is independent of arrival order.
        trial={'rate':100,'width':16,'segments':[{'done':n*10**6} for n in (670,300,520,700)]}
        self.assertEqual(known(trial,False),0xffffffff0000)
        broken=deepcopy(d)
        broken['trials'][0]['root']['start']=0
        with self.assertRaises(AssertionError):verify(broken)
        d['trials'][-1]['restored']['bytes']-=1
        with self.assertRaises(AssertionError):verify(d)

    def test_replay_of_acknowledged_coverage(self):
        from remote_boundary import PATH,WRITES,OBSERVATIONS,audit as verify
        if not PATH.is_file():self.skipTest('no publication replay yet')
        data,writes,ref=[read(p,{}) for p in (PATH,WRITES,OBSERVATIONS)]
        self.assertEqual(verify(data,writes,ref),data['summary'])
        next(r for r in data['runs'] if r['lag']!='scan')['mask']='0'
        with self.assertRaises(AssertionError):verify(data,writes,ref)

    def test_population_checks_independent_byte_counts(self):
        from remote_population import PATH,aggregate
        if not PATH.is_file():self.skipTest('no movie distributions yet')
        d=read(PATH,{})
        result=aggregate(d['counts'])
        self.assertEqual(d['model'],result)
        for rate,group in result.items():
            self.assertEqual(group['pins'],20)
            for mix in group['mixes'].values():
                for field in ('gets','bytes'):
                    v=[mix[l][field] for l in ('0','10','100','1000','scan')]
                    self.assertEqual(v,sorted(v))
        d['counts']['100'][0]['files'][0]['bytes']+=1
        with self.assertRaises(AssertionError):aggregate(d['counts'])

    @unittest.skipUnless(os.environ.get('ML_TEST_LOCAL_BINDING')=='1','optional local Wrangler simulation')
    def test_local_binding(self):
        from r2_private import bridge,admit,request
        payload=b'private range fixture'
        digest=sha256(payload).hexdigest()
        with tempfile.TemporaryDirectory() as tmp,bridge('zeroduck-local-test',local=True) as (client,*_):
            self.assertEqual(client.mode,'local-test')
            obj=Source(Path(tmp)/'test',f'objects/{digest}.parquet',len(payload),digest,b'',[])
            obj.path.write_bytes(payload)
            self.assertEqual(request(client,'GET','ready',extra={'X-Session':'invalid'})[0],403)
            self.assertEqual(request(client,'HEAD','census-v1/'+digest+'.parquet')[0],404)
            self.assertEqual(request(client,'HEAD','census-v1/'+digest+'.idx')[0],404)
            key,etag,wrote=admit(client,obj)
            self.assertEqual(wrote,len(payload))
            self.assertEqual(admit(client,obj),(key,etag,0))
            headers={'Range':'bytes=8-12','If-Match':etag}
            status,h,body=request(client,'GET',key,extra=headers)
            self.assertEqual((status,h['x-storage'],body),(206,'local-test',payload[8:13]))
            self.assertEqual(request(client,'GET',key,extra={**headers,'If-Match':'"other"'})[0],412)
            self.assertEqual(request(client,'PUT',key,content=b'unrelated')[0],422)
            self.assertEqual(request(client,'PUT',key,content=payload)[0],412)

if __name__=='__main__':unittest.main()
