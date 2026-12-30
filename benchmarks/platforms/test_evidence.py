"""Offline corruption checks for the saved test outcomes."""

import unittest
from copy import deepcopy

from evidence import saved, verify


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
