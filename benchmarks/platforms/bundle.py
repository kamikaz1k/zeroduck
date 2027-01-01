"""Reproducible ARM64 worker package. The benchmark image can add a DuckDB control."""

import argparse
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from exchange_wire import DUCK_SHA
from native import Partial, Zero, image_sha
from package import BENCH, stage
from r2_pages import check

BASE = "public.ecr.aws/lambda/python@sha256:52dd585ea7dcaf2f13d7fc3c8413472c9afac1747dd56177e37bdaa94852c23a"
EXTRA = (
    "elastic/envelope.py",
    "elastic/exchange_wire.py",
    "platforms/remote_worker.py",
    "platforms/ranged.py",
    "platforms/pod.py",
)


DRIVER = (
    "platforms/pool_cli.py",
    "platforms/supervise.py",
    "platforms/endpoints.py",
    "platforms/lambda_api.py",
    "platforms/sizing.py",
    "platforms/shared.py",
    "platforms/pool_budget.py",
    "elastic/query_job.py",
    "elastic/attached.py",
    "elastic/objects.py",
    "elastic/journal.py",
    "elastic/fleet.py",
    "scatter/space.py",
    "scatter/package.py",
    "scatter/coordinator.py",
    "remote_stream/query.py",
    "scatter/duck_control.py",
    "remote_stream/cases.py",
)


def assemble(out, *, controls=False, coordinator=False, exchange=False, analytics=False):
    stage(out)
    check(
        image_sha(out / "partial") == Partial.binary_sha, "unexpected ZeroLang worker"
    )
    names = list(EXTRA)
    if analytics:
        import sys

        sys.path.insert(0, str(BENCH / "analytics"))
        try:
            from qa_native import IMAGES, verify
        finally:
            sys.path.pop(0)
        source = BENCH.parent / ".build/vm-input/analytics"
        verify(source)
        for filename in IMAGES:
            shutil.copyfile(source / filename, out / filename)
        names += ["analytics/qa_" + n + ".py" for n in ("wire", "native", "index", "worker", "batches", "layout")]
        if coordinator:
            names += ["analytics/qa_driver.py", "analytics/qa_cli.py", "analytics/qa_join.py"]
        if controls:
            names += ["analytics/qa_control.py", "analytics/qa_cases.py", "analytics/qa_profile.py"]
    if coordinator:
        names += list(DRIVER)
    if exchange:
        from relation_ops import ORDERED_SHA, Kernel
        from peer_spill import External
        from route_wire import ROUTE_SHA

        names += [
            "platforms/route_wire.py",
            "platforms/peer_spill.py",
            "platforms/rounds.py",
            "platforms/relation_ops.py",
            "platforms/exchange_node.py",
            "remote_stream/cases.py",
        ]
        if coordinator:
            names += [
                "platforms/exchange_driver.py",
                "platforms/membership.py",
                "platforms/reader_retry.py",
                "platforms/relation_driver.py",
                "platforms/round_driver.py",
                "platforms/peer_query.py",
            ]
        else:
            names += ["platforms/peer_worker.py"]
        for name, sha in (
            ("route", ROUTE_SHA),
            ("ordered", ORDERED_SHA),
            ("relations", Kernel.sha),
            ("external", External.sha),
        ):
            source = BENCH.parent / ".build/vm-input/remote" / name
            check(image_sha(source) == sha, "unexpected exchange image")
            shutil.copyfile(source, out / name)
    if coordinator or exchange:
        for name, sha in Zero.coordinator_files.items():
            source = BENCH.parent / ".build/vm-input/remote" / name
            check(image_sha(source) == sha, "unexpected coordinator file")
            shutil.copyfile(source, out / name)
    if controls:
        if exchange and not coordinator:
            names += ["platforms/peer_control.py"]
        if not coordinator:
            names += ["scatter/duck_control.py", "remote_stream/cases.py"]
        db = BENCH.parent / ".build/elastic/duckdb"
        check(image_sha(db) == DUCK_SHA, "missing benchmark CLI")
        shutil.copyfile(db, out / "duckdb")
    for name in dict.fromkeys(names):
        shutil.copyfile(BENCH / name, out / Path(name).name)
    sums = []
    for path in sorted(out.iterdir()):
        if path.name != "SHA256SUMS":
            sums.append(f"{image_sha(path)}  {path.name}\n")
    (out / "SHA256SUMS").write_text("".join(sums))
    for path in out.iterdir():
        path.chmod(
            0o755
            if path.name
            in (
                "partial",
                "duckdb",
                "plan",
                "gather",
                "route",
                "ordered",
                "relations",
                "external",
                "qa-bind",
                "qa-exec",
                "qa-route",
            )
            else 0o644
        )
    return image_sha(out / "SHA256SUMS")


def package(path):
    with TemporaryDirectory() as root:
        app = Path(root) / "app"
        assemble(app)
        with ZipFile(path, "x") as archive:
            for item in sorted(app.iterdir()):
                info = ZipInfo(item.name)
                info.create_system = 3
                info.external_attr = (item.stat().st_mode & 0xFFFF) << 16
                archive.writestr(info, item.read_bytes(), compress_type=ZIP_DEFLATED)


def docker_context(out, *, controls=False, coordinator=False, exchange=False, analytics=False):
    out.mkdir()
    fingerprint = assemble(
        out / "app", controls=controls, coordinator=coordinator, exchange=exchange, analytics=analytics
    )
    entry = "qa_cli.py" if analytics else "pool_cli.py"
    command = (
        f'ENTRYPOINT ["/var/lang/bin/python","-B","/var/task/{entry}","--native-dir","/var/task"]\n'
        if coordinator
        else 'CMD ["remote_worker.handler"]\n'
    )
    (out / "Dockerfile").write_text(
        f"FROM {BASE}\nENV PYTHONDONTWRITEBYTECODE=1 HOME=/tmp\nCOPY app/ /var/task/\n"
        + command
    )
    return fingerprint


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument(
        "--docker",
        action="store_true",
        help="Write a Docker build directory instead of a Lambda ZIP",
    )
    parser.add_argument(
        "--coordinator", action="store_true", help="Build a Linux ARM64 driver context"
    )
    parser.add_argument(
        "--exchange",
        action="store_true",
        help="Include the dedicated peer exchange for Linux containers",
    )
    parser.add_argument("--analytics", action="store_true", help="Include pinned ZQA1 analytical SQL")
    args = parser.parse_args()
    if args.analytics and not (args.docker or args.coordinator):
        parser.error("analytical SQL currently requires a container image")
    if args.exchange and not (args.docker or args.coordinator):
        parser.error("peer exchange requires a container image")
    if args.docker or args.coordinator:
        docker_context(args.out, coordinator=args.coordinator, exchange=args.exchange, analytics=args.analytics)
    else:
        package(args.out)
