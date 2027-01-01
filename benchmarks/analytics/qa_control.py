"""Private comparison only. No user-supplied SQL reaches the control."""

import base64
import os
from pathlib import Path

from duck_control import db_args, relation
from project_footer import Groups
from qa_cases import ALL_CASES as CASES
from qa_native import Stream
from qa_wire import BLOCK
from r2_pages import MIB, check


def named(label, sql):
    case = CASES[label]
    check(case.sql == sql, "not an allowlisted comparison")
    return case


def command(root, query, scratch, work):
    from remote_worker import control_binary

    control_binary(Path(root))
    args = db_args(Path(root) / "duckdb", query, threads=1, scratch=scratch // MIB, work=work)
    args[args.index("-nullvalue") + 1] = "__NULL__"
    return args


class CLI(Stream):
    """Use the same pipe, deadline, backpressure and output safeguards."""

    terminator = b""

    def __init__(self, root, query, folder, scratch, output, deadline, cancelled=None):
        super().__init__(
            root,
            bytes(BLOCK),
            2,
            capacity=2,
            scratch=scratch,
            output=output,
            folder=folder,
            deadline=deadline,
            cancelled=cancelled,
        )
        self.argv = command(root, query, scratch, folder)

    def command(self):
        return self.argv, (), b""

    def partial(self, data):
        self.send(data)


def partial(root, work, settings, groups, deadline, cancelled):
    case = named(settings["control"], settings["sql"])
    _, ref, footer, counts, selected = settings["task"]
    check(isinstance(footer, str), "historical control requires an unsliced footer")
    projected = Groups(base64.b64decode(footer), counts).choose([j for j, _ in selected])
    path = work / "input.parquet"
    staged = 0
    with path.open("xb", buffering=0) as file:

        def put(at, data):
            nonlocal staged
            check(os.pwrite(file.fileno(), data, at) == len(data), "short control projection")
            staged += len(data)

        put(0, b"PAR1")
        for _, _, chunks in groups:
            for _, part, data in chunks:
                put(part[0], data)
        put(ref[1] - len(projected), projected)
        used = os.fstat(file.fileno()).st_blocks * 512
    left = settings["scratch"] - max(staged, used)
    check(left >= 0, "projected file exceeds local scratch")
    sql = case.map_sql(relation([path]))
    with CLI(root, sql, work, left, settings["output"], deadline, cancelled) as process:
        # Stock CLI does not report temporary spill writes. Logical stage
        # bytes are separate. The Linux lab also reads backing block I/O.
        return process.finish(), 0, staged


def merge(root, folder, label, sql, scratch, output, deadline):
    return CLI(root, named(label, sql).merge_sql, folder, scratch, output, deadline)
