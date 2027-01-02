"""Test dispatch without requiring Docker, a VM or an x86 reader."""
from pathlib import Path
import tempfile
import unittest

from conformance import worker_command


class Dispatch(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def command(self, code, system="Linux", host="x86_64", apple=False):
        header = bytearray(64)
        header[:7] = b"\x7fELF\x02\x01\x01"
        header[18:20] = code.to_bytes(2, "little")
        (self.root / "reader").write_bytes(header)
        return worker_command(self.root, apple, system, host)

    def test_native(self):
        for code, host in [(62, "x86_64"), (62, "AMD64"), (183, "aarch64"), (183, "arm64")]:
            self.assertEqual(self.command(code, host=host),
                             ["bash", str(self.root / "worker.sh"), str(self.root)])

    def test_container_follows_reader(self):
        for code, system, host, target in [(62, "Linux", "aarch64", "amd64"),
                                           (183, "Linux", "x86_64", "arm64"),
                                           (62, "Darwin", "x86_64", "amd64"),
                                           (183, "Darwin", "arm64", "arm64")]:
            cmd = self.command(code, system, host)
            self.assertEqual(cmd[0], "docker")
            self.assertEqual(cmd[cmd.index("--platform")+1], "linux/" + target)
            self.assertIn(f"{self.root}:/case:ro", cmd)
            self.assertEqual(cmd[cmd.index("--network")+1], "none")

    def test_apple(self):
        rel = "/inputs/" + self.root.name
        self.assertEqual(self.command(183, apple=True),
                         ["benchmarks/vm/guests.sh", "apple", "bash", rel + "/worker.sh", rel])
        with self.assertRaisesRegex(ValueError, "ARM64"):
            self.command(62, apple=True)

    def test_invalid_target(self):
        with self.assertRaisesRegex(ValueError, "machine 243"):
            self.command(243)
        for data in (b"", bytes(64), b"\x7fELF\x01\x01\x01"+bytes(57),
                     b"\x7fELF\x02\x02\x01"+bytes(57)):
            (self.root / "reader").write_bytes(data)
            with self.assertRaisesRegex(ValueError, "ELF64"):
                worker_command(self.root, False, "Linux", "x86_64")


if __name__ == "__main__":
    unittest.main()
