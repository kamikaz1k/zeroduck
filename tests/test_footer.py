import json
from pathlib import Path
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
CODE = "".join((ROOT / "kernels/footer.hex").read_text().split())


class FooterTest(unittest.TestCase):
    def test_envelope(self):
        sample = (ROOT / "sample.parquet").read_bytes()
        for data, expected in [
            (sample, 172), (b"X" + sample[1:], 0), (sample[:-1] + b"X", 0),
            (sample[:-8] + b"\xff" * 4 + b"PAR1", 0),
            (b"PAR1" + bytes(4) + b"PAR1", 0),
            (b"PAR1x" + (1).to_bytes(4, "little") + b"PAR1", 1),
            (b"PAR1x" + (2).to_bytes(4, "little") + b"PAR1", 0),
            (b"PAR1" + bytes(4084) + (4084).to_bytes(4, "little") + b"PAR1", 4084),
            *((sample[:i], 0) for i in range(1, 12)),
        ]:
            with self.subTest(size=len(data), expected=expected):
                result = json.loads(subprocess.check_output([
                    ROOT / ".tools/zero", "run-leaf", "--target", "linux-aarch64",
                    "--code-hex", CODE, "--stdin-hex", data.hex()]))
                self.assertTrue(result["verified"])
                self.assertEqual(result["outcome"], "returned")
                self.assertEqual(int(result["resultDec"]), expected)
