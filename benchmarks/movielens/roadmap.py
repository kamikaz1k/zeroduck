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
    check(focus["state"] != "verified", "choose the next open item")
    check(
        all(items[k]["state"] == "verified" for k in focus.get("needs", [])),
        "next item blocked",
    )
    for change in plan["changes"]:
        current = date.fromisoformat(change["date"])
        check(
            current <= as_of and all(k in items for k in change["items"]),
            "invalid change date or item",
        )
        as_of = current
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
    for name in ("review.css", "review.js"):
        document = document.replace(f"/* {name} */", (TEMPLATE / name).read_text())
    payload = json.dumps(
        dict(plan, report=report, live=live, evidence=evidence()), ensure_ascii=False, separators=(",", ":")
    )
    document = document.replace("__ROADMAP_DATA__", payload.replace("<", r"\u003c"))
    revision = hashlib.sha256(document.encode()).hexdigest()[:20]
    return document.replace("__ROADMAP_REVISION__", revision).encode(), revision
