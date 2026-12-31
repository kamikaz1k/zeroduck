"""Derive the read-only dashboard exclusively from independently checked receipts."""

from evidence import RESULT, DASHBOARD, check
from direct_evidence import verify as direct
from merge_evidence import load
from rewrite_evidence import verify as rewrite
from confirm_trials import verify as confirm
from mix_evidence import load_mix, verify as mixed
from admission_trials import verify as queue
from link_trials import verify as network
from boundary_trials import verify as boundaries


class MatchedReads:
    """Cross-check repeated queries even when each capture is consistent alone."""

    def __init__(self):
        self.ids = set()
        self.plans = {}
        self.parts = {}
        self.local = dict(answers=0, gets=0, storage=0, messages=0)

    def include(self, rows, *, local=True):
        for row in rows:
            key = row["dataset"], row["query"]
            invocation = row["spec_id"]
            check(invocation not in self.ids, "duplicate timed invocation across captures")
            self.ids.add(invocation)
            plan = tuple(
                row[k]
                for k in (
                    "plan_sha",
                    "files",
                    "groups",
                    "tasks",
                    "batch",
                    "index_gets",
                    "index_bytes",
                    "data_gets",
                    "data_bytes",
                )
            )
            check(
                self.plans.setdefault(key, plan) == plan, "different indexed work across captures"
            )
            # The two engines produce different partial encodings. Each
            # must remain stable across policies, hosts and link speeds.
            pair = key, row["engine"]
            parts = row["partial_sha"], row["partial_bytes"]
            check(
                self.parts.setdefault(pair, parts) == parts,
                "different worker result across captures",
            )
            if local:
                self.local["answers"] += 1
                self.local["gets"] += row["index_gets"] + row["data_gets"]
                self.local["storage"] += row["index_bytes"] + row["data_bytes"]
                self.local["messages"] += sum(
                    row["rpc"].get(field, 0) for field in ("request_bytes", "response_bytes")
                )


def read_results(comparison=None):
    profiles = ("local", "delay", "shared", "r2")
    reads = {}
    for key in profiles:
        p = RESULT / f"direct-{key}.json.gz"
        if key == "r2" and not p.exists():
            continue
        data = load(p)
        if data["mode"] != key:
            raise ValueError("unexpected storage mode")
        reads[key] = direct(data)
        if comparison is not None:
            comparison.include(data["rows"], local=key != "r2")
    return reads


def recovery_repeat(report):
    """After hardening the index counter, keep the original timing cohort separate."""
    checks = boundaries(load(RESULT / "boundaries-repeat.json.gz"))
    tickets = confirm(load(RESULT / "confirm-repeat.json.gz"))
    repeat = rewrite(load(RESULT / "rewrite-repeat.json.gz"))
    primary = report["recovery"]
    check(tickets == report["confirm"], "lost invocation accounting changed")
    for field in ("kills", "ok", "refused", "gets", "storage", "staged", "unsent"):
        check(checks[field] == report["boundaries"][field], "crash boundary behavior changed")
    for a, b in zip(primary["table"], repeat["table"], strict=True):
        # New Iceberg UUIDs and manifests may change compressed index lengths.
        for field in ("engine", "readers", "restored", "retries", "reads", "repeated"):
            check(a[field] == b[field], "recovery work changed")
    return dict(
        trials=repeat["trials"],
        controls=repeat["controls"],
        kills=checks["kills"],
        recovered=checks["ok"],
        refused=checks["refused"],
        confirmations=len(tickets),
    )


def results():
    comparison = MatchedReads()
    reads = read_results(comparison)
    links = load(RESULT / "links.json.gz")
    report = dict(
        reads=reads,
        recovery=rewrite(load(RESULT / "rewrite-drills.json.gz")),
        confirm=confirm(load(RESULT / "confirm.json.gz")),
        boundaries=boundaries(load(RESULT / "boundaries.json.gz")),
        links=network(links),
        scheduling={},
        admission={},
    )
    comparison.include(r["trial"] for r in links["rows"])
    report["repeat"] = recovery_repeat(report)
    for name in ("local", "shared"):
        for prefix, section, verify in (
            ("mix", "scheduling", mixed),
            ("admit", "admission", queue),
        ):
            data = load_mix(RESULT / f"{prefix}-{name}.json.gz")
            check(data["mode"] == name, "different link")
            report[section][name] = verify(data, reads)
            comparison.include(r for block in data["blocks"] for r in block["rows"])
    check(
        report["scheduling"]["shared"]["shape"] == report["scheduling"]["local"]["shape"],
        "different requests across links",
    )
    report["timed"] = len(comparison.ids)
    report["local"] = comparison.local
    return report


def publish(report, live, *, archive=False):
    state = live.status()
    if archive:
        check(state.get("done") is True, "only archive a finished measurement campaign")
    state["compute"] = report
    live.write(live.STATE, state)
    if archive:
        live.write(live.RESULTS / "status.json", state)


if __name__ == "__main__":
    import argparse
    import json

    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--archive", action="store_true")
    action.add_argument("--check-dashboard", action="store_true")
    action.add_argument("--summary", action="store_true")
    args = parser.parse_args()
    report = results()
    if args.summary:
        print(json.dumps(report, sort_keys=True, indent=2))
        raise SystemExit
    if args.check_dashboard:
        archived = json.loads(DASHBOARD.read_bytes())
        check(archived.get("done") is True, "unfinished dashboard archive")
        check(report == archived["compute"], "different dashboard data")
        print("Verified indexed reads, recovery, scheduling and network totals")
        raise SystemExit
    import live

    publish(report, live, archive=args.archive)
