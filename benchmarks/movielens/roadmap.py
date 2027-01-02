"""Serve the reviewed project plan as one document, with no write API."""

import hashlib
import json
import re
import sys
from datetime import date
from pathlib import Path

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]
SOURCE = ROOT / "ROADMAP.json"
TEMPLATE = BASE / "review"
RECORD = ROOT / "workspace/record.json"
SINGLE_NODE = ROOT / "benchmarks/results/single_node/history.json"
HOSTED = ROOT / "benchmarks/results/hosted/history.json"


def evidence():
    if not RECORD.is_file():
        return None
    if str(ROOT) not in sys.path:
        sys.path.append(str(ROOT))
    from workspace.facts import public_summary

    try:
        return public_summary(json.loads(RECORD.read_text()))
    except (KeyError, OSError, TypeError, ValueError):
        # Editing a suite or an incomplete record must never turn into a pass.
        return None


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def validate(plan):
    """Fail on dropped links or inconsistent claims, including dependency cycles."""
    as_of = date.fromisoformat(plan["reviewed"])
    goals = [goal["id"] for goal in plan["goals"]]
    check(goals == ["scale", "sql"], "expected both project goals")
    items = {}
    for phase in plan["phases"]:
        check(phase["goal"] in goals and phase["items"], "unknown or empty phase")
        for row in phase["items"]:
            key = row["id"]
            check(
                re.fullmatch(r"[SAV][0-9]{2}", key) and key not in items,
                f"invalid or duplicate {key}",
            )
            check(row["state"] in ("verified", "partial", "open"), f"bad status for {key}")
            check(row["source"] in plan["sources"], f"unknown reference for {key}")
            check(
                row["tasks"] and all(row.get(k) for k in ("today", "title", "pass")),
                f"missing criteria for {key}",
            )
            items[key] = row

    seen = set()

    def visit(key, path):
        check(key in items and key not in path, f"unknown or cyclic dependency {key}")
        if key in seen:
            return
        entry = items[key]
        # A local experiment may build on named, already tested behavior.
        # Completion still requires every dependency to be verified.
        start = entry.get("startWith", {})
        check(
            isinstance(start, dict)
            and set(start) <= set(entry.get("needs", []))
            and all(isinstance(v, str) and v.strip() for v in start.values()),
            "missing or unrelated evidence for starting " + key,
        )
        for need in entry.get("needs", []):
            visit(need, path | {key})
            if entry["state"] == "verified":
                check(
                    items[need]["state"] == "verified",
                    f"unverified dependency of {key}",
                )
        seen.add(key)

    for key in items:
        visit(key, set())
    focus = items[plan["focus"]]
    limits = plan["boundaries"]
    check(limits["prior"] <= limits["repeat"] <= limits["base"] <= limits["total"],
          "invalid capacity repeat")
    groups = limits["groups"]
    check(groups and all(row["id"] in items for row in groups), "invalid capacity task")
    check(limits["feature"] + limits["capacity"] == limits["total"] - limits["zero"]
          and 0 < limits["ordered"] <= limits["total"], "invalid capacity breakdown")
    families = {group["key"] for group in groups}
    check(len(families) == len(groups) and "depth" in families, "invalid capacity families")
    check(limits["register"] and all(
        row["id"] in items and row["reader"] and row["boundary"] and row["detail"]
        and (row["coverage"] in {"Guard", "Review", "files", "paths", "spill"} or set(row["coverage"].split(",")) <= families)
        for row in limits["register"]), "invalid capacity register")
    check(limits["readers"] and all(
        row["key"] in families and all(0 <= row[k] <= row["total"]
                                       for k in ("zero", "duck", "ice", "cli", "file_list"))
        for row in limits["readers"]), "invalid reader comparison")
    check([r["n"] for r in limits["files"]] == [65534, 65535, 65536] and all(
        all(isinstance(row[k], bool) for k in ("zero", "duck", "ice", "cli", "file_list"))
        for row in limits["files"]), "invalid file-count comparison")
    check([r["size"] for r in limits["paths"]] == [1023, 1024, 1025, 4094, 4095, 4096]
          and all(r["linux"] == (r["size"] < 4096) and r["mac"] == (r["size"] < 1024)
                  for r in limits["paths"]), "invalid path comparison")
    for field in ("total", "zero", "duck", "ice"):
        check(all(0 <= row[field] <= row["total"] for row in groups)
              and sum(row[field] for row in groups) == limits[field], "invalid capacity counts")
    check(focus["state"] != "verified", "choose the next open item")
    check(
        all(
            items[k]["state"] == "verified"
            or (items[k]["state"] == "partial" and k in focus.get("startWith", {}))
            for k in focus.get("needs", [])
        ),
        "next item blocked",
    )
    proposed = plan.get("priorities", [])
    check(
        len(proposed) == 3
        and len({row["id"] for row in proposed}) == 3
        and all(
            row["id"] in items and items[row["id"]]["state"] != "verified"
            and (row["metric"] in {"ms","tx","partial","wire","cpu","written"} and "capacity" not in row
                 if row.get("analytics") is True else
                 row["metric"] in {"ms","p95","tx","gets","work","write"}
                 and row["capacity"] in {"burst","cold","small","wide","cells","retry"}
                 if "capacity" in row else
                 row["metric"] in {"ms", "interfaceTx", "rewritten", "total", "written"})
            and re.fullmatch(r"[a-z0-9-]+", row["example"])
            and all(row[key].strip() for key in ("title", "why", "target", "link"))
            for row in proposed
        ),
        "invalid proposed priorities",
    )
    for change in plan["changes"]:
        current = date.fromisoformat(change["date"])
        check(
            current <= as_of and all(k in items for k in change["items"]),
            "invalid change date or item",
        )
        as_of = current
    pool = plan["poolCoverage"]
    check(set(pool) <= {c[0] for c in plan["coverage"]} and all(
        type(v) is str and v.strip() for v in pool.values()), "invalid worker coverage")
    for _, _, _, _, key in plan["coverage"]:
        check(key in items, f"unknown SQL link {key}")
    queries = []
    for _, batch, keys in plan["tpch"]["batches"]:
        check(all(k in items for k in keys), "unknown TPC-H dependency")
        queries.extend(batch)
    check(sorted(queries) == list(range(1, 23)), "every TPC-H query must appear once")
    passed = plan["tpch"]["verified"]
    check(
        set(passed) <= set(queries) and len(passed) == len(set(passed)),
        "bad verified TPC-H list",
    )
    check(
        (items["A12"]["state"] == "verified") == (len(passed) == 22),
        "incomplete TPC-H coverage",
    )
    return items


def render(report="/movielens/", *, live=True):
    # No user-controlled file paths. No readings from .build or any private data.
    plan = json.loads(SOURCE.read_text())
    validate(plan)
    document = (TEMPLATE / "page.html").read_text()
    for name in ("review.css", "review.js", "node.css", "node.js"):
        document = document.replace(f"/* {name} */", (TEMPLATE / name).read_text())
    payload = json.dumps(
        dict(plan, report=report, live=live, evidence=evidence(),
             cloudNode=json.loads(HOSTED.read_text()) if HOSTED.exists() else [],
             singleNode=json.loads(SINGLE_NODE.read_text()) if SINGLE_NODE.exists() else []),
        ensure_ascii=False, separators=(",", ":")
    )
    document = document.replace("__ROADMAP_DATA__", payload.replace("<", r"\u003c"))
    revision = hashlib.sha256(document.encode()).hexdigest()[:20]
    return document.replace("__ROADMAP_REVISION__", revision).encode(), revision
