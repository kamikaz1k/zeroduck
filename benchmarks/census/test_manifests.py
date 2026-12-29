"""Only old retirement ledgers may be omitted from the next manifest list."""
from itertools import product
from types import SimpleNamespace
import os
import unittest
from unittest.mock import patch

from pyiceberg.manifest import DataFileContent,ManifestContent,ManifestEntryStatus

from ice_catalog import descriptor_stream,past_retirements
from ice_parts import Writer,delta,scan_inventory
from history_scan import check_omissions,run
from manifest_study import study


class Manifests(unittest.TestCase):
    def test_unknown_counts_delete_files_and_current_retirements_are_retained(self):
        sample = dict(added_snapshot_id=2, content=ManifestContent.DATA,
                      added_files_count=0, existing_files_count=0, deleted_files_count=1,
                      added_rows_count=0, existing_rows_count=0)
        # IDs are opaque. The older snapshot can have the larger ID.
        self.assertTrue(past_retirements(SimpleNamespace(**sample), 1))
        for current in (None, 0, -1, True, 1.0):
            with self.subTest(current=current):
                self.assertFalse(past_retirements(SimpleNamespace(**sample), current))
        for k, candidates in [
                ('added_snapshot_id', [None, 0, -1, 1, False]),
                ('content', [ManifestContent.DELETES, None]),
                ('deleted_files_count', [0, -1, None, True]),
                *[(k, [1, -1, None, False, 0.0]) for k in
                  ('added_files_count', 'existing_files_count', 'added_rows_count', 'existing_rows_count')]]:
            for v in candidates:
                with self.subTest(k=k, v=v):
                    self.assertFalse(past_retirements(SimpleNamespace(**(sample | {k:v})), 1))

    def test_every_three_entry_ledger_and_partial_summary(self):
        # Absent fields cannot authorize skipping. A zero-row file can still
        # be live. Derive the oracle from entries, not from the summary.
        cases=omissions=0
        for entries in product(('add','empty-add','keep','empty-keep','drop'),repeat=3):
            counts=(sum(k.endswith('add') for k in entries),
                    sum(k.endswith('keep') for k in entries),entries.count('drop'),
                    entries.count('add'),entries.count('keep'))
            for sid,content,known in product((1,2),(ManifestContent.DATA,ManifestContent.DELETES),range(32)):
                m=SimpleNamespace(added_snapshot_id=sid,content=content)
                for i,name in enumerate(('added_files_count','existing_files_count','deleted_files_count',
                                         'added_rows_count','existing_rows_count')):
                    setattr(m,name,counts[i] if known>>i&1 else None)
                expected=(sid!=1 and content==ManifestContent.DATA and known==31 and entries==('drop',)*3)
                self.assertEqual(past_retirements(m,1),expected,(entries,sid,content,known))
                cases+=1
                omissions+=expected
        self.assertEqual((cases,omissions),(16_000,1))

    def test_reader_cannot_prune_changes_or_hide_delete_files(self):
        with self.assertRaisesRegex(ValueError,'incremental'):
            list(descriptor_stream(None,None,changed=True,skip_retired=True))
        table=SimpleNamespace(io=None)
        snap=SimpleNamespace(snapshot_id=12,manifests=lambda io:[SimpleNamespace(content=ManifestContent.DELETES)])
        with patch('ice_catalog.check_table'),self.assertRaisesRegex(ValueError,'delete files'):
            list(descriptor_stream(table,snap,skip_retired=True))

    def test_inventory_conservatism_and_totals(self):
        # Exercise the actual entry traversal and final totals, independently
        # of PyIceberg's own table planner. IDs deliberately run backwards.
        opens=[]
        def ledger(sid,status):
            f=SimpleNamespace(file_path=str(sid),split_offsets=(4,),record_count=3,file_size_in_bytes=40,
                              content=DataFileContent.DATA,file_format=SimpleNamespace(value='PARQUET'))
            def fetch(io,discard_deleted):
                opens.append(sid)
                return [SimpleNamespace(status=status,data_file=f,snapshot_id=sid)]
            return SimpleNamespace(added_snapshot_id=sid,content=ManifestContent.DATA,
                fetch_manifest_entry=fetch,added_files_count=0,existing_files_count=0,
                deleted_files_count=1,added_rows_count=0,existing_rows_count=0)
        past=ledger(10,ManifestEntryStatus.DELETED)
        current=ledger(5,ManifestEntryStatus.DELETED)
        kept=ledger(11,ManifestEntryStatus.EXISTING)
        kept.existing_files_count=1
        kept.existing_rows_count=3
        summary={'total-data-files':'1','total-records':'3','total-files-size':'40'}
        s=SimpleNamespace(snapshot_id=5,manifests=lambda io:[past,current,kept],summary=summary)
        t=SimpleNamespace(io=SimpleNamespace(wire=SimpleNamespace(key=str)),snapshot_by_id=lambda sid:s)
        def inventory(skip=None):
            opens.clear()
            with patch('ice_catalog.check_table'):
                files,n=scan_inventory(t,s) if skip is None else scan_inventory(t,s,skip_retired=skip)
                return set(files),n,opens.copy()
        self.assertEqual(inventory(False),({'11'},1,[10,5,11]))
        self.assertEqual(inventory(True),({'11'},1,[5,11]))
        self.assertEqual(inventory(),({'11'},1,[5,11]))
        with patch('ice_catalog.check_table'):
            opens.clear()
            plus,minus,hops=delta(t,None,s)
            self.assertEqual((set(plus),minus,hops,opens),({'11'},{},0,[5,11]))
        past.added_rows_count=None
        self.assertEqual(inventory(True),({'11'},1,[10,5,11]))
        # Bad counts would hide the only live file. Refuse the shortened
        # inventory before planning any query rather than return zero rows.
        kept.existing_files_count=kept.existing_rows_count=0
        with self.assertRaisesRegex(ValueError,'cover snapshot'):inventory()
        with patch('ice_catalog.check_table'),self.assertRaisesRegex(ValueError,'incomplete initial'):
            delta(t,None,s)
        with patch('ice_parts.check_table'),patch('ice_catalog.check_table'), \
                self.assertRaisesRegex(ValueError,'incomplete initial'):
            Writer(None,None,None).bootstrap(t,s)
        self.assertEqual(inventory(False),({'11'},1,[10,5,11]))

    def test_independent_oracle_reads_proposed_omissions(self):
        manifest=SimpleNamespace(added_snapshot_id=4,content=ManifestContent.DATA,added_files_count=0,
             existing_files_count=0,deleted_files_count=1,added_rows_count=0,existing_rows_count=0)
        snap=SimpleNamespace(snapshot_id=3,manifests=lambda io:[manifest])
        table=SimpleNamespace(io=None)
        for kind in (ManifestEntryStatus.ADDED,ManifestEntryStatus.EXISTING,ManifestEntryStatus.DELETED):
            manifest.fetch_manifest_entry=lambda io,discard_deleted:[SimpleNamespace(status=kind)]
            if kind==ManifestEntryStatus.DELETED:
                self.assertEqual(check_omissions(table,snap)['checked_entries'],1)
            else:
                with self.assertRaisesRegex(ValueError,'live'):check_omissions(table,snap)

    @unittest.skipUnless(os.getenv('ML_TEST_LOCAL_BINDING') == '1', 'needs local R2 binding')
    def test_unchanged_history_on_read(self):
        result=run()
        self.assertEqual(result['history']['skipped'],5)
        for p in result['pairs']:
            self.assertEqual(p['all']['io']['GET']-p['pruned']['io']['GET'],5)
            self.assertEqual(p['all']['inventory'],result['inventory'])
            self.assertEqual(p['pruned']['inventory'],result['inventory'])

    @unittest.skipUnless(os.getenv('ML_TEST_LOCAL_BINDING') == '1', 'needs local R2 binding')
    def test_all_readers_keep_their_pins(self):
        report = study(4,sql=True)
        for readers in report['readers'].values():
            self.assertEqual(readers['hops'],4)
            self.assertEqual(len(readers['queries']),10)
            self.assertEqual(readers['locations'],
                             {'lag':255,'published':107,'warm':107,'old':173,'bootstrap':107})
        for item in report['pins'].values():
            self.assertEqual((item['versions'],item['to_latest']), (5,4))
        a,b = report['pairs'][-1]['usual'], report['pairs'][-1]['trim']
        self.assertEqual((a['historical'], b['historical']), (3, 0))
        self.assertEqual(a['manifests']-b['manifests'], 3)
        self.assertGreater(a['commit']['metadata']['GET'], b['commit']['metadata']['GET'])
        self.assertEqual(a['delta']['GET'], b['delta']['GET'])


if __name__ == '__main__':
    unittest.main()
