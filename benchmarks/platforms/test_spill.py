"""Offline tests of local run visibility, bounded output and failure handling."""

import errno
import os
import sys
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory, TemporaryFile
from types import SimpleNamespace
from unittest import TestCase, main
from unittest.mock import patch
from zlib import compress, error as CompressionError

HERE = Path(__file__).resolve().parent
sys.path[:0] = [
    str(HERE.parent / p) for p in ("elastic", "scatter", "remote_stream", "movielens")
]
from direct_lab import block_io, check_host
from direct_node import LocalConsumer
from exchange_node import Pieces, StateGone
from external_evidence import inspect, read
from external_matrix import KEY, LARGE, SUITES, WIDTH
from peer_spill import (
    BLOCK,
    PAD,
    External,
    LocalRun,
    PacedFile,
    Reply,
    configuration,
    location,
    merge_limit,
    receive,
    run_limit,
    scratch_mib,
)
from pool_cli import prepare, parser
from r2_pages import MIB, digest, encode
from route_wire import MAX_OWNER, MAX_RANK, address
from rounds import fold, split
from test_rounds import piece, packet


class Instruments(TestCase):
    @patch("direct_lab.sys.platform", "darwin")
    @patch("direct_lab.os.cpu_count", return_value=4)
    @patch("direct_lab.os.getloadavg", return_value=(1, 2, 3))
    @patch("direct_lab.subprocess.check_output")
    @patch("direct_lab.sleep")
    def test_host_pressure(self, rest, pressure, load, cpus):
        pressure.return_value = "1"
        self.assertEqual(check_host(), 0)
        rest.assert_not_called()
        load.return_value = (8, 1, 1)
        with self.assertRaises(ValueError):
            check_host()
        load.return_value = (1, 2, 3)
        pressure.return_value = "2"
        with self.assertRaises(ValueError):
            check_host()
        with patch("builtins.print"):
            pressure.side_effect = ["2", "1"]
            self.assertEqual(check_host(cooldown=3), 8)
            pressure.side_effect = None
            with self.assertRaises(ValueError):
                check_host(cooldown=3)
        pressure.return_value = "4"
        with self.assertRaises(ValueError):
            check_host(cooldown=3)
        self.assertEqual(sum(c.args[0] for c in rest.call_args_list), 8 + 63 + 3)
        with self.assertRaises(ValueError):
            check_host(cooldown=61)

    def test_measure_top_level_disk_once(self):
        stats = (
            "254:1 wbytes=1024 rbytes=2048 rios=2\n"
            "254:10 wbytes=3000 rbytes=1000\n"
            "254:0 wbytes=4096 rbytes=8192 dbytes=0 wios=1\n"
        )
        self.assertEqual(block_io(stats, "254:0"), (8192, 4096))
        self.assertEqual(block_io(stats, "254:1"), (2048, 1024))
        self.assertEqual(block_io(stats, "8:0"), (0, 0))
        for bad in [
            stats + stats,
            "254:0 rbytes=128",
            "254:0 wbytes=-1 rbytes=0",
            "254:0 wbytes=0 rbytes=0 rbytes=0",
            "254:0 wbytes=0 rbytes=0 ?",
        ]:
            with self.assertRaises(ValueError):
                block_io(bad, "254:0")
        for invalid in ("", "254", "254:0\n254:1", "254:0:1"):
            with self.assertRaises(ValueError):
                block_io(stats, invalid)

    def test_delivery_commits_entire_answer(self):
        client = LocalConsumer()
        self.assertEqual(client.receipt(dict(bytes=0, sha=digest(b"")))["blocks"], 0)
        for bad in (b"", bytes(BLOCK + 1)):
            with self.assertRaises(ValueError):
                client.write(bad)
        raw = bytes(BLOCK) + b"END\n"
        self.assertEqual(client.write(raw[:BLOCK]), BLOCK)
        answer = dict(bytes=len(raw), sha=digest(raw))
        with self.assertRaises(ValueError):
            client.receipt(answer)
        self.assertEqual(client.write(raw[BLOCK:]), 4)
        self.assertEqual(
            client.receipt(answer), dict(size=len(raw), sha=digest(raw), blocks=2, peak=BLOCK)
        )
        with self.assertRaises(ValueError):
            client.receipt(dict(answer, sha=digest(raw[::-1])))


class Archive(TestCase):
    def test_synthetic_answers_without_either_sql_engine(self):
        # Each file adds a distinct consecutive range, a shared INT_MIN, a
        # NULL and a filtered-out value. Both snapshots start at the same ID.
        first = -(LARGE // 2) * WIDTH
        minimum = -(1 << 31)

        def expected(case):
            left, right = int(case.src), int(case.other or case.src)
            self.assertEqual(case.key, KEY)
            self.assertIn(case.op, (1, 2, 13, 14, 15))
            if case.op >= 13:
                self.assertEqual(case.right, KEY)
            if case.op in (1, 13):
                yield f"{min(left, right) * WIDTH + 1}\n".encode()
            elif case.op == 2:
                yield f"{minimum}\n".encode()
                end = first + left * WIDTH
                for i in range(first, end, 8192):
                    values = range(i, min(end, i + 8192))
                    yield ("\n".join(map(str, values)) + "\n").encode()
                yield b"NULL\n"
            else:
                # The shared key has one match per pair of files. All
                # remaining keys tie at one, so smaller signed IDs win.
                yield f"{minimum},{left * right}\n".encode()
                for value in range(first, first + case.k - 1):
                    yield f"{value},1\n".encode()

        total = 0
        for study, cases in SUITES.items():
            results = read(study)["rows"]
            for name, case in cases.items():
                if case.src == "cells-45":
                    continue
                with self.subTest(name=name):
                    sha = sha256()
                    size = rows = 0
                    for chunk in expected(case):
                        sha.update(chunk)
                        size += len(chunk)
                        rows += chunk.count(b"\n")
                    matching = [r for r in results if r["name"] == name]
                    self.assertEqual(len(matching), 2 * case.repeats)
                    for result in matching:
                        answer, client = result["answer"], result["delivered"]
                        self.assertEqual(answer["rows"], rows)
                        self.assertEqual((answer["sha"], answer["bytes"]), (sha.hexdigest(), size))
                        self.assertEqual((client["sha"], client["size"]), (sha.hexdigest(), size))
                        total += 1
        self.assertEqual(total, 72)

    def test_incomplete_pressure_and_corruption(self):
        original = read("smoke")
        self.assertEqual(len(inspect(original, "smoke")), 5)
        for field in (
            "row",
            "volume",
            "peak",
            "cap",
            "block",
            "upload",
            "delivery",
            "slot",
            "answer",
            "network",
        ):
            with self.subTest(field=field), self.assertRaises(ValueError):
                data = read("smoke")
                r = data["rows"][0]
                if field == "row":
                    data["rows"].pop()
                elif field == "volume":
                    data["nodes"]["spill_volumes"] = "unknown"
                elif field == "peak":
                    data["nodes"]["peak_kib"][1] += 262145
                elif field == "cap":
                    r["exchange"]["run_limit"] += 1
                elif field == "block":
                    r["block_io"][0]["written"] += 1
                elif field == "upload":
                    r["traffic"]["data"]["put"] += 1
                elif field == "delivery":
                    r["delivered"]["blocks"] += 1
                elif field == "slot":
                    r["exchange"]["owners"][0]["slot"] = 3
                elif field == "answer":
                    r["answer"]["sha"] = "0" * 64
                elif field == "network":
                    r["interfaces"].pop()
                inspect(data, "smoke")


class Budget(TestCase):
    def test_storage_profile(self):
        self.assertEqual(run_limit({}), MAX_OWNER)
        self.assertEqual(merge_limit({}), MAX_RANK)
        for n in [192, 193, 384, 3071, 3072]:
            plan = dict(disk=configuration(n), relation={})
            self.assertEqual(run_limit(plan), merge_limit(plan))
            shard = run_limit(plan) + PAD
            self.assertLessEqual(4 * shard + scratch_mib(plan) * MIB, n * MIB)
            self.assertLessEqual(shard, 512 * MIB)
            self.assertGreater(run_limit(plan), MAX_OWNER)
            plan["disk"]["image"] = "0" * 64
            with self.assertRaises(ValueError):
                run_limit(plan)
        self.assertEqual(configuration(192)["image"], External.sha)
        for n in (191, 3073, True, 192.0, "3072"):
            with self.assertRaises(ValueError):
                configuration(n)

    def test_deployment_permissions(self):
        plan = dict(disk=configuration(192), relation={})
        with (
            TemporaryDirectory() as tmp,
            patch.dict(os.environ, {}, clear=True),
            patch("peer_spill.disk_usage", return_value=SimpleNamespace(free=256 * MIB)) as usage,
        ):
            self.assertIsNone(location({}))
            with self.assertRaises(ValueError):
                location(plan)
            os.environ.update(ZERODUCK_PEER_DIR=tmp, ZERODUCK_PEER_MIB="191")
            with self.assertRaises(ValueError):
                location(plan)
            os.environ["ZERODUCK_PEER_MIB"] = "192"
            self.assertEqual(location(plan), Path(tmp))
            os.chmod(tmp, 0o750)
            with self.assertRaises(ValueError):
                location(plan)
            os.chmod(tmp, 0o700)
            usage.return_value.free -= 1
            with self.assertRaises(ValueError):
                location(plan)
            os.environ["ZERODUCK_PEER_DIR"] = "."
            with self.assertRaises(ValueError):
                location(plan)

    def test_cli_opt_in(self):
        with TemporaryDirectory() as folder:
            pin = Path(folder) / "pin"
            pin.write_bytes(encode(dict(mode="emulator", format="ZDR1")))
            cfg = dict(origin=dict(mode="emulator"), dedicated_peers=True)
            args = [
                "--worker-pool",
                "cfg",
                "--native-dir",
                folder,
                "--pin",
                str(pin),
                "-q",
                "SELECT 1",
                "--reducers",
                "2",
            ]

            def run(*flags):
                return prepare(parser().parse_args(args + list(flags)), cfg, 4)[0]

            self.assertNotIn("peer_disk_mib", run("--distributed-sql"))
            with self.assertRaises(ValueError):
                run("--peer-disk-mib", "192")
            for bad in ("191", "3073"):
                with self.assertRaises(ValueError):
                    run("--distributed-sql", "--peer-disk-mib", bad)
            spec = run("--distributed-sql", "--peer-disk-mib", "3072", "--result-mib", "256")
            self.assertEqual((spec["peer_disk_mib"], spec["options"]["result_mib"]), (3072, 256))
            self.assertNotIn("peer_replay", spec)
            self.assertNotIn("path", spec)

    def test_writeback_errors_abort(self):
        func = "os.fdatasync" if hasattr(os, "fdatasync") else "os.fsync"
        with (
            patch("peer_spill.WRITE_WINDOW", 16),
            patch(func) as sync,
            PacedFile(TemporaryFile()) as f,
        ):
            f.write(b"abcd")
            sync.assert_not_called()
            f.write(bytes(12))
            sync.assert_called_once_with(f.fileno())
            sync.side_effect = OSError("disk full")
            with self.assertRaises(OSError):
                f.write(bytes(16))


class Retention(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def runfile(self, raw=b"abc"):
        f = LocalRun(self.root, len(raw))
        self.addCleanup(f.close)
        f.write(raw)
        rec = f.seal()
        self.assertEqual(list(self.root.iterdir()), [])
        return f, rec

    def test_opaque_commits_and_corruption(self):
        f, rec = self.runfile(b"ab" * BLOCK)
        with self.assertRaises(ValueError):
            f.write(b"")
        with self.assertRaises(ValueError):
            f.verify(dict(rec, hash="f" * 64))
        self.assertEqual(b"".join(f.verify(rec).blocks()), b"ab" * BLOCK)
        os.pwrite(f.file.fileno(), b"z", 0)
        with self.assertRaises(ValueError):
            list(f.blocks())
        os.ftruncate(f.file.fileno(), 20)
        with self.assertRaises(ValueError):
            list(f.blocks())

    def test_header_and_short_file(self):
        f = LocalRun(self.root, 100)
        self.addCleanup(f.close)
        f.write(bytes(48) + bytes(52))
        with self.assertRaises(ValueError):
            f.write(b"x")
        with self.assertRaises(ValueError):
            list(f.blocks())
        with self.assertRaises(ValueError):
            f.put_header(b"x", lambda: None)
        f.put_header(b"Z" * 48, lambda: None)
        self.assertEqual(f.seal()["sha"], digest(b"Z" * 48 + bytes(52)))
        with self.assertRaises(ValueError):
            f.put_header(bytes(48), lambda: None)

    def test_late_disk_full_rolls_back_both_join_inputs(self):
        # Fail the second local file after its partner's successful seal.
        q = packet()
        q.update(tasks=2, counts=[1, 1], parts=[piece(1, 0), piece(1, 1)])
        q["plan"].update(disk=configuration(192), groups=256)
        staged = []

        def write_run(*args, **kwargs):
            dest = args[9]
            staged.append(dest)
            dest.write(bytes(48))
            if len(staged) == 2:
                self.assertIsNotNone(staged[0].part)
                raise OSError(errno.ENOSPC, "test volume full")
            return {"consumed": 1}, 48, {"rc": 0}

        engine = SimpleNamespace(name="zero", binaries=self.root)
        with (
            patch("native.image_sha", return_value=q["plan"]["relation"]["ordered"]),
            patch("rounds.ordered", side_effect=write_run),
            self.assertRaises(OSError) as err,
        ):
            fold(q, engine, split(q), lambda x: x, self.root, lambda: None)
        self.assertEqual(err.exception.errno, errno.ENOSPC)
        self.assertEqual(len(staged), 2)
        self.assertTrue(all(f.file.closed for f in staged))
        self.assertEqual(list(self.root.iterdir()), [])

    def test_disk_budget_is_shared_across_skewed_join(self):
        q = packet()
        q.update(tasks=2, counts=[1, 1], parts=[])
        q["plan"]["disk"] = configuration(192)
        limit = run_limit(q["plan"])
        for side, n in enumerate((limit - 48, 48)):
            q["parts"].append(
                dict(
                    size=n,
                    wire=n,
                    first=1,
                    through=1,
                    request="a" * 64,
                    side=side,
                    owner=0,
                    source=0,
                    sha="c" * 64,
                    hash="c" * 64,
                )
            )
        self.assertEqual([len(p) for p in split(q)], [1, 1])
        q["parts"][0].update(size=limit - 32, wire=limit - 32)
        with self.assertRaisesRegex(ValueError, "combined prefix budget"):
            split(q)
        q["parts"][0].update(size=limit - 48, wire=limit - 48, hash="d" * 64)
        with self.assertRaisesRegex(ValueError, "disk run encoding"):
            split(q)

    def test_expiry_clears_both_generations(self):
        p, scope = Pieces(0), "d" * 64
        first, rec = self.runfile()
        key = address(scope, rec)
        ack = dict(prefixes=[rec], request="req1")
        p.prepare(scope, 0, {key: first}, ack, disk_limit=32)
        self.assertEqual(p.retry(scope, 0, "req1"), ack)
        token = p.trim(scope, 0, [key])
        self.assertEqual(p.trim(scope, 0, [key]), token)
        self.assertEqual(p.read(scope, [key], local=True), [first])
        with self.assertRaises(ValueError):
            p.read(scope, [key])
        nextfile, rec2 = self.runfile(b"def")
        p.prepare(
            scope,
            1,
            {address(scope, rec2): nextfile},
            dict(prefixes=[rec2], request="req2"),
            disk_limit=32,
        )
        p.clear("other")
        self.assertFalse(first.file.closed or nextfile.file.closed)
        p.expires = 0
        p.expire()
        self.assertTrue(first.file.closed and nextfile.file.closed)
        with self.assertRaises(StateGone):
            p.read(scope, [key], local=True)

    def test_trim_drops_exactly_one_run(self):
        p, scope = Pieces(0), "a" * 64
        old, oldpart = self.runfile()
        new, newpart = self.runfile(b"d" * 12)
        for j, (f, rec) in enumerate(((old, oldpart), (new, newpart))):
            key = address(scope, rec)
            p.prepare(scope, j, {key: f}, dict(prefixes=[rec]), disk_limit=12)
            p.trim(scope, j, [key])
        self.assertTrue(old.file.closed)
        self.assertFalse(new.file.closed)
        p.clear(scope)
        self.assertTrue(new.file.closed)


class Transfer(TestCase):
    def receipt(self, raw, codec="zlib1"):
        with TemporaryDirectory() as root:
            reply = Reply(root, max(1, len(raw)), codec)
            try:
                for i in range(0, len(raw), BLOCK):
                    reply.write(raw[i : i + BLOCK])
                part = reply.seal()
                with self.assertRaises(ValueError):
                    reply.seal()
                wire = BytesIO()
                reply.send(wire)
                return dict(rows=raw.count(b"\n"), part=part), wire.getvalue()
            finally:
                reply.close()

    def parse(self, meta, wire, codec="zlib1", limit=MIB, guard=lambda: None):
        src = BytesIO(encode(meta) + b"\n" + wire)
        dest = BytesIO()
        checked = receive(src, len(src.getvalue()), limit, codec, dest, guard)
        self.assertEqual(checked, meta)
        return dest.getvalue()

    def test_empty_and_multi_block(self):
        for codec in ("raw", "zlib1"):
            for raw in (
                b"",
                b"5\n",
                b"1\n" * (BLOCK // 2),
                b"5\n" * (BLOCK * 6),
                Random(9).randbytes(BLOCK * 3 + 1) + b"\n",
            ):
                self.assertEqual(self.parse(*self.receipt(raw, codec), codec), raw)

    def test_bad_framing_and_content(self):
        raw = b"123\n" * BLOCK
        meta, wire = self.receipt(raw)
        for part in (
            dict(size=len(raw) - 1),
            dict(wire=len(wire) + 1),
            dict(hash="e" * 64),
            dict(sha="a" * 64),
        ):
            with self.assertRaises(ValueError):
                self.parse(dict(meta, part={**meta["part"], **part}), wire)
        for damaged in (
            wire[:-1],
            wire + compress(b""),
            wire + b"abc",
            wire[:-1] + bytes([wire[-1] ^ 1]),
        ):
            receipt = dict(meta, part=dict(meta["part"], wire=len(damaged), hash=digest(damaged)))
            with self.assertRaises((ValueError, CompressionError)):
                self.parse(receipt, damaged)
        with self.assertRaises(ValueError):
            self.parse(dict(meta, rows=1), wire)
        with self.assertRaises(ValueError):
            self.parse(meta, wire, limit=len(raw) - 1)
        with self.assertRaises(ValueError):
            self.parse(*self.receipt(b"123\n5"))
        with self.assertRaises(ValueError):
            receive(BytesIO(b"{}"), 2, 100, "raw", BytesIO(), lambda: None)

    def test_short_delivery_and_cancellation(self):
        meta, wire = self.receipt(b"1\n" * BLOCK)
        full = encode(meta) + b"\n" + wire
        with self.assertRaises(ValueError):
            receive(BytesIO(full[:-1]), len(full), MIB, "zlib1", BytesIO(), lambda: None)

        def stop():
            raise TimeoutError("expired")

        with self.assertRaises(TimeoutError):
            self.parse(meta, wire, guard=stop)
        with TemporaryDirectory() as root:
            reply = Reply(root, 1, "raw")
            try:
                with self.assertRaises(ValueError):
                    reply.write(b"22")
            finally:
                reply.close()


if __name__ == "__main__":
    main()
