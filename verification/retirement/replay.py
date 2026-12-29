"""Local counterfactuals for the retention rehearsal. Never connects to R2.

A new snapshot reintroduces identical immutable data. Each schedule uses a
fresh in-memory object dictionary. Nothing here implements a collector.
"""
from copy import copy
from hashlib import sha256
import json
from pathlib import Path
from guard_scale import T
from ice_guest import guest, page_session
from ice_parts import DirectoryCache, PartitionReader, open_directory, reconcile
from ice_retention import Retention
from test_parts import Meter, batches, expected, fake_file, fake_table, snap


def check(condition, reason):
    if not condition:
        raise AssertionError(reason)


def replay(folder, proc, layout, order, strategy, schedule):
    store, reg = Meter(), Retention()
    a_files = fake_table([fake_file(1, part=3)])
    b_files = fake_table([fake_file(2, part=8)])

    def publish(sequence, added, removed, parent, wire=store):
        s = snap(sequence, added)
        with reg.activity():
            root, _ = reconcile(wire, T, s, 32, added, removed, parent, folder,
                                source=batches(added), packed_layout=True, with_lists=layout)
            rid = reg.add(wire, T, s, 32)
        return s, rid, root

    def cold(s, rid, files, key, wire=store):
        with reg.pin(rid):
            cache = DirectoryCache.for_guest(proc, adaptive=True)
            try:
                doc = open_directory(wire, T, s, 32, packed=True)
                reader = PartitionReader(wire, T, s, 32, cache, doc)
                row = reader.lookup(key)
                check(row.masks == expected(files, key), "incorrect group selection")
                check(row.snapshot == s.snapshot_id, "wrong pin")
            finally:
                cache.pages.close()

    a, old, root_a = publish(1, a_files, {}, None)
    b, other, root_b = publish(2, b_files, a_files, root_a)
    cold(a, old, a_files, 100)
    cold(b, other, b_files, 200)
    with reg.pin(old):
        reg.expire(old)
        check(not reg.mark(set(store.blobs), 5, 5).obsolete, "pin lost")
        check(not reg.mark(set(store.blobs), 15, 5).obsolete, "in-flight read unprotected")
    check(not reg.mark(set(store.blobs), 20, 5).obsolete, "grace lost")
    sweep = reg.mark(set(store.blobs), 25, 5)
    check(sweep.obsolete and not sweep.obsolete & reg.roots[other], "invalid mark")
    approved = sweep.obsolete
    if order != 'before_confirmation':
        approved = reg.confirm(sweep, set(store.blobs), 26, 5)

    def remove():
        # The only removal operation is a dictionary pop in this sandbox.
        for key in approved:
            store.blobs.pop(key, None)

    # The local reconcile call combines staging and publication. Only
    # replay traces whose writer steps are consecutive. No fence or RPC
    # acknowledgement is simulated inside that single local call.
    payloads = {store.blobs[k][1] for k in approved}
    if 'Delete' in schedule[:schedule.index('Publish')]:
        remove()
    wire = store
    if strategy == 'new_prefix':
        # Same store, new physical names. Give the reader the new location
        # explicitly. This is a control, not a catalog migration mechanism.
        wire = copy(store)
        wire.prefix = 'local-generation-2/'
        check(wire.blobs is store.blobs, "must use one shared object pool")
    if strategy == 'incremental':
        c, new, _ = publish(3, a_files, b_files, root_b, wire)
    else:
        c, new, _ = publish(3, a_files, {}, None, wire)
    common = approved & reg.roots[new]
    identical = {k for k in reg.roots[new] if store.blobs[k][1] in payloads}
    check(identical and old not in common, "fixture needs repeated bytes")
    check(common == (set() if strategy == 'new_prefix' else identical),
          "unexpected physical object reuse")
    cold(c, new, a_files, 100, wire)
    if order == 'before_confirmation':
        try:
            reg.confirm(sweep, set(store.blobs), 27, 5)
        except ValueError as error:
            check(str(error) == 'expired sweep plan', "wrong rejection")
        else:
            raise AssertionError("accepted stale mark")
    for step in schedule[schedule.index('Publish')+1:]:
        check(step in ('Delete', 'DeliverRetry'), "unhandled step")
        remove()

    missing = reg.roots[new] - set(store.blobs)
    broken = strategy != 'new_prefix' and order in ('after_confirmation', 'delayed_retry')
    check(missing == (common if broken else set()), "unexpected reachability")
    cold(b, other, b_files, 200)
    try:
        cold(c, new, a_files, 100, wire)
    except KeyError as error:
        check(broken and error.args[0] in missing, "unrelated lookup failure")
        result = "missing index object"
    else:
        check(not broken, "probe failed to reach the missing page")
        result = "correct group"
    return dict(layout="flat" if layout is True else "regional", order=order,
                strategy=strategy, identical=len(identical), reused_names=len(common),
                missing=len(missing), cold_lookup=result)


if __name__ == '__main__':
    from check_retirement import REPLAY
    here = Path(__file__).resolve().parent
    model = json.loads((here / "model.json").read_text())
    check(model["model_sha256"] == sha256((here / "Retirement.tla").read_bytes()).hexdigest(),
          "saved counterexamples describe a different TLA+ model")
    plans = {"before_confirmation": ["Publish"], "serialized": ["Delete", "Publish"]}
    for order, expected_steps in REPLAY.items():
        row = model["checks"][order]
        check(row["property"] == "NewReadable" and row["steps"] == expected_steps,
              "unrecognized TLC trace")
        plans[order] = row["steps"]
    with guest('post') as folder, page_session() as proc:
        for layout in (True, 'regional'):
            for order, schedule in plans.items():
                variants = ('incremental', 'rebuild', 'new_prefix') if order in REPLAY else ('incremental',)
                for strategy in variants:
                    result = replay(folder, proc, layout, order, strategy, schedule)
                    print(json.dumps(result, sort_keys=True), flush=True)
