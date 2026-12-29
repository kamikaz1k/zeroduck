"""An append changes the answer while two SQL pins share one immutable HEAD."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from threading import Event
from unittest.mock import patch
import os
import secrets
import unittest

import pyarrow as pa
import pyarrow.parquet as pq

from common import manifest
from guest import server
from ice_catalog import OneTable, SCHEMA, replace, validate_snapshot
from ice_guest import guest, page_session
from ice_handoff import DraftBuilder, publish
from ice_inflight import JoinedReadWire, ReadWire
from ice_parts import DirectoryCache, PartitionReader, Writer
from ice_sql import selective
from ice_stage import Capture
from ice_store import connect
from native_io import Rejected
from native_pipe import relay
from native_reader import Prepared, native
from native_study import statement
from test_creation import upload


def parquet(rows, plain=False, canonical=False):
    schema = SCHEMA
    if canonical:
        schema = pa.schema([f.with_metadata({'PARQUET:field_id': str(i)})
                            for i, f in enumerate(SCHEMA, 1)])
    buf = pa.BufferOutputStream()
    pq.write_table(pa.table([list(col) for col in zip(*rows)], schema=schema), buf,
                   row_group_size=2, compression='snappy', use_dictionary=not plain)
    return buf.getvalue().to_pybytes()


@unittest.skipUnless(os.getenv('ML_TEST_LOCAL_BINDING') == '1', 'needs local R2 and Apple guest')
class SnapshotRace(unittest.TestCase):
    def test_join_is_physical_and_never_changes_the_pin(self):
        # A compaction alone has the same logical answer on each side. Insert a
        # real append first so a stale hit, or an accidental double read, is visible.
        initial = [(1, 7, 11), (2, 0, 5), (3, 7, 19)]
        extra = [(4, 7, 50), (5, 42, 23), (6, None, 100)]
        sql = statement(7)
        with ExitStack() as stack:
            enter = stack.enter_context
            w, _ = enter(connect(secrets.token_hex(8), local=True))
            source = JoinedReadWire(w.ep, w.run, w.base.split('/')[2])
            engine, folder = enter(guest('build')), enter(guest('post'))
            db = enter(server(manifest()))
            pipes = [enter(relay()) for _ in range(4)]
            cache = DirectoryCache.for_guest(enter(page_session()), adaptive=True)
            stack.callback(cache.pages.close)
            wr = Writer(w, engine, folder, packed=True, with_lists=True)
            first = upload(w, parquet(initial))
            t = OneTable(w).register([first])
            a = t.current_snapshot()
            wr(t, a)
            ta = OneTable(source).load_table()
            va = PartitionReader.open(source, ta, a, cache, packed=True)
            va.lists.force = True
            prepared = Prepared(va, ta, a, sql, pipes[3])
            self.assertEqual(prepared.first['answer'], '2,30')
            inv_a = validate_snapshot(t)
            # Pause the real fetch below the joining layer. The barrier, and
            # not a timeout or a sleep, determines the order of the readers.
            held, shared, resume = Event(), Event(), Event()
            original, meter = ReadWire.rpc, source.meter
            def download(wire, kind, key, verb, body=None, headers=None):
                if (wire is source and kind == 'file_head' and verb == 'HEAD'
                        and wire.key(key) == wire.key(first) and not resume.is_set()):
                    held.set()
                    if not resume.wait(60):
                        raise TimeoutError('stalled transport')
                return original(wire, kind, key, verb, body, headers)
            def count(kind, **kw):
                meter(kind, **kw)
                if kind == 'file_head' and kw.get('joined'):
                    shared.set()
            with patch.object(ReadWire, 'rpc', download), patch.object(source, 'meter', count), \
                    ThreadPoolExecutor(3) as pool:
                old = pool.submit(native, va, ta, a, sql, pipe=pipes[0])
                try:
                    self.assertTrue(held.wait(10))
                    second = upload(w, parquet(extra, plain=True))
                    t.add_files([second])
                    b = t.current_snapshot()
                    tb = OneTable(source).load_table()
                    inv_b = validate_snapshot(t)
                    pending = pool.submit(native, va, tb, b, sql, pipe=pipes[1])
                    self.assertTrue(shared.wait(10))
                    wr(t, b)
                    # C retires both input objects. A and B remain pinned. No
                    # slow fetch on an old path may block a fresh indexed plan.
                    with Capture(engine) as cap:
                        raw = parquet(initial + extra, canonical=True)
                        third = upload(w, raw)
                        cap.add(third, raw)
                        draft = DraftBuilder(wr, t, inv_b, cap)
                        c = replace(t, list(inv_b.values()), [third], before_commit=draft)
                        publish(wr, t, c, draft.ref)
                    tc = OneTable(source).load_table()
                    vc = PartitionReader.open(source, tc, c, cache, packed=True)
                    vc.lists.force = True
                    fresh = pool.submit(native, vc, tc, c, sql, pipe=pipes[2])
                    result, plan = fresh.result(15)
                    self.assertEqual((result['answer'], result['lag'], set(plan.masks)),
                                     ('3,80', False, {third}))
                    self.assertFalse(old.done() or pending.done())
                finally:
                    resume.set()
                for future, answer, lag, files in [(old, '2,30', False, {first}),
                                                   (pending, '3,80', True, {first, second})]:
                    result, plan = future.result(10)
                    self.assertEqual((result['answer'], result['lag'], set(plan.masks)),
                                     (answer, lag, files))
            self.assertFalse(source._active)
            self.assertEqual(source.stats()['file_head']['joined'], 1)
            self.assertEqual(prepared.run(va, ta, a, sql)['answer'], '2,30')
            with self.assertRaises(Rejected):
                prepared.run(vc, tc, c, sql)
            # Jump from A straight to C and reconcile the invisible intermediate
            # addition and retirement. The retired original cannot contribute.
            lag, plan = native(va, tc, c, sql, pipe=pipes[0])
            self.assertEqual((lag['answer'], lag['lag'], set(plan.masks)), ('3,80', True, {third}))
            self.assertEqual(native(va, ta, a, statement(42), pipe=pipes[0])[0]['answer'], '0,NULL')
            self.assertEqual(native(vc, tc, c, statement(42), pipe=pipes[2])[0]['answer'], '1,23')
            for pin, inventory, n, total in [(a, inv_a, 2, 30), (b, inv_b, 3, 80),
                                              (c, validate_snapshot(t), 3, 80)]:
                case = dict(name='concurrent', key=7, count=n, total=total)
                selective(w, db, pin, inventory, case, {}, 'scan')


if __name__ == '__main__':
    unittest.main()
