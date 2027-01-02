"""Verified local SQL workloads. Every timed run rechecks its complete result."""
import csv
import hashlib
import io
from pathlib import Path
import re

BASE = Path(__file__).resolve().parents[1]
EN = ("zero", "duck", "ice")
RANKS = {"report-Q9-100", "report-Q11-100", "report-Q14-100", "report-Q15-100"}
RANKS |= {"check-visitors", "check-country", "check-minor", "check-pages"}
FULL_RANKS = {"check-os", "check-agent", "check-language", "check-source"}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def file_hash(path):
    with open(path, "rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def relation(names):
    require(names and all("'" not in name for name in names), "invalid input path")
    return "read_parquet([" + ",".join("'" + n + "'" for n in names) + "])"


def cases(work, manifest=None):
    small = str(work / "orders.parquet")
    short = "SELECT COUNT(*), SUM(amount) FROM t WHERE customer_id >= 1000;"
    yield dict(key="startup", suite="probe", paths=[small], sql=short.replace("FROM t", "FROM "+relation([small])),
               template=short, sha=digest(b"3,100\n"))
    ans = {t[0]: t[1] for t in (s.split("\t") for s in (BASE / "sql/cases.tsv").read_text().splitlines())}
    for line in (BASE / "results/sql/archive.tsv").read_text().splitlines():
        name, sql, paths = line.split("\t")
        yield dict(key=name, suite="single", paths=paths.split(), sql=sql, sha=ans[name])
    joins = work / "joins"
    ans = dict(s.split() for s in (BASE / "sql/joins/answers.txt").read_text().splitlines())
    for line in (BASE / "sql/joins/cases.tsv").read_text().splitlines():
        name, kind, dim, sql = line.split("\t")
        base, mask, n = {
            "taxi": (Path("taxi"), "*.parquet", 12), "hits": (Path("hits"), "*.parquet", 100),
            "lineitem": (Path("/tmp/holdout/balanced"), "*.parquet", 12)
        }.get(kind, (joins, kind + "-*.parquet", 10 if kind in ("sf1","sf10") else 8))
        if manifest is None:
            paths = sorted(str(p) for p in base.glob(mask))
        else:
            # Offline replay uses only the pinned file lists, never the
            # untrusted order, dimensions or SQL in a measurement.
            paths = sorted(str(p) for p in manifest if p.parent == base and p.match(mask))
        require(len(paths) == n, f"missing join files {kind}")
        dimension = str(joins / (dim + ".parquet"))
        # The native join takes two pre-bound argv relations. Reference
        # engines bind the exact files directly in the SQL, preserving aliases.
        q = sql.replace("FROM t JOIN", "FROM t t JOIN").replace("JOIN d ON", "JOIN d d ON")
        q = q.replace("FROM t ", "FROM " + relation(paths) + " ").replace("JOIN d ", "JOIN " + relation([dimension]) + " ")
        yield dict(key="join-"+name, suite="join", paths=paths, dimension=dimension, sql=q, template=sql, sha=ans[name])


def additional():
    files = [f"/store/parquet/hits/{i}.parquet" for i in range(92, 100)]
    for line in (BASE / "sql/other.tsv").read_text().splitlines():
        key, sha, sql = line.split("\t")
        require(sql.count(" FROM t") == 1, "ambiguous relation")
        yield dict(key=key, suite="extra", paths=files, sha=sha,
                   sql=sql.replace(" FROM t", " FROM " + relation(files)))


def reader(work):
    # Regular measurements use the shipped CLI. Frozen controls explicitly
    # stage one of the old images and need the original internal ABI.
    native = work / "bin/zeroduck"
    if native.is_file():
        return native
    for variant in ("external", "adaptive", "sparse", "text"):
        current = work / (".build/zeroduck-" + variant)
        if current.is_file():
            return current
    raise ValueError("missing staged ZeroDuck executable")


def command(work, case, engine, cpus):
    sql, paths = case["sql"], case["paths"]
    if engine == "zero":
        image = reader(work)
        query = case["template"] if case["suite"] == "join" else sql
        if image == work / "bin/zeroduck":
            dim = ["--dimension", case["dimension"]] if "dimension" in case else []
            return [str(image), "-q", query, *dim, "--", *paths]
        return [str(image), "--sql", query, "", case.get("dimension", ""), *paths]
    if engine == "duck":
        return duck_args(work,cpus) + ["-c", sql]
    if engine == "ice":
        return ice_args(work,cpus) + ["--mode", "csv", sql]
    raise ValueError(engine)


def duck_args(work, cpus):
    config = (f"SET threads={cpus}; SET memory_limit='3GiB'; "
              f"SET temp_directory='{work}/tmp'; SET max_temp_directory_size='2GiB';")
    return [str(work / "duckdb"), "-batch", "-bail", "-csv", "-noheader", "-nullvalue", "NULL",
            "-no-init", "-cmd", config]


def ice_args(work, cpus):
    return [str(work / "iceblood"), "--no-init", "--workers", str(cpus), "--memory", "3072",
            "--temp", str(work / "tmp")]


def answer(case, data, engine):
    """These outputs are integers, explicit NULL, exact fractions or hex."""
    rows = list(csv.reader(io.StringIO(data.decode("utf-8"), newline=""), strict=True))
    if engine == "ice":
        require(rows, "missing Iceblood CSV header")
        rows = rows[1:]
    require(rows and all(len(r) == len(rows[0]) and r for r in rows), "no or malformed rows")
    for row in rows:
        require(all(re.fullmatch(r"(?:-?[0-9]+(?:/[0-9]+)?|NULL|0x[0-9a-fA-F]*)", s) for s in row), "unexpected cell")
    if case["key"] in RANKS | FULL_RANKS:
        counts = [int(row[-1]) for row in rows]
        require((case["key"] in FULL_RANKS or len(rows) == 10)
                and counts == sorted(counts, reverse=True), "invalid ranking")
        rows.sort(key=lambda row: ",".join(row))
    return digest("".join(",".join(r) + "\n" for r in rows).encode()), len(rows)


def validate(case, data, engine):
    sha, n = answer(case, data, engine)
    require(sha == case["sha"], f"{engine} {case['key']} result mismatch {sha}")
    return sha, n
