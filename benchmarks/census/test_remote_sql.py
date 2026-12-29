"""Real guest SQL with projections and post-commit selection. Old planner is disabled."""
from contextlib import ExitStack
from unittest.mock import patch
import os,secrets,unittest

from common import manifest
from guest import server
from ice_catalog import OneTable,replace,validate_snapshot
from ice_guest import guest,page_session
from ice_parts import Writer,DirectoryCache,PartitionReader,key_for
from ice_limits import Budget,CapacityError
from ice_sql import selective
from ice_store import connect
from native_io import Rejected
from native_reader import native,Schedule,unindexed,open_pinned,Prepared
from native_pipe import relay
from test_creation import upload,table_bytes


def stmt(key,projection='count(*),sum(value_count)'):
    return f'SELECT {projection} FROM t WHERE feature_id = {key}'


def check(view,t,s,query,**kw):
    with ExitStack() as stack:
        for name in ['ice_parts.PartitionReader.lookup','ice_parts.Pending.lookup','ice_cache.PageProbe._resolve',
                     'ice_sql.mask','ice_sql.plan','ice_sql.prepare','ice_sql.query','planning.plan']:
            stack.enter_context(patch(name,side_effect=AssertionError('used reference planner: '+name)))
        return native(view,t,s,query,**kw)


@unittest.skipUnless(os.getenv('ML_TEST_LOCAL_BINDING')=='1','needs Apple VM and local binding')
class Query(unittest.TestCase):
    def test_queries(self):
        with connect(secrets.token_hex(8),local=True) as (w,_),guest('build') as engine, \
                guest('post') as folder,page_session() as proc,server(manifest()) as db:
            keys=[[-1,7,7,None,-2147483648,7],[1,7,2,7,2147483647,7],[7,11,7,11]]
            paths=[upload(w,table_bytes(row,group=2)) for row in keys]
            t=OneTable(w).register(paths)
            a=t.current_snapshot()
            files=validate_snapshot(t)
            wr=Writer(w,engine,folder,packed=True)
            cache=DirectoryCache.for_guest(proc,adaptive=True)
            self.assertIsNone(open_pinned(w,t,a,cache))
            with relay() as pipe:
                out,_=unindexed(w,t,a,stmt(7),pipe=pipe)
                self.assertEqual((out['answer'],out['groups'],out['index_gets']),('8,8',8,0))
                out,_=unindexed(w,t,a,stmt(42),pipe=pipe)
                self.assertEqual((out['answer'],out['groups']),('0,NULL',8))
            wr(t,a)
            view=PartitionReader.open(w,t,a,cache,packed=True)
            def compare(h,s,data,k,**kw):
                count=sum(row.count(k) for row in data)
                case=dict(name='oracle',key=k,total=count,count=count)
                out,plan=check(h,t,s,stmt(k),**kw)
                self.assertEqual(out['answer'],f'{count},{count if count else "NULL"}')
                ref=h.follow(t,s).lookup(k)
                self.assertEqual(ref.masks,plan.masks)
                indexed=ref.query(w,db,s,case)
                scan=selective(w,db,s,validate_snapshot(t),case,{},'scan')
                self.assertEqual(out['data_bytes'],indexed['volume'])
                self.assertEqual(out['data_gets'],indexed['gets'])
                self.assertLessEqual(out['data_bytes'],scan['volume'])
                return out
            try:
                for k in (7,-1,2147483647,42,11,-2147483648):
                    compare(view,a,keys,k)
                with relay() as pipe:
                    for key in (7,42,-1,7):
                        out,plan=check(view,t,a,stmt(key),pipe=pipe)
                        count=sum(row.count(key) for row in keys)
                        self.assertEqual(out['answer'],f'{count},{count if count else "NULL"}')
                expected=str(sum(row.count(7) for row in keys))
                self.assertEqual(check(view,t,a,stmt(7,'sum(value_count)'))[0]['answer'],expected)
                self.assertEqual(check(view,t,a,stmt(7,'count(*)'))[0]['answer'],expected)
                self.assertEqual(check(view,t,a,stmt(7))[0]['index_gets'],0)
                for bad in [stmt(7)+' OR cell_id = 3',stmt(7).replace('feature_id','cell_id')]:
                    with self.assertRaises(Rejected):check(view,t,a,bad)
                new=[7,44,7,77]
                path=upload(w,table_bytes(new,group=2))
                t.add_files([path])
                b=t.current_snapshot()
                self.assertEqual(open_pinned(w,t,b,cache).s,a)
                self.assertIsNone(open_pinned(w,t,b,cache,lookback=1))
                keys.append(new)
                with relay() as pipe:
                    stmt7=Prepared(view,t,a,stmt(7),pipe)
                    w.data.clear()
                    self.assertEqual(stmt7.run(view,t,a,stmt(7))['answer'],'8,8')
                    self.assertEqual(set(w.stats()),{'query'})
                    w.data.clear()
                    with self.assertRaises(Rejected):stmt7.run(view,t,b,stmt(7))
                    with self.assertRaises(Rejected):stmt7.run(view,t,a,stmt(44))
                    with self.assertRaises(Rejected):Prepared(view,t,b,stmt(7),pipe)
                    self.assertEqual(w.stats(),{})
                    miss=Prepared(view,t,a,stmt(44),pipe)
                    self.assertEqual(miss.run(view,t,a,stmt(44))['answer'],'0,NULL')
                    with self.assertRaises(Rejected):miss.run(view,t,b,stmt(44))
                    with self.assertRaises(Rejected):stmt7.run(view,t,a,stmt(7))
                fast=compare(view,b,keys,44)
                self.assertTrue(fast['lag'])
                waits=[]
                opts=Schedule(predicted_ms=1,allowance_ms=10000,bytes_per_ms=1)
                missed=compare(view,b,keys,44,schedule=opts,waiter=waits.append)
                self.assertTrue(missed['lag'])
                self.assertEqual(waits,[0.001])
                # During a wait a stale response could still have a valid
                # digest. An old empty result must never count for version B.
                old_root=w.read(key_for(w,a,32,True),'part_root')
                read=w.read
                def stale(path,kind='metadata'):
                    if kind=='part_root' and path==key_for(w,b,32,True):return old_root
                    return read(path,kind)
                w.data.clear()
                with patch.object(w,'read',side_effect=stale),self.assertRaises((ValueError,Rejected)):
                    check(view,t,b,stmt(44),schedule=opts,waiter=lambda _:True)
                self.assertFalse(w.stats().get('query'))
                # At the exact byte limit the fallback must still work. One
                # byte less must fail before a payload GET, even on a timeout.
                for short in (0,1):
                    limit=fast['data_bytes']-short
                    with page_session() as other:
                        guarded=DirectoryCache.for_guest(other,Budget(data=limit),adaptive=True)
                        try:
                            pin=PartitionReader.open(w,t,a,guarded,packed=True)
                            w.data.clear()
                            alarms=[]
                            def run():
                                return check(pin,t,b,stmt(44),schedule=opts,waiter=alarms.append)
                            if short:
                                with self.assertRaises((CapacityError,Rejected)):run()
                                self.assertFalse(w.stats().get('query'))
                            else:
                                exact,_=run()
                                self.assertEqual((exact['answer'],exact['data_bytes']),('1,1',limit))
                            self.assertEqual(alarms,[0.001])
                        finally:guarded.pages.close()
                # A hit in every old group cannot benefit from waiting.
                waits.clear()
                self.assertTrue(compare(view,b,keys,7,schedule=opts,waiter=waits.append)['lag'])
                self.assertFalse(waits)
                def on_notice(_):wr(t,b)
                done,_=check(view,t,b,stmt(44),schedule=opts,waiter=on_notice)
                self.assertFalse(done['lag'])
                self.assertEqual((done['groups'],done['answer']),(1,'1,1'))
                vb=PartitionReader.open(w,t,b,cache,packed=True)
                before=validate_snapshot(t)
                merged=upload(w,table_bytes(keys[1]+keys[3],plain=True,group=4))
                c=replace(t,[before[paths[1]],before[path]],[merged])
                for k in (1,44,800):compare(vb,c,keys,k)
                wr(t,c)
                vc=PartitionReader.open(w,t,c,cache,packed=True)
                for k in (1,44,800):compare(vc,c,keys,k)
                self.assertEqual(check(view,t,a,stmt(44))[0]['answer'],'0,NULL')
            finally:cache.pages.close()


if __name__=='__main__':unittest.main()
