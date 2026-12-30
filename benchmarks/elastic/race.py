"""Probe the deployed private binding's actual conditional write semantics."""

import json
from concurrent.futures import ThreadPoolExecutor
from secrets import token_hex
from threading import Barrier

from objects import Conflict, Store, binding
from r2_pages import Directory, check, digest, encode, read_ticket


def race(store):
    spec = encode(["conditional probe", token_hex(32)])
    job = digest(spec)
    store.put(job, "job", spec)
    initial = store.put(job, "head", b"open")
    gate = Barrier(2, timeout=30)

    def compete(owner):
        gate.wait()
        try:
            return store.put(job, "head", owner, match=initial)
        except Conflict:
            return None

    owners = [b"first", b"second"]
    with ThreadPoolExecutor(2) as pool:
        tags = list(pool.map(compete, owners))
    check(tags.count(None) == 1, "conditional write admitted two owners")
    winner = 1 - tags.index(None)
    t, v = store.get(job, "head")
    check(v == owners[winner] and t == tags[winner], "changed winner")
    check(t == store.put(job, "head", v, match=initial), "lost acknowledgement")
    try:
        store.put(job, "head", b"late", match=initial)
    except Conflict:
        pass
    else:
        raise ValueError("stale owner replaced winner")
    check(store.get(job, "head") == (t, v), "stale owner changed the head")
    return {"contenders": 2, "winners": 1, "stale_rejected": True, "duplicate_confirmed": True}


if __name__ == "__main__":
    t = read_ticket(".build/remote-stream/r2/pin")
    with binding(t["run"], ranges_only=False) as ep:
        store = Store(ep, t["run"], max_mib=2, max_calls=24, ranges_only=False)
        d = Directory(store, t)
        check(d.count == 45 and d.meta["rows"] == 1347714137, "changed pin")
        print(json.dumps(dict(mode=store.mode, **race(store), traffic=store.stats())), flush=True)
