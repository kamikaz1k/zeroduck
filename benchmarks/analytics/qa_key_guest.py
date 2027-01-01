"""Compare every group with DuckDB at both native stages, including overflow."""

import json
import struct
import tempfile
from pathlib import Path
from time import monotonic

from qa_native import Stream, bind
from qa_oracle import compare, parse
from qa_wire import frame, routing, schema


def main(root, folder):
    count = 0
    with tempfile.TemporaryDirectory() as work:

        def stream(mode, capacity):
            return Stream(
                root,
                plan,
                mode,
                capacity=capacity,
                scratch=24 << 20,
                output=8 << 20,
                folder=work,
                deadline=monotonic() + 20,
            )

        for large, fixture in enumerate(
            json.loads((folder / "keys.json").read_bytes())
        ):
            header = schema("t", fixture["fields"], 1)
            for case in fixture["cases"]:
                plan = bind(root, header, case["sql"], monotonic() + 5)
                ids, _ = routing(plan)
                # Every local and partial record must keep the existing wire
                # format. No reference can outlive the worker that assigned it.
                stride = struct.unpack_from("<Q", plan, 96)[0]
                keys = struct.unpack_from("<Q", plan, 24)[0]
                # Four keys produce more than 256 runs at capacity 8.
                # Exercise both sides of the run consolidation threshold.
                trials = (
                    [(32768, False), (8192, True)]
                    if large
                    else [(1024, False), (8, True)]
                )
                if keys == 4:
                    trials.append((16, True))
                for cap, reverse in trials:
                    files = fixture["files"]
                    with stream(2, cap) as merge:
                        for name, groups in reversed(files) if reverse else files:
                            raw = (folder / name).read_bytes()
                            with stream(1, cap) as scan:
                                for n, chunks in groups:
                                    cells = [(i, chunks[i - 1]) for i in ids]
                                    scan.send(
                                        frame(
                                            n,
                                            [
                                                (i, c, raw[c[0] : c[1]])
                                                for i, c in cells
                                            ],
                                        )
                                    )
                                result = scan.finish()
                                assert result and len(result) % stride == 0
                                for k in range(keys):
                                    assert all(
                                        struct.unpack_from("<Q", result, p)[0] <= 57
                                        for p in range(k * 64, len(result), stride)
                                    )
                                if large:
                                    assert scan.spill
                            merge.partial(result)
                        actual = parse(merge.finish(), case["types"])
                        compare(actual, case)
                        if keys == 4 and cap == 8:
                            assert merge.spill > 256 * 8 * stride
                        if large:
                            assert merge.spill and len(actual) == 32771
                        count += 1
        # A worker cannot submit the private dictionary marker to the merger.
        assert stride == 96
        with stream(2, 32) as merge:
            merge.partial(struct.pack("<QQ", 64, 1) + bytes(80))
            try:
                merge.finish()
            except ValueError as exc:
                assert "rejected" in str(exc), exc
            else:
                raise AssertionError("untrusted dictionary reference accepted")
        def tag(number, length):
            return struct.pack("<QQ", number, length) + bytes(80)

        # A sender can never pass its own memory addresses to the merger.
        # A following worker must not complete the previous one's label.
        plan = bind(root, schema("t", [("s", "string")], 1),
                    "select s,count(*) from t group by 1", monotonic() + 5)
        for parts in [
            [tag(59, 81)], [tag(59, 0)], [tag(58, 57)], [tag(58, 2**64 - 1)],
            [tag(59, 57)], [tag(59, 57), tag(60, 0), tag(58, 57)],
            [tag(59, 57), tag(58, 56)], [tag(59, 57), tag(58, 58)],
            [tag(59, 58), tag(58, 57)], [tag(59, 57), tag(1, 0)],
        ]:
            with stream(2, 32) as merge:
                try:
                    for part in parts:
                        merge.partial(part)
                    merge.finish()
                except ValueError as exc:
                    assert "rejected" in str(exc) and not merge.data, exc
                else:
                    raise AssertionError("invalid long label sequence accepted")
        assert not list(Path(work).iterdir())
    assert count == 25
    print(
        count,
        "key comparisons, reordered dictionaries, 32,771 groups, spill and marker rejection",
    )


if __name__ == "__main__":
    import sys

    main(*map(Path, sys.argv[1:]))
