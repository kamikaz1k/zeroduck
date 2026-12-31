"""One optional, read-only replay on definite loss of worker state.

This is process-local. The coordinator never publishes a partial answer,
writes to the bucket, or reopens a moving table name. The same read,
exchange and time budgets cover both executions.
"""

from collections import Counter
from copy import copy
from threading import Lock
from time import monotonic, monotonic_ns

from exchange_driver import Exchange
from exchange_node import StateGone
from query_job import execute_query
from r2_pages import MIB, check, digest, encode, integer
from ranged import time_left
from relation_driver import execute
from route_wire import MAX_TX


class Charges:
    def __init__(self, spec):
        opts, pool = spec["options"], spec["pool"]
        self.ceiling = dict(
            index_gets=opts["index_gets"],
            index_bytes=opts["index_mib"] * MIB,
            data_gets=opts["reads"],
            data_bytes=opts["data_mib"] * MIB,
            exchange=min(MAX_TX, pool["exchange_mib"] * MIB),
            partial=pool["exchange_mib"] * MIB,
        )
        self.used = Counter()
        self.lock = Lock()
        self.max_attempts = pool["attempts"]
        self.prior = self.high = 0
        self.driver = None

    def charge(self, **items):
        with self.lock:
            check(
                all(
                    self.used[k] + integer(v) <= self.ceiling[k]
                    for k, v in items.items()
                ),
                "cumulative replay budget",
            )
            self.used.update(items)

    def index(self, size):
        self.charge(index_bytes=size, index_gets=1)

    def attempt(self, n):
        # Map dispatch, all owner acknowledgements and trim retries share
        # a single high-water mark. Keep it across an optional restart.
        with self.lock:
            check(
                self.prior + integer(n, 1) <= self.max_attempts,
                "replay attempts exhausted",
            )
            self.high = max(n, self.high)

    def retire(self):
        stats = self.driver.stats
        self.prior += self.high
        self.high = 0
        return dict(
            scope=self.driver.scope,
            accepted=self.driver.completed,
            folds=self.driver.folds,
            peer_high=stats["peer_reserved"],
            peer_seen=stats["peer_requests"] + stats["peer_bytes"],
            reserved=dict(self.used),
        )


def run(
    store,
    fleet,
    spec,
    installed,
    scratch,
    fan,
    *,
    relation=False,
    control=False,
    fault=None,
    output=None,
):
    before = monotonic_ns()
    budget = integer(spec.get("peer_timeout_s", 180), 1, 86400)
    deadline = monotonic() + budget
    replay = spec.get("peer_replay", False)
    retry = spec.get("retry_reader", False)
    if getattr(fleet, "membership", None):
        check(not replay, "full replay requires a fixed fleet")
    check(
        type(retry) is bool
        and (
            not retry
            or (
                relation
                and getattr(fleet, "membership", None)
                and "peer_disk_mib" in spec
                and fan < 4
                and spec["pool"]["attempts"] > 1
            )
        ),
        "reader replay options",
    )
    check(type(replay) is bool and store.account_index is None, "peer job options")
    check(relation or "peer_disk_mib" not in spec, "disk requires distributed sql")
    check(not fault or store.mode == "emulator" and fleet.controls, "local tests only")
    # Both the grouped and SQL paths get a query-local view, including
    # the first index read. The shared signer and meters remain shared.
    store = copy(store)
    store.read_deadline = deadline

    def boundary(*_):
        time_left(deadline)

    history = []
    if replay:
        check(spec["pool"]["attempts"] > 1, "no replay attempts")
        ledger = Charges(spec)
        store.account_index = ledger.index
        pin = digest(encode(spec))
    else:
        ledger = None
    while True:
        if ledger:
            check(digest(encode(spec)) == pin, "replay must use original job")
        try:
            if relation:
                row = execute(
                    store,
                    fleet,
                    spec,
                    installed,
                    scratch,
                    fan,
                    control=control,
                    fault=fault,
                    timeout=time_left(deadline),
                    output=output,
                    ledger=ledger,
                )
            else:
                row = execute_query(
                    store,
                    fleet,
                    spec=spec,
                    installed=installed,
                    scratch=scratch,
                    exchange=Exchange(fan, fault, ledger=ledger),
                    hook=boundary,
                    timeout=time_left(deadline),
                    output=output,
                )
            break
        except StateGone:
            if not ledger or history:
                raise
            history.append(ledger.retire())
            # Only the local failure harness drops state deliberately.
            fault = None
    if ledger:
        row["replay"] = dict(
            previous=history,
            used=dict(ledger.used),
            scope=ledger.driver.scope,
            job=pin,
            peer_high=sum(h["peer_high"] for h in history)
            + ledger.driver.stats["peer_reserved"],
            peer_seen=sum(h["peer_seen"] for h in history)
            + ledger.driver.stats["peer_requests"]
            + ledger.driver.stats["peer_bytes"],
        )
        row["ns"] = monotonic_ns() - before
    return row
