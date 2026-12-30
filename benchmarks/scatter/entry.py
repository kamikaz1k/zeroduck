"""One task per invocation. This reference transport uses mounted object directories.

A queue or Lambda event carries only a content key and attempt. Storage
bindings, local scratch and the native program come from the deployment.
"""

import json
import os
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

from native import Partial, image_sha
from r2_pages import Local, check, encode, hexword, integer
from scatter_limits import MAX_ATTEMPTS, MAX_BODY, VERSION
from worker import BLOCK, execute

HERE = Path(__file__).resolve().parent


class Mounted:
    """Read-only tasks and source data, write-once results. No index or catalog."""

    def __init__(self, tasks, data, results):
        self.tasks = Path(tasks)
        self.results = Path(results)
        check(
            self.tasks.is_dir() and self.results.is_dir() and Path(data).is_dir(), "unavailable mounts"
        )
        self.data = Local(data)

    def fetch(self, key):
        with (self.tasks / key).open("rb") as source:
            return source.read(MAX_BODY + 1)

    def span(self, *args):
        return self.data.span(*args)

    def put(self, path, receipt, guard):
        # Publish the complete body under its digest, then return the receipt.
        # A crash can leave an orphan, never a valid receipt for a short object.
        name = receipt["sha"]
        target = self.results / name
        with NamedTemporaryFile(dir=self.results) as out, path.open("rb") as src:
            while raw := src.read(BLOCK):
                guard()
                check(out.write(raw) == len(raw), "short upload")
            out.flush()
            check(image_sha(Path(out.name)) == name, "damaged upload")
            guard()
            try:
                os.link(out.name, target)
            except FileExistsError:
                check(image_sha(target) == name, "conflicting result object")


def invoke(event, storage, image, *, scratch=None, cancelled=lambda: False):
    def guard():
        check(not cancelled(), "task cancelled")

    class Source:
        @staticmethod
        def span(*args):
            guard()
            raw = storage.span(*args)
            guard()
            return raw

    check(
        set(event) == {"version", "key", "attempt"} and event["version"] == VERSION, "delivery version"
    )
    key = hexword(event["key"])
    attempt = integer(event["attempt"], 1, MAX_ATTEMPTS)
    guard()
    payload = storage.fetch(key)
    guard()
    with TemporaryDirectory(prefix="zd-attempt-", dir=scratch) as work:
        output = Path(work) / "body"
        receipt = json.loads(
            execute(Partial(image, guard=guard), Source(), payload, key, attempt, output)
        )
        guard()
        storage.put(output, receipt, guard)
        guard()
        return receipt


def lambda_handler(event, context):
    """Importable handler for a mounted store. No AWS credentials in a job."""
    mounts = Mounted(*(os.environ["ZD_" + s] for s in ("TASKS", "DATA", "RESULTS")))
    return invoke(event, mounts, HERE, cancelled=lambda: context.get_remaining_time_in_millis() <= 1000)


if __name__ == "__main__":
    try:
        body = sys.stdin.buffer.read(4097)
        check(0 < len(body) <= 4096, "delivery size")
        mounts = Mounted(*(os.environ["ZD_" + s] for s in ("TASKS", "DATA", "RESULTS")))
        receipt = invoke(json.loads(body), mounts, HERE)
        sys.stdout.buffer.write(encode(receipt) + b"\n")
    except (KeyError, OSError, ValueError, TypeError, RuntimeError, IndexError, AssertionError) as exc:
        sys.exit(f"Task failed. {exc}")
