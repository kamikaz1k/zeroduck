"""A lost conditional PUT reply is ambiguous, including if the catalog has moved."""
from contextlib import ExitStack
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch
import argparse
import os
import secrets
import unittest

from pyiceberg.exceptions import CommitFailedException,CommitStateUnknownException
from common import manifest,now,write
from guest import server
from ice_catalog import NAME,OneTable,validate_snapshot
from ice_guest import guest
from ice_parts import Writer,PartitionReader,delta
from ice_store import Wire,connect,digest,dump,request
from live_roles import stats,total
from native_pipe import relay
from native_study import Comparison,Observed,caches
from test_creation import upload
from test_snapshot_race import parquet


class Pointer(unittest.TestCase):
    """Keep the real transport retry loop. Mock immutable metadata and the service."""
    def attempt(self,kind,after,*,initial=False):
        w=Wire(NS(mode='test'),'b'*16,'study')
        catalog=OneTable(w)
        old=w.root+'/metadata/old.metadata.json'
        new=w.root+'/metadata/new.metadata.json'
        table=NS(name=lambda:NAME,metadata_location=old)
        proposed=NS(metadata_location=new,metadata=NS(location=w.root))
        reads=[]
        writes=[]
        def service(ep,verb,key,body,headers):
            self.assertEqual(key,catalog.pointer)
            if verb=='GET':
                reads.append(None)
                if not writes and initial or writes and after=='absent':return 404,{},b''
                if writes and after=='unreadable':return 403,{},b''
                if writes and after=='new':loc=new
                elif writes and after=='later':loc=w.root+'/metadata/later.metadata.json'
                else:loc=old
                raw=dump({'metadata-location':loc})
                return 200,{'etag':'previous','x-storage':'test','x-size':str(len(raw)),
                            'x-source':digest(raw)},raw
            self.assertEqual(verb,'PUT')
            self.assertEqual(headers.get('If-Match'),None if initial else 'previous')
            self.assertEqual(body,dump({'metadata-location':new}))
            writes.append(None)
            if kind=='conflict' or len(writes)>1:return 412,{},b''
            if kind=='timeout':raise TimeoutError('reply lost after transmission')
            if kind=='busy':return 503,{},b''
            return 201,{'etag':'current','x-storage':'test','x-size':str(len(body)),
                        'x-source':digest(body) if kind=='confirmed' else '0'*64},b''
        # The ACK is measured from this attempted commit only.
        catalog.commit_ns=123
        with patch('ice_store.request',service),patch('ice_store.sleep'), \
                patch.object(catalog,'open',return_value=NS(metadata='prior')), \
                patch.object(catalog,'_update_and_stage_table',return_value=proposed), \
                patch.object(catalog,'_write_metadata'),patch('ice_catalog.CommitTableResponse',NS):
            if kind=='conflict' or after!='new':
                expected=CommitFailedException if kind=='conflict' else CommitStateUnknownException
                with self.assertRaises(expected):catalog.commit_table(table,(),())
                self.assertIsNone(catalog.commit_ns)
            else:
                response=catalog.commit_table(table,(),())
                self.assertEqual(response.metadata_location,new)
                self.assertGreater(catalog.commit_ns,123)
        self.assertEqual(len(writes),1)
        self.assertEqual(len(reads),1 if kind in ('confirmed','conflict') else 2)

    def test_conditional_outcomes(self):
        for initial in (False,True):
            for kind in ('confirmed','conflict','timeout','busy','bad_ack'):
                for after in (('new',) if kind in ('confirmed','conflict') else
                              ('new','old','later','absent','unreadable')):
                    with self.subTest(initial=initial,kind=kind,after=after):
                        self.attempt(kind,after,initial=initial)

def live(w):
    """Hide a success, a superseded success and a conflict inside the transport."""
    other=Wire(w.ep,w.run,w.base.split('/')[2])
    reader=Observed(w)
    test=unittest.TestCase()
    bodies=[[(1,7,11),(2,3,5)],[(3,7,19),(4,9,3)],[(5,7,50),(6,9,4)],[(7,99,6),(8,9,4)],
            [(9,7,2),(10,99,8)],[(11,7,10000),(12,99,10000)]]
    doc=dict(at=now(),storage=w.ep.mode,queries=[],decisions=[],
             scope="Three conditional writes with responses hidden before the retry loop")
    paths=[upload(w,parquet(rows)) for rows in bodies]
    catalog=OneTable(w)
    t=catalog.register(paths[:1])
    first=t.current_snapshot()
    with ExitStack() as stack:
        enter=stack.enter_context
        wr=Writer(w,enter(guest('build')),enter(guest('post')),packed=True,with_lists=True)
        wr(t,first)
        cache=caches(stack)
        def opened(table,s):
            return [PartitionReader.open(reader,table,s,c,packed=True) for c in cache]
        original=opened(t,first)
        for race,attempted in [('alone',1),('after',2),('before',5)]:
            if race=='before':t=OneTable(w).load_table()
            journal=[]
            inside=False
            def compete():
                nonlocal inside
                inside=True
                try:
                    rival=OneTable(other).load_table()
                    base=3 if race=='after' else 4
                    test.assertEqual(rival.current_snapshot().sequence_number,base)
                    rival.add_files([paths[base]])
                finally:inside=False
            def intercept(ep,verb,path,content,extra):
                if inside or path!=catalog.pointer:return request(ep,verb,path,content,extra)
                if verb=='PUT' and race=='before':compete()
                reply=request(ep,verb,path,content,extra)
                if verb=='GET' and journal:
                    journal.append(['GET',reply[0]])
                if verb=='PUT':
                    journal.append(['PUT',reply[0]])
                    test.assertEqual(reply[0],412 if race=='before' else 201)
                    if race=='after':compete()
                    raise TimeoutError('injected lost pointer response')
                return reply

            with patch('ice_store.request',intercept):
                try:
                    t.add_files([paths[attempted]])
                    decision='confirmed'
                except CommitStateUnknownException:
                    decision='unknown'
            test.assertEqual(journal,[['PUT',412 if race=='before' else 201],['GET',200]])
            test.assertEqual(decision,'confirmed' if race=='alone' else 'unknown')
            test.assertEqual(t.current_snapshot().sequence_number,4 if race=='before' else 2)
            test.assertEqual(t.catalog.commit_ns is None,race!='alone')
            doc['decisions'].append(dict(rival=race,decision=decision,attempts=journal,
                                         acknowledged=bool(t.catalog.commit_ns)))
        # Reconcile from the catalog. Never issue a second append.
        t=OneTable(reader).load_table()
        snaps=sorted(t.metadata.snapshots,key=lambda s:s.sequence_number)
        test.assertEqual([s.sequence_number for s in snaps],[1,2,3,4,5])
        head=t.current_snapshot()
        test.assertEqual(head,snaps[-1])
        files=validate_snapshot(t)
        test.assertEqual(set(files),set(paths[:5]))
        test.assertNotIn(paths[5],files)
        plus,minus,hops=delta(t,first,head)
        test.assertEqual((set(plus),set(minus),hops),(set(paths[1:5]),set(),4))
        db=enter(server(manifest()))
        control=Comparison(reader,t,db,enter(relay()))
        def verify(views,s,phase):
            version=s.sequence_number
            inventory={p:files[p] for p in paths[:version]}
            for k in (7,99):
                values=[v for rows in bodies[:version] for _,i,v in rows if i==k]
                case=dict(name='ambiguous',key=k,count=len(values),total=sum(values))
                q=control.compare(views,s,inventory,case,'ambiguous',phase,'sin')
                expected=len(values) if phase!='lag' else version-int(k==99)
                test.assertEqual(q['paths']['ZeroDuck native']['groups'],expected)
                doc['queries'].append(q)
        for s in snaps[1:]:verify(original,s,'lag')
        publication=wr(t,head)
        test.assertEqual(publication['hops'],4)
        ready=opened(t,head)
        verify(ready,head,'published')
        verify(ready,head,'warm')
        verify(original,first,'old')
        doc.update(hops=hops,committed_files=len(files),
                   traffic=dict(first=total(stats(w)),other=total(stats(other)),
                                reader=total({'all':reader.all})))
    doc['finished']=now()
    return doc


@unittest.skipUnless(os.getenv('ML_TEST_LOCAL_BINDING')=='1','requires local R2 and offline guest')
class LostReply(unittest.TestCase):
    def test_read_before_retry(self):
        with connect(secrets.token_hex(8),local=True) as (w,_):live(w)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--save',type=Path,required=True)
    p.add_argument('--r2',action='store_true')
    a=p.parse_args()
    if a.save.exists():raise FileExistsError(a.save)
    with connect(secrets.token_hex(8),local=not a.r2) as (w,_):receipt=live(w)
    write(a.save,receipt)
    print('Three hidden replies, four hops,',len(receipt['queries']),'SQL comparisons')
