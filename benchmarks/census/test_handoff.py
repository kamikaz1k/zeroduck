"""The only positive publication authority is the committed snapshot."""
from concurrent.futures import Future
from dataclasses import replace as amend
import os,secrets,unittest
from unittest.mock import patch
from ice_guest import guest,page_session
from ice_store import connect,dump,digest
from ice_stage import Capture
from ice_parts import Writer,DirectoryCache,PartitionReader,key_for,delta
from ice_catalog import OneTable,replace,validate_snapshot
from ice_handoff import DraftBuilder,by_path,publish,receive,fetch_draft
from test_creation import table_bytes,upload


@unittest.skipUnless(os.getenv('ML_TEST_LOCAL_BINDING')=='1','needs local R2 binding and Apple guest')
class Handoff(unittest.TestCase):
    def run_case(self,problem,with_lists=False):
        with connect(secrets.token_hex(8),local=True) as (w,_),guest('build') as engine, \
                guest('post') as folder,page_session() as proc,Capture(engine) as cap:
            old=[upload(w,table_bytes([i]*3)) for i in range(5)]
            t=OneTable(w).register(old)
            a=t.current_snapshot()
            wr=Writer(w,engine,folder,packed=True,with_lists=with_lists)
            wr(t,a)
            before=validate_snapshot(t)
            removed={p:before[p] for p in old[:4]}
            out=[]
            for i in (0,2):
                raw=table_bytes([i]*3+[i+1]*3,canonical=True,group=2)
                p=upload(w,raw)
                out.append(p)
                if i==0 and problem=='missing':continue
                cap.add(p,raw)
            # A losing writer's extra output may be present in scratch.
            raw=table_bytes([99,99],canonical=True)
            cap.add(upload(w,raw),raw)
            if problem=='swapped':cap.segments[out[0]]=cap.segments[out[1]]
            if problem=='bytes':cap.segments[out[0]][0][0].write_bytes(b'broken')
            draft=DraftBuilder(wr,t,removed,cap)
            def hook(target,outputs):
                draft(target,outputs)
                self.assertEqual(t.current_snapshot(),a)
                with self.assertRaises(ValueError):publish(wr,t,target,draft.ref)
                with self.assertRaises(FileNotFoundError):w.read(key_for(w,target,32,True),'part_root')
            b=replace(t,list(removed.values()),out,before_commit=hook)
            bad=problem in ('swapped','bytes','missing')
            self.assertEqual(draft.metrics['rebuilt_files'],int(bad))
            self.assertEqual(draft.metrics['staged_files'],2-int(bad))
            # Fresh writer knows only its checkpoint, committed manifests and token.
            fresh=Writer(w,engine,folder,packed=True)
            fresh.restore(t,a)
            plus,minus,hops=delta(t,a,b)
            self.assertEqual(hops,1)
            with self.assertRaises(ValueError):receive(fresh,t,b,{out[0]:plus[out[0]]},minus,draft.ref)
            with self.assertRaises(ValueError):receive(fresh,t,b,plus,{},draft.ref)
            with self.assertRaises(ValueError):receive(fresh,t,b,plus,minus,'../bad-ref')
            reads=w.stats().get('dictionary',{}).get('GET',0)
            invalid=problem in ('lost','wrong','wrong_future','damaged_future','missing_future')
            ref='0'*64 if problem=='lost' else draft.ref
            if problem=='wrong':
                import json
                _,raw=w.read(w.prefix+'index/'+ref+'.idx','draft')
                obj=json.loads(raw)
                obj['binding']['parent']='0'*64
                raw=dump(obj)
                ref=digest(raw)
                w.put(w.prefix+'index/'+ref+'.idx',raw,'draft')
                # If the directory draft is lost, recover valid surviving pieces.
                cap.segments[out[1]][0][0].unlink()
            pending=None
            if problem and problem.endswith('_future'):
                pending=Future()
                if problem=='missing_future':pending.set_exception(FileNotFoundError())
                else:
                    obj,raw=fetch_draft(fresh,ref)
                    if problem=='wrong_future':ref='f'*64
                    if problem=='damaged_future':raw=raw[:-1]+b'!'
                    pending.set_result((obj,raw))
            result=publish(fresh,t,b,ref,capture=cap if problem=='wrong' else None,pending=pending)
            self.assertEqual(result['staged'],not invalid)
            self.assertEqual(result['rebuilt_files'],1 if problem=='wrong' else 2 if invalid else 0)
            self.assertEqual(w.stats()['dictionary']['GET']-reads,3*result['rebuilt_files'])
            cache=DirectoryCache.for_guest(proc)
            try:
                oldview=PartitionReader.open(w,t,a,cache,packed=True)
                newview=PartitionReader.open(w,t,b,cache,packed=True)
                if with_lists:
                    self.assertNotEqual(oldview.lists._ref,newview.lists._ref)
                    self.assertIsNone(newview.lists.meta)
                    oldview.lists.force=newview.lists.force=True
                self.assertEqual(oldview.lookup(1).masks,{old[1]:1})
                self.assertEqual(newview.lookup(1).masks,{out[0]:6})
                self.assertEqual(newview.lookup(2).masks,{out[1]:3})
                self.assertEqual(newview.lookup(4).masks,{old[4]:1})
                self.assertFalse(newview.lookup(99).masks)
            finally:cache.pages.close()

    def test_success(self):self.run_case(None)
    def test_valid_prefetch(self):self.run_case('valid_future')
    def test_stale_prefetch(self):self.run_case('wrong_future')
    def test_corrupt_prefetch(self):self.run_case('damaged_future')
    def test_missing_prefetch(self):self.run_case('missing_future')
    def test_staged_lists(self):self.run_case(None,True)
    def test_missing_draft_with_lists(self):self.run_case('lost',True)
    def test_staged_regions(self):self.run_case(None,'regional')
    def test_missing_draft_with_regions(self):self.run_case('lost','regional')
    def test_missing_file(self):self.run_case('missing')
    def test_swapped_files(self):self.run_case('swapped')
    def test_changed_segments(self):self.run_case('bytes')
    def test_lost_all(self):self.run_case('lost')
    def test_wrong_parent(self):self.run_case('wrong')


if __name__=='__main__':unittest.main()
