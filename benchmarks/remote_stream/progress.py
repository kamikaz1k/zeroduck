"""One live status object for the existing, private research dashboard."""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "movielens"))
import live

GOAL = "Query Parquet on R2 with a fixed memory budget even as the number of matching files grows."
STEPS = (
    "Pin one snapshot",
    "Stream matching ranges",
    "Verify SQL and spill",
    "Measure R2 and DuckDB",
    "Stress the 1 PB model",
)


def update(n, title, detail, next_step, *, done=False):
    state = live.status()
    at = live.now()
    state.update(
        goal=GOAL,
        title=GOAL,
        detail="",
        at=at,
        done=done,
        remoteStream=dict(
            state.get("remoteStream", {}), steps=STEPS, n=n, title=title, detail=detail, next=next_step
        ),
    )
    state["log"].insert(0, [at, title, detail])
    live.write(live.STATE, state)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("step", type=int, choices=range(1, 6))
    p.add_argument("title")
    p.add_argument("detail")
    p.add_argument("next")
    p.add_argument("--done", action="store_true")
    a = p.parse_args()
    update(a.step, a.title, a.detail, a.next, done=a.done)
