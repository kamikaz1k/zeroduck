"""Stateful model of the writer's sorted edit protocol and old pin isolation."""

import json
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from random import Random

from ice_writer import connect
from r2_pages import POST, digest, signed_mask
from writer_data import Lake
from writer_pages import Pages, Tree


class TreeTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name)
        self.db = connect(self.base / "state.sqlite")
        self.addCleanup(self.db.close)
        self.db.execute("BEGIN")
        self.pages = Pages(Lake(self.base / "pages", self.base), Counter())
        self.tree = Tree(self.pages, self.db, "post", fan=4, cap=4)

    def compare(self, node, want, live=True):
        refs = Counter()

        def walk(r):
            raw = self.pages.read(r[4])
            refs[r[4][0]] += 1
            if r[3]:
                rows = []
                for child in json.loads(raw):
                    self.assertEqual(child[3] + 1, r[3])
                    rows.extend(walk(child))
            else:
                rows = [
                    ((k, i), signed_mask(bits)) for k, i, bits in POST.iter_unpack(raw)
                ]
            self.assertEqual(r[:3], [rows[0][0][0], rows[-1][0][0], len(rows)])
            if live:
                self.assertEqual(self.tree.high(r), rows[-1][0])
            return rows

        got = walk(node) if node else []
        self.assertEqual(got, sorted(want.items()))
        if live:
            self.assertEqual(
                dict(self.db.execute("SELECT sha,refs FROM ends")), dict(refs)
            )

    def test_low_end_appends_and_full_removal(self):
        root = None
        want = {}
        for i in range(1, 301):
            root = self.tree.patch(root, [(-i, 1, None, 1)])
            want[(-i, 1)] = 1
        self.assertLessEqual(root[3], 7)
        self.compare(root, want)
        tiny = self.tree.patch(root, [(k, i, 1, None) for k, i in sorted(want)[:-1]])
        self.assertEqual(tiny[3], 0)
        self.compare(tiny, {(-1, 1): 1})
        self.compare(root, want, False)
        self.compare(self.tree.patch(tiny, [(-1, 1, 1, None)]), {})
        self.assertIsNone(self.tree.patch(None, []))

    def test_repeated_keys_can_span_many_subtrees(self):
        rng = Random(19101)
        current = {(9, i): 1 for i in range(80)}
        root = self.tree.create(current.items())
        saved = [(root, current)]
        for step in range(120):
            nxt = current.copy()
            for _ in range(rng.randrange(1, 26)):
                key = (
                    rng.choice((-(2**31), -2, 0, 9, 9, 9, 2**31 - 1)),
                    rng.randrange(80),
                )
                if key in nxt and rng.randrange(3) == 0:
                    del nxt[key]
                else:
                    nxt[key] = signed_mask(1 << rng.randrange(64))
            edits = [
                (*k, current.get(k), nxt.get(k))
                for k in sorted(current.keys() | nxt.keys())
                if current.get(k) != nxt.get(k)
            ]
            root = self.tree.patch(root, edits)
            self.compare(root, nxt)
            current = nxt
            if step % 20 == 0:
                saved.append((root, current))
        for old, expect in saved:
            self.compare(old, expect, False)

    def test_incorrect_patch_fails_closed(self):
        for edits in [
            [(0, 3, 4, 3)],
            [(1, 0, 1, None)],
            [(0, 3, None, 9)],
            [(0, 3, 1, 2), (0, 3, 2, 3)],
            [(0, 3, 1, 1)],
            [(2, 7, None, 3), (1, 3, None, 4)],
        ]:
            with self.subTest(edits=edits):
                self.db.execute("SAVEPOINT trial")
                root = self.tree.create([((0, 3), 1)])
                with self.assertRaises(ValueError):
                    self.tree.patch(root, edits)
                self.db.execute("ROLLBACK TO trial")

    def test_failed_immutable_write(self):
        data = b"checked example"
        dest = self.base / "pages" / digest(data)
        dest.write_bytes(b"short")
        with self.assertRaises(ValueError):
            self.pages.put(data)
        self.assertEqual(dest.read_bytes(), b"short")


if __name__ == "__main__":
    unittest.main()
