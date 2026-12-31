"""Offline checks of the setup boundary. All files belong to the current test."""

import gzip
import json
import sys
from contextlib import contextmanager
from copy import deepcopy
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase, main
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / p) for p in ("elastic", "scatter", "remote_stream", "movielens")]
import direct_fixture
import capacity_host as host
import mirror_server
import mirror_store as store
import mirror_trials as trials
import mirror_volume as volume
from r2_pages import (
    MIB,
    SPAN,
    Local,
    build_tree,
    digest,
    encode,
    file_leaves,
    file_record,
    posting_leaves,
    seal,
)

RUN = "a" * 16


def header(raw, run=RUN, kind="data"):
    return (run, kind, digest(raw), len(raw))


class HostPacing(TestCase):
    def setUp(self):
        self.row = dict(
            pressure=2,
            free_pct=39,
            file_mib=3200,
            throttled=0,
            swapouts=100,
            load_pct=48,
            disk_gib=98,
        )
        self.pacer = host.MacPacing()

    def test_warning_needs_history_and_quiet_swap(self):
        p = self.pacer
        self.assertFalse(p.consider(10, self.row))
        self.assertFalse(p.consider(69, self.row))
        self.assertTrue(p.consider(70, self.row))
        burst = dict(self.row, swapouts=100 + host.MAX_SWAP + 1)
        self.assertFalse(p.consider(71, burst))
        self.assertFalse(p.consider(130, burst))
        self.assertTrue(p.consider(131, burst))
        self.assertEqual(p.last["swap_bytes"], 0)
        with self.assertRaisesRegex(ValueError, "counter reset"):
            p.consider(140, self.row)

    def test_resource_checks_are_independent(self):
        self.pacer.consider(0, self.row)
        for field, value in [
            ("throttled", 1),
            ("file_mib", 3071),
            ("free_pct", 34),
            ("load_pct", 71),
        ]:
            with self.subTest(field=field):
                self.assertFalse(self.pacer.consider(60, dict(self.row, **{field: value})))
        for field, value in [("pressure", 4), ("pressure", 7), ("disk_gib", 47)]:
            with self.assertRaises(ValueError):
                self.pacer.consider(61, dict(self.row, **{field: value}))


class Mirror(TestCase):
    def setUp(self):
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.body = b"sample"
        self.key = header(self.body)
        self.path = store.destination(self.root, *self.key)

    def ingest(self, headers, data, budget=store.LIMIT, end=store.END):
        rx = BytesIO(encode(headers) + b"\n" + data + end)
        tx = BytesIO()
        store.ingest(self.root, rx, tx, budget=budget, spare=MIB)
        requested, ok, receipt = tx.getvalue().splitlines()
        self.assertEqual(ok, b"ok")
        return json.loads(requested), json.loads(receipt)

    def test_single_copy_across_runs_and_restarts(self):
        other = header(self.body, "b" * 16)
        keys = [self.key, other, self.key]
        need, r = self.ingest(keys, self.body)
        self.assertEqual(need, [0])
        self.assertEqual(
            (r["written"], r["references"], r["local_bytes"], r["bytes"]), (1, 3, 6, 18)
        )
        self.assertTrue(self.path.samefile(store.destination(self.root, *other)))
        need, r = self.ingest(keys, b"", budget=0)
        self.assertEqual((need, r["local_bytes"], r["reserved"]), ([], 0, 0))

    def test_many_sessions_use_one_writer_and_one_budget(self):
        opened = []
        closed = []

        @contextmanager
        def process(tag, name, room, spare, finish):
            self.assertEqual(len(opened), len(closed))
            opened.append(room)
            entries = []
            yield entries.extend
            self.assertLessEqual(len(entries), 4)
            closed.append(len(entries))
            finish(
                dict(
                    references=len(entries),
                    bytes=len(entries) * 6,
                    written=0,
                    local_bytes=0,
                    file_blocks_bytes=0,
                    referenced_blocks_bytes=4096 * len(entries),
                    reserved=4096,
                    memory=dict(peak=len(entries), anon=1, file=1, slab_reclaimable=1),
                )
            )

        with (
            patch.object(volume, "loader", process),
            patch.object(volume, "BATCH", 2),
            patch.object(volume, "SESSION", 4),
            patch.object(
                volume.shutil, "disk_usage", return_value=SimpleNamespace(free=40 * volume.GIB)
            ),
        ):
            rows = [(self.key, self.body)] * 9
            info = volume.populate("image", "volume", iter(rows), 0, lambda: None)
        self.assertEqual(closed, [4, 4, 1])
        self.assertEqual(opened, [store.LIMIT - j * 4096 for j in range(3)])
        self.assertEqual((info["sessions"], info["references"], info["memory"]["peak"]), (3, 9, 4))

    def test_large_local_writes_are_drained_before_publishing(self):
        raw = b"abcdefghijk"
        k = header(raw)
        target = store.destination(self.root, *k)
        lengths = []

        def drain(fd):
            self.assertFalse(target.exists())
            lengths.append(store.os.fstat(fd).st_size)

        with (
            patch.object(store, "WRITEBACK", 4),
            patch.object(store.os, "fdatasync", side_effect=drain, create=True),
        ):
            self.ingest([k], raw)
            self.ingest([k], b"")
        self.assertEqual(lengths, [4, 8, 11])
        self.assertEqual(target.read_bytes(), raw)

    def test_writeback_failure_does_not_publish_the_partial_file(self):
        with (
            patch.object(store, "WRITEBACK", 4),
            patch.object(store.os, "fdatasync", side_effect=OSError("local disk"), create=True),
            self.assertRaisesRegex(OSError, "local disk"),
        ):
            self.ingest([self.key], self.body)
        self.assertFalse(self.path.exists())
        self.assertFalse((self.root / ".upload").exists())
        self.ingest([self.key], self.body)
        self.assertEqual(self.path.read_bytes(), self.body)

    def test_guest_rejects_session_overflow(self):
        rx = BytesIO(
            encode([self.key]) + b"\n" + self.body + encode([self.key]) + b"\n" + store.END
        )
        with patch.object(store, "SESSION", 1), self.assertRaisesRegex(ValueError, "session limit"):
            store.ingest(self.root, rx, BytesIO(), budget=store.LIMIT, spare=MIB)

    def test_tampered_cached_bytes_or_link_rejected(self):
        self.ingest([self.key], self.body)
        self.path.write_bytes(b"damage")
        with self.assertRaisesRegex(ValueError, "corrupt"):
            self.ingest([self.key], b"")
        self.path.write_bytes(self.body)
        self.path.unlink()
        self.path.write_bytes(self.body)
        with self.assertRaisesRegex(ValueError, "link"):
            self.ingest([self.key], b"")

    def test_interrupted_and_damaged_transfer(self):
        for bad in (b"a", b"change"):
            with self.assertRaises(ValueError):
                self.ingest([self.key], bad, end=b"")
            self.assertFalse(self.path.exists())
            self.assertFalse((self.root / ".upload").exists())
        (self.root / ".upload").write_bytes(b"interrupted")
        self.ingest([self.key], self.body)
        self.assertEqual(self.path.read_bytes(), self.body)

    def test_missing_commit_reuses_only_complete_bytes(self):
        with self.assertRaisesRegex(ValueError, "incomplete mirror batch"):
            self.ingest([self.key], self.body, end=b"")
        need, r = self.ingest([self.key], b"")
        self.assertEqual((need, r["written"]), ([], 0))
        with self.assertRaisesRegex(ValueError, "completion"):
            self.ingest([self.key], b"", end=store.END + b"trailing bytes")

    def test_no_paths_or_unbounded_declarations(self):
        for keys in (
            [],
            [self.key] * (store.BATCH + 1),
            [header(b"x", "../data")],
            [header(b"x", RUN, "../other")],
            [(RUN, "data", "." * 64, 1)],
            [(RUN, "data", digest(b"x"), False)],
            [(RUN, "index", digest(b"x"), store.PACKED + 1)],
            [self.key, (*self.key[:3], 8)],
        ):
            with self.assertRaises(ValueError):
                self.ingest(keys, self.body)
        self.assertFalse(self.path.exists())

    def test_logical_bytes_cannot_overrun_block_or_inode_reserve(self):
        with self.assertRaisesRegex(ValueError, "import limit"):
            self.ingest([self.key], self.body, budget=6)
        stat = SimpleNamespace(f_bavail=256, f_frsize=4096, f_files=1_000_000, f_favail=2000)
        with patch("mirror_store.os.statvfs", return_value=stat):
            with self.assertRaisesRegex(ValueError, "disk reserve"):
                self.ingest([self.key], self.body)
            stat.f_bavail = 5000
            stat.f_favail = 3
            with self.assertRaisesRegex(ValueError, "disk reserve"):
                self.ingest([self.key], self.body)
        self.assertFalse(self.path.exists())

    def test_budget_applies_across_imports_and_cannot_be_reset_by_interruption(self):
        self.ingest([self.key], self.body)
        account = self.root / ".reserved"
        allocated = int(account.read_text())
        self.assertGreater(allocated, len(self.body))
        account.write_text(str(store.LIMIT))
        self.ingest([self.key], b"", budget=0)
        with self.assertRaisesRegex(ValueError, "lab limit"):
            self.ingest([header(b"next")], b"next")
        with self.assertRaisesRegex(ValueError, "lab limit"):
            self.ingest([header(self.body, "b" * 16)], b"")
        account.unlink()
        with self.assertRaisesRegex(ValueError, "missing mirror reservation"):
            self.ingest([self.key], b"")

    @patch("direct_lab.sys.platform", "darwin")
    @patch("direct_lab.os.getloadavg", return_value=(0, 0, 0))
    @patch("direct_lab.subprocess.check_output")
    @patch("direct_lab.sleep")
    def test_long_preparation_can_wait_for_headroom_but_never_ignores_pressure(
        self, sleep, pressure, load
    ):
        with patch("builtins.print"):
            pressure.side_effect = ["2"] * 13 + ["1"]
            self.assertEqual(trials.check_host(cooldown=1, wait_s=75), 66)
            self.assertEqual(sleep.call_count, 14)
            pressure.side_effect = ["4"]
            with self.assertRaisesRegex(ValueError, "host busy"):
                trials.check_host(cooldown=1, wait_s=300)
            self.assertEqual(sleep.call_count, 15)
            for invalid in (True, 301, 7, -5):
                with self.assertRaisesRegex(ValueError, "invalid host wait"):
                    trials.check_host(cooldown=1, wait_s=invalid)

    def test_legacy_files_do_not_duplicate_an_iceberg_object(self):
        self.ingest([self.key], self.body)
        legacy = header(self.body, store.LEGACY)
        inventory = encode([[self.key[2], len(self.body), '"tag"']])
        labels = [
            header(body, store.LEGACY, kind)
            for body, kind in [(inventory, "inventory"), (b"{}", "pin"), (b"page", "index")]
        ]
        want, stats = self.ingest([legacy, *labels], inventory + b"{}page")
        self.assertEqual(want, [1, 2, 3])
        self.assertTrue(self.path.samefile(store.destination(self.root, *legacy)))
        self.assertEqual(stats["local_bytes"], len(inventory) + 6)
        self.assertEqual((self.root / "fixture" / "inventory").read_bytes(), inventory)
        with self.assertRaisesRegex(ValueError, "changed mirror link"):
            self.ingest([header(b"[]", store.LEGACY, "pin")], b"[]")

    def test_only_reachable_pages_and_parquet(self):
        src = Local(self.root / "pages", self.root / "data")
        src.data.mkdir()
        raw = b"PAR1datafooter" + (6).to_bytes(4, "little") + b"PAR1"
        obj = src.put(raw, "data")
        stale = src.put(b"abandoned")
        src.put(b"unused", "data")
        span = SPAN.pack(4, 8, 2, bytes.fromhex(digest(raw[4:8])))
        tree = build_tree(src, "file", file_leaves([file_record(obj, raw[8:], span)]))
        posts = build_tree(src, "post", posting_leaves([(1, 0, 1)]))
        meta = dict(
            files=1, size=len(raw), rows=2, groups=1, source=digest(raw), identity={"field": 2}
        )
        pin = dict(seal(src, meta, tree, posts), mode="emulator", run=RUN)
        routes = {RUN: (src.folder, src.data)}
        refs = [row for row, _ in volume.sources(routes, [pin])]
        self.assertEqual(len(refs), 4)
        self.assertIn(header(raw), refs)
        self.assertNotIn(stale.sha, [k[2] for k in refs])
        with self.assertRaisesRegex(ValueError, "route"):
            list(volume.sources(routes, [dict(pin, run="b" * 16)]))
        (src.folder / posts[4][0]).write_bytes(b"bad")
        with self.assertRaises(ValueError):
            list(volume.sources(routes, [pin]))

    def test_classic_fixture_through_sender_loader_and_reader(self):
        # Use the same inventory size and multi-page shape as CELLxGENE.
        # Only the framed object transport is under test here.
        meta = self.root / "input"
        data = meta / "closed"
        src = direct_fixture.Pages(meta / "pages", data)
        data.mkdir()
        inventory, records, size = [], [], 0
        for i in range(45):
            raw = (
                b"PAR1" + i.to_bytes(4, "little") + b"footer" + (6).to_bytes(4, "little") + b"PAR1"
            )
            obj = src.put(raw, "data")
            inventory.append(obj.ref())
            size += len(raw)
            span = SPAN.pack(4, 8, 2, bytes.fromhex(digest(raw[4:8])))
            records.append(file_record(obj, raw[8:], span))
        tree = build_tree(src, "file", file_leaves(records, cap=8))
        posts = build_tree(src, "post", posting_leaves([(7, i, 1) for i in range(44)]))
        scan = build_tree(src, "post", posting_leaves([(0, 44, 1)]))
        info = dict(
            files=45,
            size=size,
            rows=90,
            groups=45,
            source=digest(encode(inventory)),
            identity={"field": 2},
        )
        pin = dict(seal(src, info, tree, posts, scan), mode="emulator", run=RUN)
        (meta / "pin").write_bytes(encode(pin))
        (meta / "inventory").write_bytes(encode(inventory))
        with (
            patch.object(direct_fixture, "MIRROR", meta),
            patch.object(direct_fixture, "LOCAL", data),
        ):
            batch = list(volume.sources(None, ()))
        wire = BytesIO()
        replies = iter([encode(list(range(len(batch)))), b"ok\n"])
        count, amount = volume.send_batch(wire, lambda: next(replies), batch)
        self.assertEqual(count, len(batch))
        wire.write(store.END)
        wire.seek(0)
        tx = BytesIO()
        store.ingest(self.root, wire, tx, budget=store.LIMIT, spare=MIB)
        self.assertEqual(json.loads(tx.getvalue().splitlines()[-1])["local_bytes"], amount)
        cfg = dict(bucket="zeroduck-emulator-lab", volume=True)
        with (
            patch.object(mirror_server, "Path", return_value=self.root),
            patch("mirror_server.os.path.ismount", return_value=True),
            patch("mirror_server.os.statvfs", return_value=SimpleNamespace(f_flag=1)),
            patch("mirror_server.os.ST_RDONLY", 1, create=True),
        ):
            objects = mirror_server.fixture(cfg)
        self.assertEqual(len(objects), len(batch) - 2)
        for url, (obj, file) in objects.items():
            self.assertEqual(
                url,
                mirror_server.path(
                    cfg["bucket"], RUN, "index" if url.endswith(".idx") else "data", obj
                ),
            )
            self.assertEqual(digest(file.read_bytes()), obj.sha)

    def test_sender_checks_missing_wanted_indexes_and_changed_bytes(self):
        for response in (b"[1]", b"[false]", b"[0,0]", b"[-1]", b"[0]"):
            with self.assertRaises(ValueError):
                volume.send_batch(BytesIO(), lambda: response, [(self.key, b"changed")])

    def test_mount_identity_and_exclusivity(self):
        good = dict(Type="volume", Destination="/mirror", Driver="local", Name="ours", RW=False)
        volume.validate_mounts([good], "ours")
        volume.validate_mounts([], "ours", compute=True)
        for changes in (
            dict(Type="bind"),
            dict(RW=True),
            dict(Name="other"),
            dict(Driver="remote"),
            dict(Destination="/data"),
        ):
            with self.assertRaises(ValueError):
                volume.validate_mounts([dict(good, **changes)], "ours")
        for target in ["/mirror", "/other"]:
            with self.assertRaises(ValueError):
                volume.validate_mounts([dict(good, Destination=target)], "ours", compute=True)
        with patch.object(volume, "LAB", self.root), volume.lease():
            with self.assertRaises(BlockingIOError), volume.lease():
                pass

    def test_foreign_volume_never_removed(self):
        key = self.root / "volume"
        key.write_text("a" * 32)
        name = "zd-aws-dead-mirror-" + key.read_text()
        info = dict(Name=name, Driver="local", Options=None, Labels={volume.OWNER: "other"})
        with (
            patch.object(volume, "RECORD", key),
            patch.object(volume, "lab_id", return_value="zd-aws-dead"),
            patch.object(volume, "run", side_effect=[name, json.dumps([info])]) as cmd,
        ):
            with self.assertRaisesRegex(ValueError, "unrecognized"):
                volume.remove()
        self.assertTrue(key.exists())
        self.assertNotIn("rm", [request.args[2] for request in cmd.call_args_list])


class Receipt(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = HERE.parent / "results" / "platforms"
        cls.warm = json.loads(gzip.decompress((cls.folder / "mirror-volume.json.gz").read_bytes()))

    def test_original_s18_answer_and_network_costs(self):
        result = trials.review(self.warm)
        self.assertEqual(
            (result["tasks"], result["gets"], result["bytes"], result["puts"]),
            (1025, 4365, 1526728, 0),
        )
        self.assertEqual(result["setup_bytes"], 0)
        control = json.loads(gzip.decompress((self.folder / "mirror-bind.json.gz").read_bytes()))
        paired = trials.review(control)
        self.assertEqual(control["nodes"]["mirror"]["storage"], "bind")
        self.assertNotEqual(control["reverse"], self.warm["reverse"])
        for k in ("identity", "tasks", "gets", "bytes", "puts"):
            self.assertEqual(paired[k], result[k])

    def test_repeat_reverses_engines_and_reuses_generated_parquet(self):
        initial = trials.review(self.warm)
        for mode in ("volume", "bind"):
            path = self.folder / f"mirror-{mode}-repeat.json.gz"
            sample = json.loads(gzip.decompress(path.read_bytes()))
            summary = trials.review(sample)
            self.assertEqual(summary["storage"], mode)
            self.assertEqual(sample["reverse"], mode == "volume")
            for key in ("identity", "tasks", "gets", "bytes", "puts"):
                self.assertEqual(summary[key], initial[key])
            if mode == "volume":
                mirror = sample["nodes"]["mirror"]
                self.assertEqual((mirror["written"], mirror["references"]), (270, 4367))
                self.assertEqual(summary["setup_bytes"], 534918)

    def test_volume_keeps_spill_private_and_charges_replay(self):
        from external_evidence import inspect, read

        sample = read("mirror-smoke")
        self.assertEqual(sample["oracle"], read("smoke")["oracle"])
        mirror = sample["nodes"]["mirror"]
        self.assertTrue(mirror["read_only"])
        self.assertEqual(mirror["storage"], "volume")
        self.assertEqual((mirror["host_binds"], mirror["compute_mounts"]), (0, 0))
        self.assertEqual((mirror["written"], mirror["local_bytes"]), (0, 0))
        self.assertEqual(len(sample["rows"]), 10)
        cases = inspect(sample, "smoke")
        for engine in trials.ENGINES:
            for name, row in cases.items():
                cost = row[engine]
                expected = (13, 7361916) if name == "loss-disk" else (7, 4206654)
                self.assertEqual((cost["gets"], cost["storage"]), expected)

    def test_generated_matches_physical_answer_on_separate_tree(self):
        sample = json.loads(
            gzip.decompress((self.folder / "mirror-generated.json.gz").read_bytes())
        )
        result = trials.review(sample)
        self.assertEqual((result["tasks"], result["gets"], result["puts"]), (1025, 4167, 0))
        self.assertEqual(sample["nodes"]["mirror"]["written"], 4167)
        self.assertEqual(
            sample["oracle"]["sources"]["4097"]["manifest"],
            self.warm["oracle"]["sources"]["4097"]["manifest"],
        )
        self.assertNotEqual(result["identity"], trials.review(self.warm)["identity"])

    def test_recovery_preserves_the_cold_manifest_and_uses_one_bounded_writer(self):
        def read(name):
            record = json.loads((self.folder / f"mirror-stage-{name}.json").read_bytes())
            trials.check_stage(record)
            self.assertLessEqual(record["memory"]["peak"], 128 * MIB)
            return record

        medium = read("middle")
        self.assertEqual((medium["files"], medium["sessions"]), (40970, 3))
        new = read("new")
        for field in ("files", "sessions", "references", "bytes", "manifest", "pin"):
            self.assertEqual(new[field], medium[field])
        self.assertEqual((new["written"], new["references"]), (41631, 41631))
        self.assertEqual(new["file_blocks_bytes"], medium["referenced_blocks_bytes"])
        self.assertEqual(new["local_bytes"], new["bytes"])
        self.assertEqual(medium["written"], 16)
        with self.assertRaises(ValueError):
            trials.check_stage(dict(new, memory=dict(new["memory"], peak=128 * MIB + 1)))
        with self.assertRaises(ValueError):
            trials.check_stage(dict(new, guard_wait_s=-1))
        recovered = read("recovered")
        cold = read("cold")
        for field in (
            "files",
            "references",
            "bytes",
            "sessions",
            "pin",
            "manifest",
            "referenced_blocks_bytes",
        ):
            self.assertEqual(recovered[field], cold[field])
        self.assertEqual(
            (cold["files"], cold["sessions"], cold["references"]), (409700, 26, 416257)
        )
        self.assertEqual(cold["local_bytes"], cold["bytes"])
        self.assertEqual(cold["file_blocks_bytes"], cold["referenced_blocks_bytes"])
        self.assertEqual(cold["written"], cold["references"])
        self.assertEqual(recovered["written"], 121149)
        self.assertGreater(cold["local_bytes"], recovered["local_bytes"])
        for change in (dict(sessions=1), dict(manifest="0" * 64), dict(file_blocks_bytes=0)):
            with self.assertRaises(ValueError):
                trials.check_stage(dict(cold, **change))

    def test_changed_or_partial_measurement_is_rejected(self):
        def changed_oracle(sample):
            sample["oracle"]["answers"]["tiny"]["rows"] += 1
            for r in sample["rows"]:
                r["answer"] = sample["oracle"]["answers"]["tiny"]

        for mutate in (
            lambda s: s["rows"].pop(),
            lambda s: s["nodes"]["mirror"].update(read_only=False),
            lambda s: s["nodes"]["mirror"].update(compute_mounts=1),
            lambda s: s["nodes"]["mirror"].update(local_bytes=1),
            lambda s: s["rows"][0].update(plan_sha="f" * 64),
            lambda s: s["rows"][0]["traffic"]["data"].update(put=1),
            lambda s: s["rows"][1]["settings"]["options"].update(scratch_mib=49),
            changed_oracle,
        ):
            sample = deepcopy(self.warm)
            mutate(sample)
            with self.assertRaises(ValueError):
                trials.review(sample)


if __name__ == "__main__":
    main()
