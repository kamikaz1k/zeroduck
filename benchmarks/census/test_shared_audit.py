"""Network-free failure cases for the paired SQL and background measurements."""
from pathlib import Path
from unittest.mock import patch
import json,unittest
import shared_audit

class SharedControls(unittest.TestCase):
    def setUp(self):
        samples=Path(__file__).resolve().parents[1]/'results/census'
        self.data=json.loads((samples/'priority.json').read_text())['trace']
        self.table=json.loads((samples/'layout.json').read_text())
        self.arm=self.data['blocks'][0]['arms']['priority']

    def check(self):
        with patch.object(shared_audit,'manifest',return_value=self.table):
            return shared_audit.audit(self.data,True)

    def test_mismatched_sql_order(self):
        q=self.arm['queries'][0]
        q['epoch']=3-q['epoch']
        with self.assertRaises(AssertionError):self.check()

    def test_missing_data_get(self):
        self.arm['queries'][0]['io']['GET']-=1
        with self.assertRaises(AssertionError):self.check()

    def test_charged_only_sql(self):
        q=self.arm['queries'][0]
        q['answer']['Z']=q['sql']['Z']
        with self.assertRaises(AssertionError):self.check()

    def test_idle_tail_excluded_but_still_accounted_for(self):
        full=self.check()
        self.arm['queries'][-1]['end']=self.arm['work']['end']+1
        cut=self.check()
        self.assertEqual(full['complete']-1,cut['complete'])
        self.assertEqual(full['queries']['short']['Z']['busy']['n']-1,
                         cut['queries']['short']['Z']['busy']['n'])
        for k in ('pairs','answers','io'):self.assertEqual(full[k],cut[k])

    def test_priority_violation(self):
        self.arm['admission']['busy_peak']=3
        with self.assertRaises(AssertionError):self.check()

if __name__=='__main__':unittest.main()
