"""Negative controls for the portable partitioned-directory evidence."""
from copy import deepcopy
import gzip,json,unittest
import part_audit as audit
from common import read,RESULT

class PartitionAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.trace=json.loads(gzip.decompress(audit.ARCHIVE.read_bytes()))
        cls.ice=read(RESULT/'iceberg.json',{})['summary']

    def test_trial_round_trip(self):
        summary=audit.audit()
        self.assertTrue(summary['complete'])
        self.assertTrue(summary['local']['gate']['passed'] and summary['repeat']['gate']['passed'])

    def test_missing_cold_candidate(self):
        trial=deepcopy(self.trace['combined'])
        answer=next(x['packed'] for x in trial['rows'] if x['key']=='rare')
        answer['opened'].remove(answer['touched'][0])
        with self.assertRaises(AssertionError):audit.read_comparison(trial,True)

    def test_clock_includes_sending_the_root(self):
        trial=deepcopy(self.trace['packed'])
        r=trial['rows'][-1]
        r['visible']-=r['publication']
        with self.assertRaises(AssertionError):audit.writer(trial,self.ice)

    def test_no_uncharged_download(self):
        trial=deepcopy(self.trace['packedSQL'])
        r=trial['runs'][0]
        r['answer']['D']=r['sql']['D']
        with self.assertRaises(AssertionError):audit.sql_results(trial,self.ice,True)

    def test_paired_orders(self):
        trial=deepcopy(self.trace['packedSQL'])
        trial['runs'][0]['epoch']=3-trial['runs'][0]['epoch']
        with self.assertRaises(AssertionError):audit.sql_results(trial,self.ice,True)

    def test_rejected_work_not_a_miss(self):
        trial=deepcopy(self.trace['large'])
        trial['rows'][2]['rejected']=False
        with self.assertRaises(AssertionError):audit.scale(trial)

    def test_overlay_must_include_uncovered_files(self):
        t=deepcopy(self.trace['pending'])
        t['rows'][-1]['cases']['rare']['waiting']['files']=0
        with self.assertRaises(AssertionError):
            audit.pending(t,audit.sql_results(self.trace['sql'],self.ice),audit.verification(self.trace['verify']))

    def test_busy_reader_limit(self):
        t=deepcopy(self.trace['traffic'])
        t['blocks'][0]['arms']['priority']['gate']['busy_peak']=3
        with self.assertRaises(AssertionError):audit.traffic(t,self.trace['packed']['rows'][-1])

    def test_cache_byte_cap(self):
        t=deepcopy(self.trace['slots'])
        t['rows'][0]['rows'][1]['pages']['peak']=(4<<20)+1
        with self.assertRaises(AssertionError):audit.cache_slots(t)

    def test_wrong_locality_pair(self):
        t=deepcopy(self.trace['locality'])
        t['choice']['cases']['many']['key']=t['choice']['cases']['one']['key']
        with self.assertRaises(AssertionError):
            audit.locality(t,audit.sql_results(self.trace['sql'],self.ice))

    def test_replay_outputs_are_identical(self):
        t=deepcopy(self.trace['bootstrap'])
        t['output_bytes']+=1
        with self.assertRaises(AssertionError):
            audit.bootstrap(t,self.trace['packed']['rows'][0])

    def test_adaptive_cache_never_bills_both_full_allowances(self):
        t=deepcopy(self.trace['adaptive'])
        for trial in t['rows']:
            for r in trial['rows']:
                info=r.get('adaptive')
                if info and info['encoded']:
                    info['encoded']['peak']=2**21+1
        with self.assertRaises(AssertionError):audit.cache_slots(t,adaptive=True)

    def test_no_dropped_warm_input(self):
        t=deepcopy(self.trace['packedSQL'])
        first=t['runs'][0]
        # Same GETs and bytes alone cannot establish matching work.
        for row in t['runs']:
            if row['key']==first['key'] and row['mode']==first['mode']:
                row['groups']+=1
        with self.assertRaises(AssertionError):audit.sql_results(t,self.ice,True)

    def test_no_unpaired_primes(self):
        t=deepcopy(self.trace['traffic'])
        t['primed'].pop()
        with self.assertRaises(AssertionError):audit.traffic(t,self.trace['packed']['rows'][-1])

    def test_stale_hits_recomputed(self):
        t=deepcopy(self.trace['verify'])
        for row in t['rows'][-2:]:
            row['data']['over']=0
        with self.assertRaises(AssertionError):audit.verification(t)

    def test_wait_must_include_the_rebuild_and_read(self):
        summary=audit.sql_results(self.trace['packedSQL'],self.ice,True)
        pending=audit.pending(self.trace['pending'],summary,audit.verification(self.trace['verify']))
        for field in ['omit_rebuild','omit_reader','omit_headers']:
            with self.subTest(field=field):
                t=deepcopy(self.trace['wait'])
                row=t['rows'][0]
                if field=='omit_rebuild':row['prepare']-=row['writer']
                if field=='omit_reader':row['reader']['part_root']['rx']=0
                if field=='omit_headers':row['data']['header']['GET']=0
                with self.assertRaises(AssertionError):
                    audit.wait_for_index(t,self.trace['packed']['rows'][-1],summary,pending)

    def test_slow_warm_answers_raise_a_timing_flag(self):
        t=deepcopy(self.trace['packedSQL'])
        for row in t['runs']:
            if row['key']=='rare' and row['mode']=='parts':
                for k in ('prepare','fetch','total'):row[k]+=10**9
                for e in 'ZD':row['answer'][e]+=10**9
        comparisons=audit.sql_results(t,self.ice,True)['comparisons']
        slow=[r for r in comparisons if r['key']=='rare' and r['investigate']]
        self.assertEqual({(r['engine'],r['control']) for r in slow},
                         {(e,m) for e in 'ZD' for m in ('flat','resident')})

if __name__=='__main__':unittest.main()
