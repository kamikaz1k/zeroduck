"""Independent controls for capture bounds, damaged inputs and retained snapshots."""

from decimal import Decimal
import json
import struct

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

from fixtures import WORK, LO, HI, FAR, LARGE, SEED, capture_frame, require
from pages import PAIR, complete


def boundaries(folder):
    folder.mkdir(exist_ok=True)
    rng = np.random.default_rng(SEED)
    count = 0
    with (folder / "good.frames").open("wb") as frames, (folder / "good.want").open("wb") as want:

        def add(values):
            nonlocal count
            frame, unique = capture_frame(values)
            frames.write(frame)
            want.write(struct.pack("<I4s", 4 + unique.nbytes, b"ZDK2") + unique.tobytes())
            count += 1

        add(pa.array([], type=pa.int64()))
        add(pa.array([None] * 129, type=pa.int64()))
        sentinels = [LO, HI, -1, 0, 1, -(2**32), 15, LARGE, FAR]
        add(pa.array(sentinels + [None] + sentinels[::-1]))
        for n in [1, 2, 7, 8, 9, 15, 16, 17, 63, 64, 65, 4095, 4096, 4097, 65536, 122880, 131072]:
            values = rng.integers(LO, HI, size=n, dtype="int64")
            add(pa.array(values, mask=rng.random(n) < 0.2))
        full = np.arange(131072, dtype="int64") * 2**32 + 15
        add(pa.array(full))
        add(pa.array(np.tile(full[::-1], 8)))
    bad = {
        "rows": struct.pack("<II", 1048577, 0),
        "count": struct.pack("<II", 131073, 0) + np.arange(131073, dtype="<i8").tobytes(),
        "bitmap": struct.pack("<II", 8, 2),
        "partial": struct.pack("<IIq", 1, 1, 15),
        "header": b"\x01\x00\x00",
        "column": struct.pack("<II", 1, 0) + bytes(7),
    }
    for name, data in bad.items():
        (folder / (name + ".invalid")).write_bytes(data)
    # Verify the complete empty and all-null groups using the native backfill too.
    for name, values in (("empty", []), ("nulls", [None] * 64), ("overflow", list(range(131073)))):
        pq.write_table(
            pa.table({"l_partkey": pa.array(values, type=pa.int64())}),
            folder / (name + ".parquet"),
            row_group_size=140000,
            compression="snappy",
            use_dictionary=False,
        )
    return dict(good=count, bad=len(bad), rows=1048576, distinct=131072)


def updates(folder):
    # Four permanent files ensure the old mask is nonempty. Replace one
    # of slots 4..7 on each commit. The arriving key did not exist in that
    # slot before. Reusing the old mask would omit exactly one new match.
    folder.mkdir(exist_ok=True)
    keys = (15, LARGE, FAR, -4294967281)
    totals = {}
    sets = []
    for i in range(64):
        f = WORK / "wide" / f"{i:02}.parquet"
        table = pq.read_table(f)
        k = table.column("l_partkey").combine_chunks()
        _, values = capture_frame(k)
        sets.append(values)
        totals[i] = {key: Decimal(0) for key in keys}
        for row in table.filter(pa.compute.is_in(k, value_set=pa.array(keys))).to_pylist():
            totals[i][row["l_partkey"]] += row["l_extendedprice"]
        require(sum(v > 0 for v in totals[i].values()) == 1)
    slots = list(range(8))
    state = {}
    changes = 0
    size = 0
    records = 0
    previous = None
    saved = []
    with (folder / "versions.tsv").open("w") as cases:
        for version in range(57):
            if version:
                new_file = version + 7
                # Change which key arrives in a given slot on each round.
                slot = 4 + ((new_file + 1 + (version - 1) // 4) % 4)
                old_file = slots[slot]
                key = keys[new_file % 4]
                if old_file % 4 == new_file % 4:
                    slot = next(j for j in range(4, 8) if slots[j] % 4 != new_file % 4)
                    old_file = slots[slot]
                require(totals[new_file][key] > 0 and totals[old_file][key] == 0)
                slots[slot] = new_file
                updated = [slot]
                changes += 1
            else:
                updated = range(8)
            for j in updated:
                if version:
                    for k in sets[old_file].tolist():
                        state[k] &= ~(1 << j)
                        if not state[k]:
                            del state[k]
                for k in sets[slots[j]].tolist():
                    state[k] = state.get(k, 0) | (1 << j)
            current = np.array(sorted(state.items()), dtype=PAIR)
            for j, i in enumerate(slots):
                require(np.array_equal(current["key"][(current["mask"] >> j) & 1 != 0], sets[i]))
            token = f"hold{version:04d}"
            path = folder / (token + ".zdt")
            pin = int.from_bytes(token.encode(), "little")
            info = complete(path, current, 8, pin)
            size += info["bytes"]
            records += len(current)

            def oracle(files, value):
                prices = [totals[i][value] for i in files if totals[i][value]]
                return f"{len(prices)},{sum(prices):.2f}"

            if previous is not None:
                before = oracle(previous, key)
                after = oracle(slots, key)
                require(before != after and not before.startswith("0,"))

                def spec(files):
                    return ",".join(f"{i:02}" for i in files)

                print(
                    f"hold{version - 1:04d}",
                    token,
                    key,
                    spec(previous),
                    spec(slots),
                    before,
                    after,
                    file=cases,
                    sep="\t",
                )
            saved.append((token, info["digest"]))
            previous = slots.copy()
    # Replay the first version after all replacements and check every
    # immutable artifact's identity again in the guest.
    (folder / "pins").write_text("".join(f"{h}  {token}.zdt\n" for token, h in saved))
    return dict(
        commits=changes,
        versions=len(saved),
        files_per_pin=8,
        records_verified=records,
        test_packs_bytes=size,
        expected_sql=4 * changes + 1,
    )


def main():
    out = WORK / "bounds"
    report = boundaries(out)
    report["updates"] = updates(WORK / "changes")
    (WORK / "bounds.json").write_text(json.dumps(report, indent=2) + "\n")
    print(report, flush=True)


if __name__ == "__main__":
    main()
