"""Two legitimate compactions of one parent compete at the catalog pointer.

Both draft indexes are internally valid. Only one describes the table that
was committed. The losing draft arrives first and its file has the same rows
but reversed physical order, so applying its mask to the winner loses a hit.
"""

from concurrent.futures import ThreadPoolExecutor,Future
from contextlib import ExitStack
from pathlib import Path
from threading import Barrier
import argparse
import os
import secrets
import unittest

from pyiceberg.exceptions import CommitFailedException,ValidationException
from common import manifest,now,write
from guest import server
from ice_catalog import OneTable,replace,validate_snapshot
from ice_guest import guest
from ice_handoff import DraftBuilder,fetch_draft,publish,receive
from ice_parts import Writer,PartitionReader,key_for,delta
from ice_stage import Capture
from ice_store import Conflict,Wire,connect
from live_roles import stats,total
from native_pipe import relay
from native_study import Comparison,Observed,caches
from test_creation import upload
from test_snapshot_race import parquet


class UnknownCommit(OSError):
    """Injected after the real store accepted or refused the conditional PUT."""


class Contestant(Wire):
    def __init__(self,w,gate,drop_replies):
        super().__init__(w.ep,w.run,w.base.split('/')[2])
        self.gate=gate
        self.drop_replies=drop_replies
        self.condition=None
        self.conflict=False

    def put(self,path,body,kind,previous=None,identical=False):
        if kind=='catalog':
            if not previous or self.condition:raise ValueError('expected one conditional update')
            self.condition=previous
            self.gate.wait(90)
            try:ack=super().put(path,body,kind,previous,identical)
            except Conflict:
                self.conflict=True
                if not self.drop_replies:raise
            if self.drop_replies:raise UnknownCommit('conditional write result unknown')
            return ack
        return super().put(path,body,kind,previous,identical)


def study(w,*,drop_replies=True):
    check=unittest.TestCase()
    rows=[(1,7,11),(2,7,19),(3,6,31),(4,6,2),(5,8,5),(6,8,7),(7,42,9),(8,42,15)]
    versions=[rows,rows[::-1]]
    doc=dict(at=now(),storage=w.ep.mode,queries=[],scope='Two competing Iceberg rewrites, same eight rows in reverse order. The losing draft is delivered to the publisher.')
    with ExitStack() as stack:
        enter=stack.enter_context
        engine,folder=enter(guest('build')),enter(guest('post'))
        base=OneTable(w).register([upload(w,parquet(part)) for part in (rows[:4],rows[4:])])
        original=base.current_snapshot()
        old=validate_snapshot(base)
        writer=Writer(w,engine,folder,packed=True,with_lists=True)
        writer(base,original)
        reader=Observed(w)
        cache=caches(stack)
        def opened(t,s):
            return [PartitionReader.open(reader,t,s,c,packed=True) for c in cache]
        held=opened(base,original)

        gate=Barrier(2)
        sides=[Contestant(w,gate,drop_replies) for _ in versions]
        def attempt(pair):
            io,data=pair
            try:
                t=OneTable(io).load_table()
                check.assertEqual(t.current_snapshot(),original)
                raw=parquet(data,canonical=True)
                path=upload(io,raw)
                with guest('build') as eng,guest('post') as fold,Capture(eng) as cap:
                    cap.add(path,raw)
                    wr=Writer(io,eng,fold,packed=True,with_lists=True)
                    wr.restore(t,original)
                    draft=DraftBuilder(wr,t,old,cap)
                    offered=[]
                    def stage(s,outputs):
                        offered.append(s)
                        draft(s,outputs)
                        check.assertEqual(draft.metrics['staged_files'],1)
                        with check.assertRaises(FileNotFoundError):
                            io.read(key_for(io,s,32,True),'part_root')
                    try:
                        replace(t,list(old.values()),[path],before_commit=stage)
                        reply='committed'
                    except CommitFailedException:
                        check.assertTrue(io.conflict)
                        reply='conflict'
                    except ValidationException as exc:
                        # PyIceberg 0.12 may try to rebase after a definite
                        # 412. These exact two inputs must have been retired
                        # by the winner. An unrelated validation error fails.
                        if (not io.conflict or drop_replies or
                                not str(exc).startswith('Data files were concurrently deleted:') or
                                any(p not in str(exc) for p in old)):
                            raise
                        reply='conflict'
                    except UnknownCommit:
                        reply='unknown'
                    check.assertEqual(len(offered),1)
                    return reply,offered[0],path,draft.ref
            except BaseException:
                gate.abort()
                raise
        with ThreadPoolExecutor(2) as pool:
            results=list(pool.map(attempt,zip(sides,versions)))
        check.assertTrue(sides[0].condition)
        check.assertEqual(sides[0].condition,sides[1].condition)
        # Resolve the race from a fresh catalog read, even if neither
        # producer can tell what happened to its conditional write.
        current=OneTable(w).load_table()
        head=current.current_snapshot()
        visible=[i for i,r in enumerate(results) if r[1]==head]
        check.assertEqual(len(visible),1)
        winner=visible[0]
        check.assertFalse(sides[winner].conflict)
        check.assertTrue(sides[1-winner].conflict)
        doc['replies']=[r[0] for r in results]
        check.assertEqual(doc['replies'] if drop_replies else
                          [doc['replies'][winner],doc['replies'][1-winner]],
                          ['unknown','unknown'] if drop_replies else ['committed','conflict'])
        _,target,path,good=results[winner]
        _,stale,other,bad=results[1-winner]
        check.assertEqual(target.sequence_number,stale.sequence_number)
        check.assertNotEqual(stale.snapshot_id,target.snapshot_id)
        check.assertNotEqual(bad,good)
        check.assertEqual(target,head)
        check.assertIsNone(current.snapshot_by_id(stale.snapshot_id))
        live=validate_snapshot(current)
        check.assertEqual(set(live),{path})
        check.assertNotIn(other,live)
        added,removed,hops=delta(current,original,head)
        check.assertEqual((set(added),set(removed),hops),({path},set(old),1))

        # A real losing object, including its genuine digest, is delivered.
        pending=Future()
        pending.set_result(fetch_draft(writer,bad))
        with check.assertRaises(ValueError):publish(writer,current,stale,bad)
        with check.assertRaisesRegex(ValueError,'commit did not match draft'):
            receive(writer,current,head,added,removed,bad,pending=pending)
        accepted=receive(writer,current,head,added,removed,good)
        check.assertEqual(accepted['identity']['sequence'],head.sequence_number)
        check.assertEqual(writer.base,original)
        for snapshot in (head,stale):
            with check.assertRaises(FileNotFoundError):
                w.read(key_for(w,snapshot,32,True),'part_root')

        db=enter(server(manifest()))
        pipe=enter(relay())
        comparison=Comparison(reader,current,db,pipe)
        def verify(views,s,files,phase):
            for k in (7,42,99):
                values=[v for _,i,v in rows if i==k]
                case=dict(key=k,count=len(values),total=sum(values),name='race')
                q=comparison.compare(views,s,files,case,'race',phase,'sin')
                doc['queries'].append(q)
                counts=q['paths']['ZeroDuck native']
                check.assertEqual(counts['groups'],4 if phase=='waiting' else int(bool(values)))
        verify(held,head,live,'waiting')
        start=w.stats().get('dictionary',{}).get('GET',0)
        result=publish(writer,current,head,bad,pending=pending)
        reread=w.stats()['dictionary']['GET']-start
        check.assertFalse(result['staged'])
        check.assertEqual((result['rebuilt_files'],writer.base),(1,head))
        check.assertGreaterEqual(reread,4)
        with check.assertRaises(FileNotFoundError):
            w.read(key_for(w,stale,32,True),'part_root')
        ready=opened(current,head)
        verify(ready,head,live,'published')
        verify(held,original,old,'old')
        verify(ready,head,live,'warm')
        masks=[1,8]
        check.assertEqual(ready[0].lookup(7).masks,{path:masks[winner]})
        check.assertEqual(ready[0].lookup(42).masks,{path:masks[1-winner]})
        doc.update(winner=winner,mask=masks[winner],losing_mask=masks[1-winner],
                   attempts=[stats(s)['catalog'] for s in sides],same_parent=True,
                   winner_visible=True,loser_visible=False,staged=result['staged'],
                   rebuilt=result['rebuilt_files'],dictionary_gets=reread,
                   traffic=dict(catalog_and_index=total(stats(w)),
                                contestants=[total(stats(io)) for io in sides],
                                reader=total({'all':reader.all})))
    doc['finished']=now()
    return doc


@unittest.skipUnless(os.getenv('ML_TEST_LOCAL_BINDING')=='1','needs the test binding and guest')
class Producers(unittest.TestCase):
    def test_only_a_committed_draft_can_skip(self):
        with connect(secrets.token_hex(8),local=True) as (w,_):study(w)
    def test_catalog_wins_with_normal_acknowledgements(self):
        with connect(secrets.token_hex(8),local=True) as (w,_):study(w,drop_replies=False)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--save',type=Path,required=True)
    p.add_argument('--r2',action='store_true')
    a=p.parse_args()
    if a.save.exists():raise FileExistsError(a.save)
    with connect(secrets.token_hex(8),local=not a.r2) as (w,_):report=study(w)
    write(a.save,report)
    print('One committed root, losing draft refused,',len(report['queries']),'SQL comparisons')
