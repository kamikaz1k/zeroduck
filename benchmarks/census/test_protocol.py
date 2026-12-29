"""Exhaust the short immutable-file histories in the real delta and fallback code.

Use the catalog boundary as the only fake. Changes, not inventories, are
given to the code under test. Independently compute answers from inventories.
"""
from itertools import product
from types import SimpleNamespace as NS
from unittest.mock import patch
from pathlib import Path
import argparse,unittest

from common import write
from ice_catalog import parent_of,require_ancestor
from ice_limits import DEFAULT,Budget,CapacityError
from ice_parts import File,Matches,Pending,delta,scan_inventory
from live_roles import Publisher,Subscriber,event


class History:
    def __init__(self,states):
        self.commits={}
        self.metadata=NS(table_uuid='study')
        self.changes={}
        before=set()
        self.files={p:File(p,16,4,(4,8)) for p in 'ABC'}
        # Deliberately use unordered snapshot IDs and gaps between sequence numbers.
        for i,(keys,sid) in enumerate(zip(states,[8,4,12,3],strict=True)):
            s=NS(snapshot_id=sid,parent_snapshot_id=self.head.snapshot_id if i else None,sequence_number=i*3+1)
            live=set(keys)
            s.summary={'total-data-files':str(len(live)),'total-records':str(4*len(live)),
                       'total-files-size':str(16*len(live))}
            self.commits[sid]=s
            self.changes[sid]=(self.select(live-before),self.select(before-live))
            before=live
            self.head=s

    def select(self,paths):
        return {p:self.files[p] for p in paths}
    def snapshot_by_id(self,id):return self.commits.get(id)
    def current_snapshot(self):return self.head


def changes(t,s,changed,*,charge=None):
    assert changed
    plus,minus=t.changes[s.snapshot_id]
    if charge:
        for side,data in enumerate((plus,minus)):
            for f in data.values():charge(bool(side),f)
    return plus,minus


class Base:
    def __init__(self,t,s,files,mask):
        self.t,self.s,self.files,self.mask=t,s,files,mask
    def lookup(self,key,*,spent=None):
        hits={p:self.mask[p] for p in self.files if self.mask[p]}
        return Matches(self.s.snapshot_id,key,self.t.select(hits),hits,(),0,0,DEFAULT)


def audit():
    paths='ABC'
    variants=[''.join(p for j,p in enumerate(paths) if i>>j&1) for i in range(8)]
    # All two-group bitmaps per file. Lost-append or stale-retirement mutants
    # must demonstrably change at least one answer on this universe.
    masks=[dict(zip(paths,bits,strict=True)) for bits in product(range(4),repeat=3)]
    commits=cases=misses=extras=0
    with patch('ice_parts.descriptors',changes):
        for states in product(variants,repeat=4):
            t=History(states)
            a,s=t.commits[8],t.head
            old,latest=set(states[0]),set(states[-1])
            require_ancestor(t,s,a)
            added,removed,hops=delta(t,a,s)
            assert set(added)==latest-old and set(removed)==old-latest and hops==3
            commits+=1
            for mask in masks:
                covered=Base(t,a,old,mask)
                out=Pending(covered,s,added,removed,hops).lookup(1)
                want={p:mask[p] for p in latest if mask[p]}
                actual={p:m&mask[p] for p,m in out.masks.items() if m&mask[p]}
                assert actual==want and set(out.files)==set(out.masks)<=latest
                assert all(out.masks[p]==3 for p in added)
                assert all(out.masks.get(p,0)==mask[p] for p in old&latest)
                assert out.snapshot==s.snapshot_id
                # Check that the prior immutable handle remains usable.
                assert covered.lookup(1).masks=={p:mask[p] for p in old if mask[p]}
                misses+=int(any(mask[p] for p in added))
                extras+=int(any(mask[p] for p in removed))
                cases+=1
    assert misses and extras
    return dict(histories=commits,masks=len(masks),queries=cases,files=len(paths),groups_per_file=2,
                queries_broken_if_additions_omitted=misses,queries_broken_if_retirements_ignored=extras,
                assumptions='3 immutable files, 4 snapshots including empty, all two-bit per-file masks. Fake committed deltas, actual collapse and fallback.')


class Protocol(unittest.TestCase):
    def setUp(self):
        self.t=History(('A','AB','AC','A'))
        self.a,self.b,self.c,self.d=self.t.commits.values()

    def test_all_short_histories(self):
        self.assertEqual(audit()['queries'],262144)

    def test_path_transition_classes(self):
        # Exercise each seen state of verification/index_lineage.py through
        # the real reducer. A changed descriptor must fail even after a
        # sequence returned to the base inventory. The first change for a
        # previously unseen path is authoritative in the catalog model.
        counts = [0, 0]
        for name, prefix in [('added', ('', 'A', 'A')), ('removed', ('A', '', '')),
                             ('restored', ('A', '', 'A')), ('transient', ('', 'A', ''))]:
            for adding, same in product((False, True), repeat=2):
                with self.subTest(name=name, adding=adding, same=same):
                    h = History((*prefix, 'A' if adding else ''))
                    f = h.files['A'] if same else File('A', 16, 4, (4, 9))
                    h.changes[h.head.snapshot_id] = ({'A': f}, {}) if adding else ({}, {'A': f})
                    valid = bool(prefix[-1]) != adding and same
                    counts[int(valid)] += 1
                    with patch('ice_parts.descriptors', changes):
                        if not valid:
                            with self.assertRaises(ValueError):
                                delta(h, h.commits[8], h.head)
                            continue
                        plus, minus, hops = delta(h, h.commits[8], h.head)
                        self.assertEqual((set(plus), set(minus), hops), (
                            {'A'} if adding and not prefix[0] else set(),
                            {'A'} if not adding and prefix[0] else set(), 3))
        self.assertEqual(counts, [12, 4])

    def test_bounded_history_even_after_cancellation(self):
        # A → AB → AC → A has no net additions. Both transient files
        # still consume history and must not bypass a limit by cancelling.
        with patch('ice_parts.descriptors',changes):
            ok=Budget(change_snapshots=3,files=2,groups=4,per_file=2)
            self.assertEqual(delta(self.t,self.a,self.d,budget=ok),({},{},3))
            for limit in (Budget(change_snapshots=2),Budget(files=1),Budget(groups=3),Budget(per_file=1)):
                with self.assertRaises(CapacityError):
                    delta(self.t,self.a,self.d,budget=limit)
        with patch('ice_catalog.descriptor_stream',return_value=iter([
                (False,self.t.files['A']),(False,self.t.files['B'])])):
            with self.assertRaises(CapacityError):delta(self.t,None,self.d,budget=Budget(files=1))

    def test_observe_intermediate_counts_even_when_changes_cancel(self):
        # The checkpoint and head both have A. Removing the entire middle
        # excursion from the change feed would pass a final totals check.
        for field in ('total-data-files','total-records','total-files-size'):
            h=History(('A','AB','AB','A'))
            h.commits[4].summary[field]=h.head.summary[field]
            with self.subTest(field=field),patch('ice_parts.descriptors',changes), \
                    self.assertRaisesRegex(ValueError,'intermediate'):
                delta(h,h.commits[8],h.head)
        h=History(('A','AB','AB','A'))
        h.changes[4][0].clear()
        h.changes[3][1].clear()
        with patch('ice_parts.descriptors',changes),self.assertRaisesRegex(ValueError,'intermediate'):
            delta(h,h.commits[8],h.head)

    def test_old_notification_obeys_ancestry_limit(self):
        t=self.t
        pub=Publisher.__new__(Publisher)
        pub.writer=NS(base=None,budget=Budget(change_snapshots=2))
        pub.w=None
        with patch('live_roles.OneTable') as catalog,patch('live_roles.check_table'), \
                patch('live_roles.checkpoint',side_effect=AssertionError('unbounded history touched checkpoint')):
            catalog.return_value.load_table.return_value=t
            with self.assertRaises(CapacityError):pub.apply(event(t,self.a))
        self.assertIsNone(pub.writer.base)
        require_ancestor(t,self.d,self.a,budget=Budget(change_snapshots=3))

    def test_expired_parent(self):
        del self.t.commits[4]
        with self.assertRaises(ValueError):delta(self.t,self.a,self.d)
        with self.assertRaises(ValueError):require_ancestor(self.t,self.d,self.a)

    def test_invalid_sequence_or_cycle(self):
        self.b.parent_snapshot_id=self.c.snapshot_id
        with self.assertRaises(ValueError):delta(self.t,self.a,self.d)
        with self.assertRaises(ValueError):require_ancestor(self.t,self.d,self.a)
        self.c.sequence_number=self.d.sequence_number
        with self.assertRaises(ValueError):parent_of(self.t,self.d)

    def test_file_reappears_with_changed_identity(self):
        t=History(('A','B','B','A'))
        t.changes[t.head.snapshot_id][0]['A']=File('A',16,4,(4,9))
        with patch('ice_parts.descriptors',changes),self.assertRaises(ValueError):
            delta(t,t.commits[8],t.head)

    def test_duplicate_removal(self):
        self.t.changes[3][1]['B']=self.t.files['B']
        with patch('ice_parts.descriptors',changes),self.assertRaises(ValueError):delta(self.t,self.a,self.d)

    def test_changed_offsets_after_cancellation(self):
        t=History(('A','AB','A','AB'))
        t.changes[t.head.snapshot_id][0]['B']=File('B',16,4,(4,9))
        with patch('ice_parts.descriptors',changes),self.assertRaises(ValueError):
            delta(t,t.commits[8],t.head)

    def test_event_identity_is_strict_even_when_already_pinned(self):
        sub=Subscriber.__new__(Subscriber)
        sub.w=None
        valid=event(self.t,self.a)
        pin=(self.t,self.a,object())
        sub.views={tuple(valid):pin}
        sub.prefetched=None
        self.assertIs(sub.pin(valid,False),pin)
        for bad in ([valid[0],valid[1],True],[valid[0],valid[1],1.0],[valid[0],valid[1],'1'],
                    [valid[0],'0'+valid[1],1],[valid[0],'-8',1],[valid[0],str(1<<63),1],
                    [valid[0],8,1],valid+[3],valid[:2],None):
            with self.assertRaisesRegex(ValueError,'malformed snapshot'):sub.pin(bad,False)

    def test_pin_limit_preserves_live_versions_and_release_needs_no_io(self):
        sub=Subscriber.__new__(Subscriber)
        sub.max_pins=2
        sub.w=NS(stats=lambda:{})
        sub.cache=sub.prefetched=None
        sub.views={}
        first,middle,last=map(lambda s:event(self.t,s),(self.a,self.b,self.d))
        with patch('live_roles.OneTable') as cat,patch('live_roles.check_table'), \
                patch('live_roles.PartitionReader.open',side_effect=lambda *a,**kw:object()) as opened:
            load=cat.return_value.load_table
            load.return_value=self.t
            first_pin=sub.pin(first,False)
            middle_pin=sub.pin(middle,False)
            with self.assertRaises(CapacityError):sub.apply(last,prepare=True)
            with self.assertRaises(CapacityError):sub.pin(last,True)
            with self.assertRaises(ValueError):sub.apply([*first[:2],True],release=True)
            with self.assertRaises(ValueError):sub.apply(first,release=True,reset=True)
            self.assertIs(sub.pin(first,False),first_pin)
            self.assertIs(sub.pin(middle,False),middle_pin)
            for _ in range(2):self.assertEqual(sub.apply(first,release=True)['status'],'released')
            self.assertEqual((len(sub.views),load.call_count,opened.call_count),(1,2,2))
            sub.apply(last,prepare=True)
            sub.apply(last,release=True)
            self.assertIsNone(sub.prefetched)
            self.assertEqual(sub.pin(last,False)[1],self.d)
            self.assertIs(sub.pin(middle,False),middle_pin)
            self.assertEqual((len(sub.views),load.call_count,opened.call_count),(2,4,3))

    def test_initial_assignment_requires_all_live_files(self):
        # A cold publisher has no earlier checkpoint. Check totals before
        # dispatching any file work, including on a shortened manifest list.
        def start(entries):
            with patch('ice_catalog.descriptor_stream',return_value=iter(entries)):
                return delta(self.t,None,self.b)
        a,b=self.t.files['A'],self.t.files['B']
        live=[(False,a),(False,b)]
        self.assertEqual(start(live),(self.t.select('AB'),{},0))
        for partial in (live[:1],[(True,a),(False,b)],
                        [(False,a),(False,File('B',16,3,(4,8)))],
                        [(False,a),(False,File('B',15,4,(4,8)))]):
            with self.subTest(inventory=partial),self.assertRaisesRegex(ValueError,'initial'):
                start(partial)

    def test_unindexed_inventory_boundaries(self):
        files=[self.t.files[p] for p in 'AB']
        def admit(entries,budget=DEFAULT):
            with patch('ice_catalog.descriptor_stream',return_value=iter(entries)):
                return scan_inventory(self.t,self.b,budget)
        live=[(False,f) for f in files]
        ok=Budget(fetch_files=2,files=2,groups=4,per_file=2)
        self.assertEqual(admit(live,ok),(self.t.select('AB'),4))
        for budget in (Budget(fetch_files=1),Budget(files=1),Budget(groups=3),Budget(per_file=1)):
            with self.assertRaises(CapacityError):admit(live,budget)
        for bad in (live[:1],live[:1]*2,live[:1]+[(True,files[1])]):
            with self.assertRaises(ValueError):admit(bad)
        def overflow():
            yield from live
            raise AssertionError('continued enumeration beyond budget')
        with self.assertRaises(CapacityError):admit(overflow(),Budget(fetch_files=1))

    def test_prefetch_never_authorizes_missing_or_bad_index(self):
        sub=Subscriber.__new__(Subscriber)
        sub.w=NS(stats=lambda:{})
        sub.views={}
        sub.cache=None
        current=event(self.t)
        with patch('live_roles.OneTable') as cat,patch('live_roles.check_table'), \
                patch('live_roles.PartitionReader.open') as opened:
            load=cat.return_value.load_table
            load.return_value=self.t
            prepared=sub.apply(current,prepare=True)
            self.assertEqual(prepared['sequence'],self.d.sequence_number)
            self.assertEqual(sub.views,{})
            opened.assert_not_called()
            opened.side_effect=FileNotFoundError()
            with self.assertRaises(FileNotFoundError):sub.pin(current,False)
            self.assertEqual(load.call_count,1)
            self.assertIsNone(sub.prefetched)
            self.assertEqual(sub.views,{})
            sub.apply(current,prepare=True)
            opened.side_effect=ValueError('corrupt root')
            with self.assertRaisesRegex(ValueError,'corrupt root'):sub.pin(current,True)
            self.assertEqual(sub.views,{})
            self.assertIsNone(sub.prefetched)

    def test_prefetch_is_single_use_and_bound_to_exact_event(self):
        sub=Subscriber.__new__(Subscriber)
        sub.w=NS(stats=lambda:{})
        sub.cache=None
        sub.views={}
        current=event(self.t)
        old=event(self.t,self.a)
        with patch('live_roles.OneTable') as cat,patch('live_roles.check_table'), \
                patch('live_roles.PartitionReader.open') as opened:
            load=cat.return_value.load_table
            load.return_value=self.t
            sub.apply(old,prepare=True)
            self.assertEqual(sub.pin(current,False)[1],self.d)
            self.assertEqual(load.call_count,2)
            opened.assert_called_once_with(sub.w,self.t,self.d,None,packed=True)
            self.assertIsNone(sub.prefetched)
            sub.apply(old,prepare=True)
            self.assertEqual(sub.pin(current,False)[1],self.d)
            self.assertIsNone(sub.prefetched)
            sub.apply(old,prepare=True)
            with self.assertRaisesRegex(ValueError,'wrong table'):
                sub.apply(['bad',*old[1:]],prepare=True)
            self.assertIsNone(sub.prefetched)
            with self.assertRaisesRegex(ValueError,'unknown event'):
                sub.apply([*old[:2],old[2]+1],prepare=True)
            self.assertIsNone(sub.prefetched)

    def test_foreign_branch_does_not_mutate_cold_checkpoint(self):
        t=self.t
        orphan=NS(snapshot_id=20,sequence_number=9,parent_snapshot_id=4)
        t.commits[20]=orphan
        pub=Publisher.__new__(Publisher)
        pub.writer=NS(base=None,budget=DEFAULT)
        pub.w=None
        with patch('live_roles.OneTable') as catalog,patch('live_roles.check_table'), \
                patch('live_roles.checkpoint',side_effect=AssertionError('mutated before validating ancestry')):
            catalog.return_value.load_table.return_value=t
            with self.assertRaisesRegex(ValueError,'another branch'):pub.apply(event(t,orphan))
        self.assertIsNone(pub.writer.base)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--save',type=Path)
    a=p.parse_args()
    result=audit()
    print(result)
    if a.save:write(a.save,result)
