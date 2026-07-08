import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

import cli


SAMPLE = [
    {
        "transactionHash": "0xaaa111",
        "status": "0x1",
        "gasUsed": "0x5208",
        "blockNumber": "0x10",
        "logs": [{}, {}],
    },
    {
        "transactionHash": "0xbbb222",
        "status": "0x0",
        "gasUsed": "0x7d0",
        "blockNumber": "0x11",
        "logs": [],
    },
]


def write_receipts(tmp: str) -> Path:
    path = Path(tmp) / "receipts.json"
    path.write_text(json.dumps(SAMPLE), encoding="utf-8")
    return path


def run(argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = cli.main(argv)
    return code, out.getvalue()


class CliTest(unittest.TestCase):
    def test_prints_every_receipt(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, output = run([str(write_receipts(tmp))])
        self.assertEqual(code, 0)
        self.assertIn("0xaaa111", output)
        self.assertIn("0xbbb222", output)

    def test_failed_only_filters(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, output = run([str(write_receipts(tmp)), "--failed-only"])
        self.assertEqual(code, 0)
        self.assertNotIn("0xaaa111", output)
        self.assertIn("0xbbb222", output)

    def test_json_summary(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, output = run([str(write_receipts(tmp)), "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(output)["failed"], 1)

    def test_quiet_skips_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, output = run([str(write_receipts(tmp)), "--quiet"])
        self.assertEqual(code, 0)
        self.assertNotIn("0xaaa111", output)

    def test_missing_file_exits_two(self):
        code, _ = run(["/nonexistent/receipts.json"])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
