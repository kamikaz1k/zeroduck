"""Release a finished ticket without reusing an old answer or refunding reads."""

import argparse
import gzip
from pathlib import Path

from evidence import check, encode, saved, FINGERPRINTS
from direct_evidence import ENGINES, inspect_nodes


def verify(data):
    inspect_nodes(data["nodes"], "emulator")
    ref = saved()["references"]["pin1"]["cases"]["complete"]
    check("cli" in data, "missing driver entry point")
    cli = data["cli"]
    first, replay = cli["first"], cli["replay"]
    check(
        first["answer"] == replay["answer"] == ref
        and first["restarts"] == 0
        and cli["duplicate"]
        and cli["missing"],
        "CLI did not fail closed",
    )
    check(
        first["tasks"] == replay["restored"] == 12
        and not replay["launched"]
        and replay["reserved_storage_bytes"]
        == first["reserved_storage_bytes"] + replay["index_bytes"]
        and replay["reserved_storage_gets"]
        == first["reserved_storage_gets"] + replay["index_gets"],
        "incorrect closed replay",
    )
    check(
        first["handoff"] == replay["handoff"] == "disk"
        and first["worker"] == replay["worker"] == FINGERPRINTS["zero"]
        and first["launched"] == 12
        and first["restored"] == 0
        and first["reserved_storage_bytes"] == first["index_bytes"] + first["data_bytes"]
        and first["reserved_storage_gets"] == first["index_gets"] + first["data_gets"]
        and set(replay["traffic"]) == {"index"}
        and all(
            t["put"] == t["tx"] == 0 for row in (first, replay) for t in row["traffic"].values()
        ),
        "unexpected driver charges",
    )
    nums = []
    for engine, trial in zip(ENGINES, data["trials"], strict=True):
        a, b, c = trial["stages"]
        check(
            trial["owners"] == 3 and trial["kills"] == 2 and a["lost_bytes"] > 0,
            "missing disruption",
        )
        check(
            a["after"]["held_slots"] == b["before"]["held_slots"] == 1
            and b["after"]["held_slots"]
            == c["before"]["held_slots"]
            == c["after"]["held_slots"]
            == 0,
            "wrong ticket recovery",
        )
        check(
            a["after"]["inflight"] == a["after"]["held_bytes"] == b["before"]["held_bytes"] > 0
            and b["after"]["inflight"] == c["before"]["held_bytes"] == 0,
            "incorrect bytes held",
        )
        check(
            b["first"] == dict(probes=1, confirmed=1, known_body_bytes=166)
            and b["second"] == dict(probes=0, confirmed=0, known_body_bytes=0),
            "stale probe",
        )
        for row in (a, c):
            result = row["result"]
            answer = {k: v for k, v in result["answer"].items() if k != "preview"}
            check(
                result["engine"] == engine
                and result["worker"] == FINGERPRINTS[engine]
                and answer == ref
                and result["plan_sha"] == a["result"]["plan_sha"]
                and result["retries"] == int(row is a)
                and result["handoff"] == "direct"
                and all(t["put"] == 0 for t in result["traffic"].values()),
                "bad confirmation answer",
            )
            for k, change in (
                ("gets", result["index_gets"] + result["charged_gets"]),
                ("calls", result["tasks"] + result["retries"]),
                ("bytes", result["index_bytes"] + result["charged_bytes"]),
            ):
                check(
                    row["after"][k] == row["before"][k] + change
                    and a["after"][k] == b["before"][k] == b["after"][k] == c["before"][k],
                    "spent budget refunded",
                )
        check(
            a["result"]["charged_bytes"] - c["result"]["charged_bytes"] == a["after"]["held_bytes"],
            "unaccounted dropped response",
        )
        nums.append(
            dict(
                engine=engine,
                held=a["after"]["held_bytes"],
                spent=b["after"]["bytes"],
                gets=b["after"]["gets"],
                probe=b["first"]["known_body_bytes"],
            )
        )
    return nums


def main(out):
    from direct_lab import deployment
    from trials import scenario

    data = dict(trials=[])
    temp = out.with_suffix(".unverified.gz")
    check(not out.exists() and not temp.exists(), "new receipt required")
    with deployment("emulator", retained=True) as (call, nodes):
        data["nodes"] = nodes
        data["cli"] = call(dict(action="cli", spec=scenario("pin1", "complete", "zero", 2)[0]))
        for e in ENGINES:
            spec, ref = scenario("pin1", "complete", e, 4)
            trial = call(dict(action="confirm", spec=spec))
            check(trial["stages"][0]["result"]["answer"] == ref, "wrong lost reply result")
            for stage in trial["stages"]:
                if "result" in stage:
                    stage["result"]["answer"].pop("preview", None)
            data["trials"].append(trial)
    with temp.open("xb") as f:
        f.write(gzip.compress(encode(data), mtime=0))
    print(verify(data), flush=True)
    temp.rename(out)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    main(p.parse_args().out)
