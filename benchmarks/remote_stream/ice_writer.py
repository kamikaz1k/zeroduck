"""Single-writer Iceberg v2 -> immutable read-only ZDR1 snapshots.

One SQLite transaction is the writer's checkpoint. It contains no
Parquet payloads. The only thing a reader needs is the exported ticket.
"""

import json
import sqlite3
from collections import Counter
from contextlib import closing
from pathlib import Path
from shutil import disk_usage
from time import monotonic_ns

from ice_catalog import check_snapshot, check_table, parent_of
from ice_index import identity
from r2_pages import (
    MIB,
    check,
    digest,
    encode,
    integer,
    read_ticket,
    seal,
    write_ticket,
)
from stream_ice import Descriptor, descriptors, snapshot_counts
from writer_data import Extract, fingerprint
from writer_limits import DEFAULT_DISK, DEFAULT_RESERVE, MAX_PARENTS
from writer_pages import Pages, Tree

SCHEMA = """
CREATE TABLE IF NOT EXISTS head(one INTEGER PRIMARY KEY CHECK(one=1), snapshot INTEGER NOT NULL, ticket BLOB NOT NULL);
CREATE TABLE IF NOT EXISTS files(id INTEGER PRIMARY KEY,path TEXT NOT NULL UNIQUE,sha TEXT NOT NULL UNIQUE,
    size INTEGER,rows INTEGER,groups INTEGER,signature TEXT NOT NULL,record BLOB NOT NULL);
CREATE TABLE IF NOT EXISTS posts(k INTEGER,id INTEGER,mask INTEGER NOT NULL CHECK(mask<>0),PRIMARY KEY(k,id)) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS reverse_post ON posts(id,k);
CREATE TABLE IF NOT EXISTS must(id INTEGER PRIMARY KEY,mask INTEGER NOT NULL CHECK(mask<>0));
CREATE TABLE IF NOT EXISTS keys(k INTEGER PRIMARY KEY,n INTEGER NOT NULL CHECK(n>=0));
CREATE TRIGGER IF NOT EXISTS key_added AFTER INSERT ON posts BEGIN
    INSERT INTO keys VALUES(new.k,1) ON CONFLICT(k) DO UPDATE SET n=n+1;
END;
CREATE TRIGGER IF NOT EXISTS key_dropped AFTER DELETE ON posts BEGIN
    UPDATE keys SET n=n-1 WHERE k=old.k;
    DELETE FROM keys WHERE k=old.k AND n=0;
END;
CREATE TABLE IF NOT EXISTS ends(sha TEXT PRIMARY KEY,ordinal INTEGER NOT NULL,refs INTEGER NOT NULL CHECK(refs>=0)) WITHOUT ROWID;

CREATE TEMP TABLE events(path TEXT PRIMARY KEY, seq INTEGER,initial INTEGER,live INTEGER,
                          size INTEGER,rows INTEGER,offsets BLOB,sig TEXT);
CREATE TEMP TABLE dirty(id INTEGER PRIMARY KEY);
CREATE TEMP TABLE edits(kind TEXT,k INTEGER,i INTEGER,old,new,PRIMARY KEY(kind,k,i)) WITHOUT ROWID;
"""


def connect(path, disk_mib=DEFAULT_DISK):
    db = sqlite3.connect(path, isolation_level=None, timeout=1)
    try:
        integer(disk_mib, 1, 1 << 28)
        db.executescript("""
            PRAGMA journal_mode=DELETE;
            PRAGMA synchronous=FULL;
            PRAGMA temp_store=FILE;
            PRAGMA mmap_size=0;
            PRAGMA cache_size=-8192;
            PRAGMA temp.cache_size=-4096;
            PRAGMA cache_spill=ON;
        """)
        for name in ("main", "temp"):
            size = db.execute(f"PRAGMA {name}.page_size").fetchone()[0]
            cap = disk_mib * MIB // size
            actual = db.execute(f"PRAGMA {name}.max_page_count={cap}").fetchone()[0]
            check(actual <= cap, "existing publisher state exceeds budget")
        db.executescript(SCHEMA)
        return db
    except BaseException:
        db.close()
        raise


def history(table, base, snap):
    """Notifications are hints. Require the physical parent chain, including skipped commits."""
    if base is None:
        return [snap]
    cur = snap
    steps = []
    while cur is not None and base != cur.snapshot_id:
        check(len(steps) < MAX_PARENTS, "history gap exceeds budget")
        steps.append(cur)
        cur = parent_of(table, cur)
    check(
        cur is not None and cur == table.snapshot_by_id(base),
        "base expired or on another branch",
    )
    return reversed(steps)


def export(path, ticket):
    """Re-export committed state after a lost response. Never repoint a pin."""
    path = Path(path)
    if not path.exists():
        try:
            write_ticket(path, ticket)
        except FileExistsError:
            pass
    check(read_ticket(path) == ticket, "different ticket at this path")


class Writer:
    def __init__(
        self,
        path,
        lake,
        builder,
        folder,
        *,
        disk_mib=DEFAULT_DISK,
        reserve_mib=DEFAULT_RESERVE,
        hook=lambda *a: None,
    ):
        self.path = Path(path)
        self.lake, self.builder, self.folder = lake, builder, folder
        self.disk_mib, self.reserve_mib = disk_mib, integer(reserve_mib, 1)
        self.hook = hook

    def space(self):
        check(
            disk_usage(self.path.parent).free >= self.reserve_mib * MIB,
            "publisher free space reserve",
        )

    def publish(self, table, snapshot=None, *, previous=None):
        """Pin the observed head by default. Explicit snapshots support history tests."""
        start = monotonic_ns()
        snap = (
            table.current_snapshot()
            if snapshot is None
            else table.snapshot_by_id(snapshot)
        )
        check(snap is not None, "unknown target")
        check_table(table)
        check_snapshot(table, snap)
        if snapshot is not None:
            # The optional historical target may be behind the catalog
            # head. A different branch is never a valid replay target.
            history(table, snapshot, table.current_snapshot())
        self.space()
        with closing(connect(self.path, self.disk_mib)) as db:
            self.db = db
            self.c = Counter()
            self.pages = Pages(self.lake, self.c)
            db.execute("BEGIN IMMEDIATE")
            try:
                current = db.execute(
                    "SELECT snapshot,ticket FROM head WHERE one=1"
                ).fetchone()
                base, prior = (
                    (current[0], json.loads(current[1])) if current else (None, None)
                )
                if previous is not None:
                    check(previous == prior, "stale writer checkpoint")
                if prior:
                    i = prior["identity"]
                    check(
                        i["uuid"] == str(table.metadata.table_uuid)
                        and int(i["snapshot"]) == base,
                        "different table",
                    )
                    s = table.snapshot_by_id(base)
                    check(
                        s
                        and i["sequence"] == s.sequence_number
                        and i["manifest"] == digest(s.manifest_list.encode()),
                        "base pin mismatch",
                    )
                root = json.loads(self.pages.read(prior["root"])) if prior else None
                if root:
                    check(
                        root["meta"]["identity"] == prior["identity"]
                        and root["templates"] is None,
                        "bad base root",
                    )
                    check(
                        prior["mode"] == self.lake.mode
                        and prior.get("run") == getattr(self.lake, "run", None),
                        "publisher store differs",
                    )
                    if base == snap.snapshot_id:
                        db.rollback()
                        return prior, dict(self.c, noop=1, ns=monotonic_ns() - start)
                meta = root["meta"] if root else dict(files=0, groups=0, rows=0, size=0)
                self.n, self.groups = meta["files"], meta["groups"]
                self.inventory(table, base, snap, meta)
                self.c["inventory_ns"] = monotonic_ns() - start
                self.hook("inventory", self.c)
                if (
                    root
                    and db.execute(
                        "SELECT count(*) FROM events WHERE live=0 AND initial IS NOT NULL"
                    ).fetchone()[0]
                    == self.n
                ):
                    # Every locator was retired. Rebuild the affected (whole)
                    # tree directly without copying its entire old content
                    # into the sparse edit log. Old readers use immutable pages.
                    self.c["retired"] = self.n
                    self.c["replaced_all"] = 1
                    for name in ("posts", "must", "files", "ends"):
                        db.execute(f"DELETE FROM {name}")
                    check(
                        not db.execute("SELECT 1 FROM keys LIMIT 1").fetchone(),
                        "unbalanced key counts",
                    )
                    root = None
                    self.n = self.groups = 0
                self.update(root is not None)
                self.c["ingest_ns"] = monotonic_ns() - start - self.c["inventory_ns"]
                self.hook("ingest", self.c)
                self.space()
                ticket = self.write_root(table, snap, root)
                self.lake.sync()
                self.hook("sealed", ticket)
                db.execute(
                    "INSERT OR REPLACE INTO head VALUES (1,?,?)",
                    (snap.snapshot_id, encode(ticket)),
                )
                self.space()
                db.commit()
            except BaseException:
                db.rollback()
                raise
            self.c["ns"] = monotonic_ns() - start
            self.c["page_ns"] = (
                self.c["ns"] - self.c["inventory_ns"] - self.c["ingest_ns"]
            )
            self.c["state_bytes"] = self.path.stat().st_size
            self.c["files"], self.c["groups"] = self.n, self.groups
            return ticket, dict(self.c)

    def inventory(self, table, base, target, meta):
        totals = [meta[k] for k in ("files", "rows", "size")]
        first = base is None
        for snap in history(table, base, target):
            self.c["snapshots"] += 1
            for retired, f in descriptors(table, snap, self.c, changes=not first):
                if not self.c["events"] % 4096:
                    self.space()
                self.c["events"] += 1
                # Validate paths even for cancelled additions.
                self.lake.admit(f)
                sig = fingerprint(f)
                if first:
                    check(not retired, "unexpected removal at bootstrap")
                    initial = None
                else:
                    prior = self.db.execute(
                        "SELECT seq,initial,live,sig FROM events WHERE path=?",
                        (f.path,),
                    ).fetchone()
                    if prior is not None:
                        seq, initial, live, old = prior
                        check(
                            seq < snap.sequence_number and sig == old,
                            "duplicate or conflicting commit action",
                        )
                    else:
                        existing = self.db.execute(
                            "SELECT id,signature FROM files WHERE path=?", (f.path,)
                        ).fetchone()
                        initial = existing[0] if existing else None
                        live = existing is not None
                        check(
                            not existing or existing[1] == sig, "changed file identity"
                        )
                    check(bool(live) == retired, "impossible add or removal")
                verb = "INSERT" if first else "INSERT OR REPLACE"
                try:
                    self.db.execute(
                        verb + " INTO events VALUES(?,?,?,?,?,?,?,?)",
                        (
                            f.path,
                            snap.sequence_number,
                            initial,
                            not retired,
                            f.size,
                            f.rows,
                            encode(f.offsets),
                            sig,
                        ),
                    )
                except sqlite3.IntegrityError as exc:
                    raise ValueError("duplicate live file") from exc
                for j, value in enumerate((1, f.rows, f.size)):
                    totals[j] += -value if retired else value
            check(
                tuple(totals) == snapshot_counts(snap), "incomplete committed inventory"
            )
        check(totals[0] > 0, "empty tables require a different reader")

    def capture(self, i, *, after=False):
        if (
            not after
            and not self.db.execute(
                "INSERT OR IGNORE INTO dirty VALUES(?)", (i,)
            ).rowcount
        ):
            return
        col = "new" if after else "old"
        for kind, sql in (
            ("file", "SELECT id,0,record FROM files WHERE id=?"),
            ("post", "SELECT k,id,mask FROM posts INDEXED BY reverse_post WHERE id=?"),
            ("must", "SELECT 0,id,mask FROM must WHERE id=?"),
        ):
            self.db.execute(
                f"""INSERT INTO edits(kind,k,i,{col}) SELECT ?,v.* FROM ({sql}) v WHERE 1
                ON CONFLICT(kind,k,i) DO UPDATE SET {col}=excluded.{col}""",
                (kind, i),
            )

    def update(self, patch):
        db = self.db
        # Fill each hole with the current last file. Descending removal
        # order guarantees a moved survivor is never a later deletion.
        removed = (
            db.execute(
                "SELECT initial,sig FROM events WHERE live=0 AND initial IS NOT NULL ORDER BY initial DESC"
            )
            if patch
            else ()
        )
        for i, sig in removed:
            old = db.execute(
                "SELECT signature,groups FROM files WHERE id=?", (i,)
            ).fetchone()
            check(old and old[0] == sig, "retired file identity")
            self.n -= 1
            self.groups -= old[1]
            self.capture(i)
            if self.n != i:
                self.capture(self.n)
                self.c["moved"] += 1
            for table in ("posts", "must", "files"):
                db.execute(f"DELETE FROM {table} WHERE id=?", (i,))
                if self.n != i:
                    db.execute(f"UPDATE {table} SET id=? WHERE id=?", (i, self.n))
            self.c["retired"] += 1
        new = Extract(db, self.lake, self.builder, self.folder, self.c)
        rows = db.execute(
            "SELECT path,size,rows,offsets FROM events WHERE initial IS NULL AND live=1 ORDER BY rowid"
        )
        for p, size, count, offsets in rows:
            if not self.c["opened"] % 4096:
                self.space()
                self.hook("files", self.c)
            if patch:
                self.capture(self.n)
            f = Descriptor(p, size, count, tuple(json.loads(offsets)))
            new.file(self.n, f)
            self.n += 1
            self.groups += len(f.offsets)
        new.flush()
        check(
            self.c["new_groups"] == self.c["dictionary_groups"] + self.c["fallback"],
            "coverage gap",
        )
        if patch:
            for (i,) in db.execute("SELECT id FROM dirty"):
                self.capture(i, after=True)
                self.c["dirty_slots"] += 1

    def write_root(self, table, snap, prior):
        n, rows, size = snapshot_counts(snap)
        check(n == self.n, "wrong file count")
        trees = []
        for name, kind, sql in (
            ("inventory", "file", "SELECT id,0,record FROM files ORDER BY id"),
            ("hits", "post", "SELECT k,id,mask FROM posts ORDER BY k,id"),
            ("scan", "must", "SELECT 0,id,mask FROM must ORDER BY id"),
        ):
            tree = Tree(self.pages, self.db, "file" if kind == "file" else "post")
            if prior is None:
                values = self.db.execute(sql)
                link = tree.create(((k, i), v) for k, i, v in values)
            else:
                edits = self.db.execute(
                    """SELECT k,i,old,new FROM edits
                   WHERE kind=? AND old IS NOT new ORDER BY k,i""",
                    (kind,),
                )
                link = tree.patch(prior[name], edits)
            trees.append(link)
        ident = dict(
            identity(table, snap), manifest=digest(snap.manifest_list.encode())
        )
        meta = dict(
            identity=ident,
            source=digest(encode([self.c["manifest_sha"], trees])),
            files=n,
            rows=rows,
            size=size,
            groups=self.groups,
        )
        ticket = seal(self.pages, meta, *trees)
        doc = json.loads(self.pages.read(ticket["root"]))
        check(
            doc["meta"] == meta
            and [doc[k] for k in ("inventory", "hits", "scan")] == trees,
            "root readback",
        )
        ticket["mode"] = self.lake.mode
        if self.lake.mode != "disk":
            ticket["run"] = self.lake.run
        return ticket
