"""Compare actual fence operations with every state of a small single-key model.

The fixture has two writers, a maximum of three terms, two distinct candidate
roots for the same snapshot and atomic conditional storage. Each transition
starts with an independent copy of the persistent objects. Lost replies occur
immediately after the designated write. We retain every prior ticket so even
a writer that lost an acknowledgement can subsequently race a replacement.
"""
from collections import Counter,deque
from pathlib import Path
from types import SimpleNamespace
from pyiceberg.table.snapshots import Operation,Summary
from unittest.mock import patch
import argparse,unittest

from common import write
from guard_scale import T
from ice_fence import claim,read,seal,install,key
from ice_parts import key_for,open_directory,root_id
from ice_store import Conflict,Object,digest,dump
from test_parts import snap,fake_file,fake_table


class Lost(Exception):pass


class Memory:
    prefix='test/'
    def __init__(self,base=None,*,drop=None,broken=False):
        self.data={} if base is None else dict(base.data)
        self.serial=0 if base is None else base.serial
        self.drop=drop
        self.broken=broken

    def read(self,path,kind):
        if path not in self.data:raise FileNotFoundError(path)
        return self.data[path]

    def put(self,path,data,kind,previous=None,identical=False):
        old=self.data.get(path)
        if previous is None:
            if old:
                if identical and old[1]==data:return old[0]
                raise Conflict(path)
        elif not self.broken and (not old or old[0].tag!=previous):raise Conflict(path)
        self.serial+=1
        obj=Object(path,len(data),digest(data),str(self.serial))
        self.data[path]=obj,data
        if self.drop==kind:raise Lost(kind)
        return obj


def fixture():
    f=fake_file(1,part=0,groups=1)
    s=snap(1,fake_table([f]))
    # Stub verified child locations. This test exercises publication only.
    def document(name):
        h=digest(name.encode())
        entry=dict(counts=[1,1,f.record_count,f.file_size_in_bytes],hash=h,
                   packed=10,raw=20,lo=1,hi=2,epochs=None,physical=[[h,10,'test'],0])
        return dict(identity=root_id(T,s,32),parts={'0':entry},routes=[],packed=True)
    return s,{k:document(k) for k in 'AB'}


def explore(*,broken=False):
    s,docs=fixture()
    hashes={k:digest(dump(v)) for k,v in docs.items()}
    work=digest(b'one-job')
    root=key_for(Memory,s,32,True)
    record=key(Memory,s,32)
    queue=deque([('',None,False,Memory(),())])
    seen=set()
    tally=Counter()
    # Candidate payloads are immutable and writes idempotent. Abandoned
    # candidate blobs are accounted for as part of the explored state.
    while queue:
        owners,winner,visible,store,tickets=queue.popleft()
        orphans=tuple(sorted(p for p in store.data if p not in (record,root)))
        state=owners,winner,visible,orphans
        # Check even duplicate edges before merging equivalent storage states.
        assert bool(owners)==(record in store.data)
        if owners:
            tok=read(store,T,s,32)
            assert tok.term==len(owners) and tok.owner==tickets[-1].owner
            assert tok.candidate==hashes.get(winner)
        if visible:
            assert winner and open_directory(store,T,s,32,packed=True)==docs[winner]
        else:
            assert root not in store.data
        if state in seen:continue
        seen.add(state)
        if visible:tally['visible_states']+=1
        if winner and not visible:tally['sealed_before_install']+=1
        def branch(op,who=None,term=None,drop=None):
            w=Memory(store,drop=drop,broken=broken)
            new,chosen,shown,held=owners,winner,visible,tickets
            # Compute the expected outcome before invoking the implementation.
            allowed=False
            if op=='claim':
                allowed=not winner and term==len(owners)
                if allowed:new=owners+who
            elif op=='seal':
                allowed=term==len(owners) and (not winner or winner==who)
                # A repeated identical upload performs no new write in
                # Memory. There is then no candidate ACK to interrupt.
                exists=store.prefix+'index/'+hashes[who]+'.idx' in store.data
                if allowed and (drop!='candidate' or exists):chosen=who
            else:
                allowed=bool(winner)
                if allowed:shown=True
            tally['steps']+=1
            try:
                if op=='claim':
                    prior=tickets[term-1] if term else None
                    owner=digest(dump([owners,who,term]))
                    with patch('ice_fence.secrets.token_hex',return_value=owner):
                        claim(w,T,s,32,work,replace=prior)
                elif op=='seal':seal(w,T,s,32,tickets[term-1],work,docs[who])
                else:install(w,T,s,32)
                assert allowed,'unexpected accepted '+op
                tally['accepted_'+op]+=1
            except Lost as failure:
                # A losing publisher can upload a candidate before CAS fails.
                assert allowed or failure.args[0]=='candidate'
                tally['lost_'+failure.args[0]]+=1
            except (Conflict,ValueError,FileNotFoundError):
                assert not allowed,'unexpected rejected '+op
                tally['rejected_'+op]+=1
            if len(new)>len(owners):held=(*tickets,read(w,T,s,32))
            queue.append((new,chosen,shown,w,held))
        # Include retries with a dropped ACK, stale contenders and duplicate
        # installs. Check one may not roll back either a sealed or visible root.
        for who in 'AB':
            for term in range(len(owners)+1):
                if term==3 and not winner:continue
                for fault in (None,'fence'):branch('claim',who,term,fault)
        for term in range(1,len(owners)+1):
            for fault in (None,'candidate','fence'):branch('seal',owners[term-1],term,fault)
        for fault in (None,'part_root'):branch('install',drop=fault)
    for k in ('lost_fence','lost_candidate','lost_part_root','rejected_claim','rejected_seal',
              'rejected_install','visible_states','sealed_before_install'):
        assert tally[k]>0,k
    return dict(writers=2,max_terms=3,states=len(seen),scope='One version, atomic conditional writes, valid immutable candidates. Statement and object correctness tested separately.',**tally)


class Admission(unittest.TestCase):
    """Exact roots skip manifests. Reject incompatible catalog evidence locally."""
    def test_delete_indicators_apply_to_published_roots(self):
        s,docs=fixture()
        store=Memory()
        store.put(key_for(store,s,32,True),dump(docs['A']),'part_root')
        s.summary=Summary(operation=Operation.APPEND,**{k:str(v) for k,v in s.summary.items()})
        for name in ('total-delete-files','total-position-deletes','total-equality-deletes'):
            for value in ('1','-1','0.0',None,False):
                s.summary[name]=value
                with self.subTest(name=name,value=value),self.assertRaisesRegex(ValueError,'delete'):
                    open_directory(store,T,s,32,packed=True)
            s.summary[name]='0'
            self.assertEqual(open_directory(store,T,s,32,packed=True),docs['A'])

    def test_schema_change_cannot_reuse_fixed_layout(self):
        s,docs=fixture()
        store=Memory()
        store.put(key_for(store,s,32,True),dump(docs['A']),'part_root')
        table=SimpleNamespace(metadata=SimpleNamespace(table_uuid=T.metadata.table_uuid,current_schema_id=0))
        s.schema_id=0
        self.assertEqual(open_directory(store,table,s,32,packed=True),docs['A'])
        s.schema_id=1
        with self.assertRaisesRegex(ValueError,'schema'):
            open_directory(store,table,s,32,packed=True)

    def test_reject_lookalike_json_scalars(self):
        for path,value in [(('identity','sequence'),True),(('identity','sequence'),1.0),
                           (('identity','field'),2.0),(('identity','buckets'),32.0),
                           (('packed',),1),(('parts','0','counts',0),True),
                           (('parts','0','lo'),1.0),(('parts','0','raw'),20.0)]:
            s,docs=fixture()
            entry=docs['A']
            for name in path[:-1]:entry=entry[name]
            entry[path[-1]]=value
            store=Memory()
            store.put(key_for(store,s,32,True),dump(docs['A']),'part_root')
            with self.subTest(path=path,value=value),self.assertRaises(ValueError):
                open_directory(store,T,s,32,packed=True)


class Publication(unittest.TestCase):
    def test_protocol(self):
        out=explore()
        self.assertGreater(out['steps'],100)
    def test_detached_lock_is_detected(self):
        with self.assertRaisesRegex(AssertionError,'unexpected accepted seal'):explore(broken=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--save',type=Path,required=True)
    args=p.parse_args()
    if args.save.exists():raise FileExistsError(args.save)
    report=explore()
    Publication().test_detached_lock_is_detected()
    report['broken_precondition_rejected']=True
    write(args.save,report)
    print(report)
