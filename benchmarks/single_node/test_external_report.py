"""A faster wrong answer or an incomplete run cannot enter the comparison."""

import unittest

import external_report as report


class ReceiptTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.refs, cls.check = report.references()

    def rejects(self, change, lane="startup"):
        raw = report.read(lane)
        change(raw)
        with self.assertRaises(ValueError):
            report.replay(raw, lane, self.refs)

    def test_result_and_cost(self):
        self.rejects(lambda r: r[2]["values"]["duck"].update(sha="0" * 64))
        self.rejects(lambda r: r[2]["values"]["ice"].update(rows=0))
        self.rejects(lambda r: r[2]["values"]["external"].update(ns=0))
        self.rejects(lambda r: r[2]["values"]["adaptive"].update(outblocks=-1))
        self.rejects(lambda r: r[2]["values"]["external"].update(open=0))
        self.rejects(lambda r: r[2]["values"]["external"].update(data=[1, 1, 0]))
        self.rejects(lambda r: r[2]["values"]["ice"].update(code=[1, 0, 0]))

    def test_assignment_and_order(self):
        self.rejects(lambda r: r[0].update(cpus=8), "capacity")
        self.rejects(lambda r: r[0]["environment"].update(memory=6 << 30))
        self.rejects(lambda r: r[2].update(values=dict(reversed(r[2]["values"].items()))))
        self.rejects(lambda r: r.pop(8), "capacity")
        self.rejects(lambda r: r.pop(-1))
        self.rejects(lambda r: r[2]["engines"].update(adaptive="match"), "capacity")

    def test_public_table_matches_evidence(self):
        summary = report.build()
        table = report.dashboard(summary)
        readme = (report.ROOT / "README.md").read_text()
        for key, label in [
            ("all", "36 original queries"),
            ("million-scalar", "1,048,699 distinct signed keys"),
            ("million", "Same files, distinct measures per group, top 10"),
            ("distinct-68m", "68,000,123 distinct keys, ordered¹"),
            ("permuted-68m", "Same keys, permuted¹"),
            ("open", "Cold startup to first Parquet open"),
            ("exit", "Cold five-row query to exit"),
        ]:
            times = table[key]["ms"]
            digits = 3 if key in ("open", "exit") else 2
            cells = [f"{times[e]:,.{digits}f}" if e in times else "Refused" for e in report.SIZES]
            self.assertIn("| " + " | ".join([label, *cells]) + " |", readme)

    def test_large_checks(self):
        self.rejects(lambda r: r[0]["files"][1].update(rows=0), "labels")
        self.rejects(lambda r: r[0]["limits"].update(external="2048"), "stress")
        self.rejects(lambda r: r[1]["values"]["adaptive"].update(exit=0), "stress")
        self.rejects(lambda r: r[1]["values"]["external"].update(sha="bad"), "permuted")
        self.rejects(lambda r: r[1]["values"].update(ice={"exit": 1}), "labels")


if __name__ == "__main__":
    unittest.main()
