"""Build an exact local, read-only mirror of one pinned CELLxGENE dataset.

Only the storage service sees the files. No new R2 access or copies of
the 3.6 GB of local data. The independent reference covers all 45 files.
"""

from contextlib import closing
from hashlib import file_digest, md5
import json
import sqlite3

from cases import CASES
from fleet import disk
from lab import LAB, ROOT
from publish import publish, verify_source
from r2_pages import Blob, Local, check, read_ticket, write_ticket

SOURCE = ROOT.parent / "remote-stream"
LOCAL = ROOT.parent / "census/stage-large1/closed"
CASES14 = ("absent", "rare", "selective")
MIRROR = LAB / "cell"


class Pages(Local):
    def put(self, raw, kind="index"):
        obj = super().put(raw, kind)
        # Match the single-part object ETags recorded by the original capture.
        return Blob(obj.sha, obj.size, '"' + md5(raw, usedforsecurity=False).hexdigest() + '"')


def inputs(live):
    remote = read_ticket(SOURCE / "r2/pin")
    pin = remote if live else read_ticket(MIRROR / "pin")
    ref = json.loads((SOURCE / "reference.json").read_bytes())
    check(
        pin["mode"] == ("R2" if live else "emulator")
        and dict(pin, mode="R2") == remote
        and ref["duckdb"] == "2.0.1"
        and ref["files"] == 45
        and ref["rows"] == 1347714137,
        "expected the CELLxGENE reference",
    )
    for case in CASES14:
        check(ref["cases"][case]["sql"] == CASES[case].sql, "SQL changed")
    return pin, ref["cases"]


def mirror():
    disk()
    folder = SOURCE / "source2"
    db_file = (folder / "verified.sqlite").resolve()
    verify_source(db_file, json.loads((folder / "capture.json").read_bytes()))
    remote = read_ticket(SOURCE / "r2/pin")
    pages = Pages(MIRROR / "pages")
    with closing(sqlite3.connect(db_file.as_uri() + "?mode=ro&immutable=1", uri=True)) as db:
        pin = publish(pages, db)
        check(dict(pin, run=remote["run"], mode="R2") == remote, "changed index")
        rows = db.execute("SELECT sha,size,tag FROM files ORDER BY id").fetchall()
        check(len(rows) == 45 and sum(n for h, n, t in rows) == 3603055378, "changed inventory")
        for h, n, tag in rows:
            obj = Blob(h, n, tag)
            path = LOCAL / obj.sha
            check(not path.is_symlink() and path.stat().st_size == n, "changed data size")
            with path.open("rb") as body:
                check(file_digest(body, "sha256").hexdigest() == h, "changed data file")
        write_ticket(MIRROR / "inventory", rows)
        write_ticket(MIRROR / "pin", dict(remote, mode="emulator"))
        print("Verified 45 Parquet hashes and the exact index root", flush=True)


if __name__ == "__main__":
    mirror()
