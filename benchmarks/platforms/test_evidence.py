"""Offline corruption checks for the saved test outcomes."""

import json
import unittest
from copy import deepcopy
from pathlib import Path
from unittest.mock import Mock, patch

from budget_trials import load, review
from evidence import DASHBOARD, RESULT, saved, verify
from cases import CASES
from design import comparison
from duck_control import Duck
import merge_evidence as merge
import compute_results
import direct_evidence as direct
import rewrite_evidence as rewrite
import mix_evidence as mixed
from rewrite_model import histories, expected


class ComputeEvidence(unittest.TestCase):
    def test_archive_cannot_mark_a_live_campaign_as_finished(self):
        live = Mock()
        live.status.return_value = dict(done=False)
        with self.assertRaisesRegex(ValueError, "finished measurement"):
            compute_results.publish({}, live, archive=True)
        live.write.assert_not_called()
        compute_results.publish({}, live)
        live.write.assert_called_once_with(live.STATE, dict(done=False, compute={}))

    def test_compute_dashboard_is_derived_from_receipts(self):
        data = json.loads(DASHBOARD.read_bytes())
        self.assertIs(data["done"], True)
        self.assertEqual(compute_results.results(), data["compute"])

    def test_individually_plausible_captures_can_still_disagree(self):
        row = next(r for r in merge.load(RESULT / "direct-local.json.gz")["rows"] if r["tasks"])
        marks = compute_results.MatchedReads()
        marks.include([row])
        with self.assertRaisesRegex(ValueError, "duplicate timed"):
            marks.include([row])
        for i, change in enumerate(
            (
                dict(index_bytes=row["index_bytes"] + 1),
                dict(plan_sha="e" * 64, engine="duckdb" if row["engine"] == "zero" else "zero"),
                dict(partial_sha="a" * 64),
                dict(partial_bytes=row["partial_bytes"] + 1),
            )
        ):
            with self.assertRaisesRegex(ValueError, "across captures"):
                marks.include([dict(row, spec_id=f"{i:064x}", **change)])

    def test_reject_changed_range_pin_budget_and_worker_order(self):
        original = merge.load(RESULT / "direct-delay.json.gz")
        for change in (
            lambda v: [c.update(snapshot="e" * 64) for c in v["shared"].values()],
            lambda v: v["shared"]["selective/4"]["options"].update(index_gets=99),
            lambda v: v["rows"][0].update(plan_sha="0" * 64),
            lambda v: v["rows"][0]["storage"].update(puts=1),
            lambda v: v["rows"].reverse(),
            lambda v: v["nodes"]["after"]["limits"][4].update(swap=1),
            lambda v: v["nodes"].update(peak_kib=[257 * 1024] * 5),
            lambda v: v.update(mode="r2"),
        ):
            altered = deepcopy(original)
            change(altered)
            with self.assertRaises(ValueError):
                direct.verify(altered)

    def test_counts_alone_cannot_prove_row_identity(self):
        h = histories()
        rows = [r for r in h["initial"] if r[1] == 7]
        truth = expected(rows)
        for damaged in (
            rows[1:],
            rows + [rows[0]],
            rows[1:] + [rows[-1]],
            [],
            rows[1:] + [(10000000, 7, rows[0][2])],
        ):
            self.assertNotEqual(truth["sha"], expected(damaged)["sha"])
        compact = expected(h["compact"])
        self.assertEqual(compact, expected(h["append"]))
        self.assertEqual(compact["rows"], expected(h["substitute"])["rows"])
        self.assertNotEqual(compact["sha"], expected(h["substitute"])["sha"])

    def test_reject_cross_snapshot_replay_missed_cost_and_unsafe_cleanup(self):
        original = merge.load(RESULT / "rewrite-drills.json.gz")
        for change in (
            lambda r: r["history"][2].update(answer=r["history"][3]["answer"]),
            lambda r: r["resumed"].update(csv_sha="f" * 64),
            lambda r: r["resumed"].update(restored=0),
            lambda r: r["resumed"]["index_charged"].update(bytes=1),
            lambda r: r["resumed"]["interrupted"]["traffic"]["data"].update(rx=1),
            lambda r: r["resumed"]["interrupted"].update(duplicate=0),
            lambda r: r["retention"].update(held=r["retention"]["released"]),
            lambda r: r["retention"].update(stale_rejected=False),
            lambda r: r["retention"].update(removed=1),
            lambda r: r["controls"].pop(),
        ):
            altered = deepcopy(original)
            change(altered["rows"][0])
            with self.assertRaises(ValueError):
                rewrite.verify(altered)

    def test_confirmed_capacity_does_not_refund_attempts(self):
        data = merge.load(RESULT / "confirm.json.gz")
        for change in (
            lambda r: r[1]["first"].update(confirmed=0),
            lambda r: r[1]["after"].update(bytes=0),
            lambda r: r[2]["before"].update(held_slots=1),
            lambda r: r[0]["result"].update(retries=0),
        ):
            v = deepcopy(data)
            change(v["trials"][0]["stages"])
            with self.assertRaises(ValueError):
                compute_results.confirm(v)

    def test_mix_refuses_overcommit_incorrect_results_and_removed_queue(self):
        d = mixed.load_mix(RESULT / "mix-local.json.gz")
        cell = next(mixed.schedule("local"))
        for change in (
            lambda b: b["pool"].update(peak_slots=5),
            lambda b: b["pool"].update(peak_queries=4),
            lambda b: b["pool"].update(bytes=2),
            lambda b: b["rows"][0].update(admission_ns=0),
            lambda b: b["rows"][0].update(kind="unclassified"),
            lambda b: b["rows"][0].update(due_ns=1),
            lambda b: b["rows"][0]["sizing"].update(deadline_ms=42),
            lambda b: b["rows"][0]["result"].update(sha="0" * 64),
            lambda b: b["rows"].reverse(),
        ):
            b = deepcopy(d["blocks"][0])
            change(b)
            with self.assertRaises(ValueError):
                mixed.validate_block(b, cell, "local", mixed.reference(), {}, set())

    def test_refuse_unpaired_links_or_different_observed_ranges(self):
        original = merge.load(RESULT / "links.json.gz")
        for change in (
            lambda r: r["rows"].pop(),
            lambda r: r["rows"][1].update(links=r["rows"][0]["links"]),
            lambda r: r["rows"][0]["traffic"].update(ranges="f" * 64),
            lambda r: r["rows"][0]["traffic"]["by_node"][-1].update(bytes=1),
            lambda r: r["rows"][0]["traffic"]["by_node"][1].update(gets=9999),
            lambda r: r["nodes"].update(peak_kib=[1] * 4),
            lambda r: r["contract"]["options"].update(scratch_mib=49),
            lambda r: r["rows"][0]["trial"].update(ns=1),
        ):
            data = deepcopy(original)
            change(data)
            with self.assertRaises(ValueError):
                compute_results.network(data)

    def test_refuse_incomplete_or_unsafe_disk_recovery(self):
        original = merge.load(RESULT / "boundaries.json.gz")
        for change in (
            lambda rows: rows[-1].update(size=1),
            lambda rows: rows[0].update(size=0),
            lambda rows: rows[-3].update(reason=""),
            lambda rows: rows[0]["result"].update(restarts=0),
            lambda rows: rows[0]["result"].update(charged_bytes=0),
            lambda rows: rows[0]["result"].update(charged_gets=999),
            lambda rows: rows[0]["result"]["index_charged"].update(bytes=999999),
            lambda rows: rows[2]["events"][0].update(data=1),
            lambda rows: rows[0]["result"]["answer"].update(sha="a" * 64),
            lambda rows: rows[0]["events"][0].update(staged=999),
            lambda rows: rows.pop(),
        ):
            data = deepcopy(original)
            change(data["trials"])
            with self.assertRaises(ValueError):
                compute_results.boundaries(data)
        data = merge.load(RESULT / "confirm.json.gz")
        for change in (
            lambda c: c["replay"].update(launched=1),
            lambda c: c["first"].update(reserved_storage_gets=0),
            lambda c: c.update(duplicate=False),
            lambda c: c.update(missing=False),
        ):
            altered = deepcopy(data)
            change(altered["cli"])
            with self.assertRaises(ValueError):
                compute_results.confirm(altered)

    def test_admission_trial_never_hides_a_pass_or_changes_caps(self):
        original = mixed.load_mix(RESULT / "admit-shared.json.gz")
        reads = compute_results.read_results()
        for change in (
            lambda b: b["rows"][0].update(passed=50),
            lambda b: b["rows"][1].update(overtaken=3),
            lambda b: b["rows"][0].update(passed=-1),
            lambda b: b.update(max_bypasses=99),
            lambda b: b["rows"][0]["reserved"].update(data=1),
            lambda b: b["pool"].update(peak_slots=5),
        ):
            bad = deepcopy(original["blocks"][0])
            change(bad)
            data = dict(original, blocks=[bad, *original["blocks"][1:]])
            with self.assertRaises(ValueError):
                compute_results.queue(data, reads)


class MergeEvidence(unittest.TestCase):
    def test_matching_production_profiles_and_ablation_axes(self):
        spec = dict(
            pin={"version": 3},
            sql="SELECT COUNT(*) FROM t",
            codec="zlib1",
            options=dict(engine="zero", groups=8192, scratch_mib=48),
            pool=dict(readers=4),
        )
        baseline = comparison(spec)
        study = comparison(spec, vary_merge=True)
        spec["options"]["engine"] = "duckdb"
        self.assertEqual(baseline, comparison(spec))
        spec["options"]["groups"] = 131072
        spec["codec"] = "raw"
        self.assertNotEqual(baseline, comparison(spec))
        self.assertEqual(study, comparison(spec, vary_merge=True))
        spec["pool"]["readers"] = 8
        self.assertNotEqual(study, comparison(spec, vary_merge=True))

    def test_compared_sql_stages_use_the_same_spill_cap(self):
        db = Duck.__new__(Duck)
        db.db = "duckdb"
        db.case = CASES["full-output"]
        sql = db.case.sql
        directory = Path("/tmp/tester's path")
        for scratch in (0, 7, 48):
            with self.subTest(scratch=scratch), patch("duck_control.Native") as process:
                db.partial(sql, ["a.parquet"], 8192, scratch, directory)
                db.gather(sql, 8192, scratch, directory)
                self.assertEqual(process.call_count, 2)
                for call in process.call_args_list:
                    query = call.args[0][-1]
                    self.assertIn("SET threads=1;", query)
                    self.assertIn("SET temp_directory='/tmp/tester''s path/duck.tmp';", query)
                    self.assertIn(f"SET max_temp_directory_size='{scratch}MiB';", query)
                self.assertIn(
                    f"SET max_temp_directory_size='{scratch}MiB';", db.gather_args(sql, scratch)[-1]
                )

    def test_dashboard_matches_replays(self):
        self.assertEqual(json.loads(DASHBOARD.read_bytes())["merge"], merge.published())

    def test_refuse_unmatched_limits(self):
        original = merge.load(RESULT / "merge-uniform.json.gz")
        for index in (0, 4):
            for field in ("cpu", "ram", "swap", "oom", "tmp", "control"):
                altered = deepcopy(original)
                for key in ("before", "after"):
                    altered[key]["limits"][index][field] = 99
                with (
                    self.subTest(role=index, limit=field),
                    self.assertRaisesRegex(ValueError, "cgroup"),
                ):
                    merge.verify(altered)

    def test_reject_bad_controls(self):
        original = merge.load(RESULT / "merge-uniform.json.gz")
        for change, error in (
            (lambda v: v["after"].update(ids="0" * 64), "pool changed"),
            (lambda v: v["shared"]["options"].update(scratch_mib=49), "budget"),
            (lambda v: v["shared"]["pool"].update(attempts=5), "budget"),
            (lambda v: v["blocks"][0].pop(), "missing or repeated"),
            (lambda v: v["blocks"][0][0].update(partial_sha="0" * 64), "partial_sha"),
            (lambda v: v["blocks"][0][0].update(final_cpu_us=0), "CPU"),
            (lambda v: v["blocks"][0][0]["storage"].update(puts=1), "remote write"),
        ):
            altered = deepcopy(original)
            change(altered)
            with self.subTest(case=error), self.assertRaisesRegex(ValueError, error):
                merge.verify(altered)


class LedgerEvidence(unittest.TestCase):
    def test_restart_and_cost_controls(self):
        for field, change, message in [
            (
                "first",
                lambda x: x["group"]["lambda-zero"]["restored"].update(held_slots=0),
                "lost restart",
            ),
            (
                "second",
                lambda x: x["serial"]["pod-duckdb"]["blocked"].update(calls=14),
                "reused spent",
            ),
            (
                "calls",
                lambda x: x["mix"]["lambda-duckdb"]["final"].update(calls=0),
                "totals changed",
            ),
            (
                "keys",
                lambda x: x["mix"]["pod-zero"]["samples"][0][0]["rows"][2].update(hash=""),
                "aggregate",
            ),
            (
                "put",
                lambda x: x["group"]["pod-zero"]["paired"][0]["retained"].update(puts=1),
                "different read",
            ),
            (
                "write",
                lambda x: x["mix"]["pod-zero"]["samples"][0][1].update(updates=132),
                "durable update",
            ),
            ("order", lambda x: x["mix"]["lambda-zero"]["samples"].pop(), "missing order"),
        ]:
            trial = load()
            change(trial)
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, message):
                review(trial)


class Record(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original = saved()

    def reject(self, mutation, why):
        trial = deepcopy(self.original)
        mutation(trial)
        with self.assertRaisesRegex(ValueError, why):
            verify(trial)

    def test_different_answer(self):
        self.reject(lambda x: x["portable"][0]["result"].update(rows=0), "reference answer")

    def test_refunding_a_timed_out_node(self):
        self.reject(
            lambda x: x["node_loss"]["zero"]["recovered"]["reservations"].update(held_bytes=0),
            "lost reservation",
        )

    def test_missing_pair(self):
        self.reject(lambda x: x["node_loss"].pop("duckdb"), "incomplete node trial")

    def test_remote_write(self):
        self.reject(lambda x: x["portable"][0]["storage"].update(puts=1), "remote write")

    def test_wrong_snapshot_or_plan(self):
        self.reject(lambda x: x["portable"][0].update(plan_sha="0" * 64), "different coverage")

    def test_incomplete_cold_comparison(self):
        self.reject(lambda x: x["bursts"].pop(), "missing burst block")

    def test_dropped_deadline_miss(self):
        def flip(x):
            s = next(r["sizing"] for b in x["mac"] for r in b["rows"] if not r["sizing"]["met"])
            s["met"] = True

        self.reject(flip, "deadline classification")

    def test_wrong_worker_cost(self):
        self.reject(
            lambda x: x["native"][0]["rows"][0]["sizing"].update(charged_worker_ms=0),
            "incorrect cost accounting",
        )

    def test_deleted_read(self):
        self.reject(lambda x: x["portable"][0]["storage"].update(known_gets=0), "unaccounted reads")

    def test_replayed_rejection(self):
        self.reject(
            lambda x: x["faults"]["stale"][0].update(output_bytes=5), "stale answer escaped"
        )

    def test_changed_profile(self):
        self.reject(lambda x: x["profiles"]["zero"].update(warm=0), "changed after calibration")

    def test_different_trial_order(self):
        self.reject(lambda x: x["native"].reverse(), "schedule drift")

    def test_omitted_queue(self):
        self.reject(lambda x: x["overlap"].pop(), "incomplete shared experiment")

    def test_fifth_slot(self):
        self.reject(
            lambda x: x["overlap"][0]["outcomes"][1]["summary"].update(peak_slots=5),
            "shared concurrency",
        )

    def test_lost_read_charge(self):
        self.reject(
            lambda x: x["overlap"][0]["outcomes"][0]["summary"].update(bytes=0),
            "shared read accounting",
        )

    def test_missing_wait(self):
        self.reject(
            lambda x: x["overlap"][0]["outcomes"][0]["rows"][2].update(elapsed_ns=1),
            "shared query timer",
        )

    def test_missing_layout(self):
        self.reject(lambda x: x["layouts"]["128"]["trials"].pop(), "incomplete page comparison")

    def test_different_physical_data(self):
        self.reject(
            lambda x: x["layouts"]["512"]["index"].update(physical_files=1953125),
            "different repetition model",
        )

    def test_unredacted_deployment(self):
        self.reject(
            lambda x: x.update(address="https://emulator.invalid"), "private deployment content"
        )


if __name__ == "__main__":
    unittest.main()
