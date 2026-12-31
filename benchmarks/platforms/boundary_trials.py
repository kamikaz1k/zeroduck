"""S12. Kill the local coordinator at eight checkpoints and test loss of the volume."""

import argparse
import gzip
from pathlib import Path

from evidence import FINGERPRINTS, check, digest, encode, hexword, saved
from cases import Case
from direct_evidence import ENGINES, inspect_nodes


def schedule():
    for point in (
        "started",
        "reserved",
        "receipts",
        "before_checkpoint",
        "checkpoint",
        "before_close",
        "closed",
        "staged",
    ):
        yield [point], 1, ""
    yield ["started", "reserved"], 2, ""
    yield ["started", "reserved", "checkpoint"], 3, ""
    yield ["started", "started"], 1, "limit"
    yield ["detached"], 1, "detached"
    yield ["corrupt"], 1, "corrupt"


def verify(data):
    inspect_nodes(data["nodes"], "emulator")
    ref = saved()["references"]["pin1"]["cases"]["complete"]
    contract = data["contract"]
    hexword(contract["snapshot"])
    check(
        contract["pool"]
        == dict(readers=2, batch_files=1, attempts=3, partial_mib=8, exchange_mib=512)
        and contract["sql"] == Case(7, True).sql
        and contract["options"]
        == dict(
            cache_pages=8,
            data_cache_mib=0,
            data_mib=8192,
            frame=8,
            groups=8192,
            index_gets=16384,
            index_mib=256,
            index_window=4,
            prefetch_files=False,
            reads=65536,
            result_mib=64,
            scan=False,
            scratch_mib=48,
            stage_mib=4096,
            workers=6,
        )
        and contract["codec"] == "zlib1",
        "changed resource limits",
    )
    order = [(e, group, limit, why) for group, limit, why in schedule() for e in ENGINES]
    kills = ok = stops = reads = volume = control = 0
    plan, partials = set(), {}
    reserved = set()
    cases = {}
    for r, (e, group, limit, why) in zip(data["trials"], order, strict=True):
        check(
            r["limit"] == limit
            and r["engine"] == e
            and r["reason"] == why
            and [q["at"] for q in r["events"]] == group,
            "incorrect crash history",
        )
        kills += len(group)
        cost = dict(index=0, data=0, requests=0, replies=0, gets=0, index_gets=0)
        unsent_bytes = unsent_gets = 0

        def charge(report, cost=cost):
            for kind, x in report["traffic"].items():
                check(
                    kind in ("index", "data") and x["put"] == x["tx"] == x["failed"] == 0,
                    "unexpected network traffic",
                )
                cost[kind] += x["rx"]
                cost["gets"] += x["get"]
                if kind == "index":
                    cost["index_gets"] += x["get"]
            rpc = report["rpc"]
            check(rpc.get("peak_calls", 0) <= 2, "third worker")
            cost["requests"] += rpc.get("request_bytes", 0)
            cost["replies"] += rpc.get("response_bytes", 0)

        for event in r["events"]:
            at = event["at"]
            charge(event)
            accepted = (
                4
                if at in ("checkpoint", "detached", "corrupt")
                else (12 if at in ("before_close", "closed", "staged") else 0)
            )
            pending = 4 if at in ("reserved", "receipts", "before_checkpoint") else 0
            check(
                (event["accepted"], event["active"], event["sealed"])
                == (accepted, pending, at in ("closed", "staged")),
                "unexpected commit boundary",
            )
            check(event["staged"] == (ref["bytes"] if at == "staged" else 0), "wrong spool")
            check(
                (event["data"] > 0) == (event["reads"] > 0) == bool(accepted + pending),
                "missing durable reservation",
            )
            if at == "reserved":
                check(not event["rpc"].get("calls", 0), "work sent before test interrupt")
                # This cut precedes the first send. Restart spends the
                # reservation again even when no request reached storage.
                unsent_bytes, unsent_gets = event["data"], event["reads"]
                reserved.add((unsent_bytes, unsent_gets))
        result = r["result"]
        if why:
            check(
                result is None and not r["size"] and r["sha"] == digest(b""),
                "unsafe partial output",
            )
            stops += 1
        else:
            charge(result)
            plan.add(hexword(result["plan_sha"]))
            check(
                result["engine"] == e
                and result["worker"] == FINGERPRINTS[e]
                and result["handoff"] == "disk"
                and result["restarts"] == len(group)
                and result["answer"] == ref
                and r["sha"] == ref["sha"]
                and r["size"] == ref["bytes"]
                and result["partial_sha"] == partials.setdefault(e, result["partial_sha"]),
                "changed result on restart",
            )
            repeated = 4 * sum(k in ("reserved", "receipts", "before_checkpoint") for k in group)
            check(
                result["tasks"] == 12
                and result["restored"] == r["events"][-1]["accepted"]
                and result["launched"] + result["restored"] == 12
                and result["retries"] == repeated
                and result["readers"] == 2,
                "incorrect replay",
            )
            index = result["index_charged"]
            check(
                index == dict(bytes=cost["index"], gets=cost["index_gets"])
                and result["charged_bytes"] == cost["data"] + unsent_bytes
                and result["charged_gets"] + index["gets"] == cost["gets"] + unsent_gets
                and (result["charged_bytes"] > result["data_bytes"]) == bool(repeated),
                "unaccounted send",
            )
            check(
                (result["charged_bytes"] > cost["data"]) == ("reserved" in group),
                "pre-dispatch charge",
            )
            cases[e + "-" + str(len(group)) + "-" + group[-1]] = cost
            ok += 1
        reads += cost["gets"]
        volume += cost["index"] + cost["data"]
        control += cost["requests"] + cost["replies"]
    check(len(plan) == 1, "inconsistent byte ranges")
    check(len(reserved) == 1, "changed first reservation across trials")
    size, gets = reserved.pop()
    return dict(
        kills=kills,
        ok=ok,
        refused=stops,
        gets=reads,
        storage=volume,
        messages=control,
        staged=ref["bytes"],
        unsent=dict(bytes=size, gets=gets),
        network=cases,
    )


def main(out):
    from design import comparison
    from direct_lab import deployment
    from trials import scenario

    temp = out.with_suffix(".unverified.gz")
    check(not out.exists() and not temp.exists(), "new receipt required")
    data = dict(trials=[])
    with deployment("emulator", retained=True) as (call, nodes):
        data["nodes"] = nodes
        for group, limit, why in schedule():
            for e in ENGINES:
                spec, _ = scenario("pin1", "complete", e, 2, batch=1)
                common = comparison(spec)
                check(
                    common == data.setdefault("contract", common), "different inputs or resources"
                )
                r = call(dict(action="boundary", spec=spec, cuts=group, limit=limit))
                check(r["reason"] == why, "unexpected restart outcome")
                data["trials"].append(dict(r, engine=e, limit=limit))
                print(e, group, why or "recovered", r["size"], flush=True)
    with temp.open("xb") as f:
        f.write(gzip.compress(encode(data), mtime=0))
    print({k: v for k, v in verify(data).items() if k != "network"})
    temp.rename(out)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    main(p.parse_args().out)
