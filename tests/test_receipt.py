import json
import tempfile
import unittest
from pathlib import Path

from receipt import ReceiptError, load_receipts, parse_receipt, select, totals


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


class ParseReceiptTest(unittest.TestCase):
    def test_hex_fields_are_converted(self):
        item = parse_receipt(SAMPLE[0])
        self.assertEqual(item.gas_used, 21000)
        self.assertEqual(item.block_number, 16)
        self.assertEqual(item.log_count, 2)
        self.assertFalse(item.failed)

    def test_failed_receipt_flagged(self):
        self.assertTrue(parse_receipt(SAMPLE[1]).failed)

    def test_bool_status(self):
        self.assertEqual(parse_receipt({"status": False, "gasUsed": 1}).status, 0)

    def test_missing_logs_defaults_to_zero(self):
        self.assertEqual(parse_receipt({"gasUsed": 5}).log_count, 0)

    def test_bad_status_raises(self):
        with self.assertRaises(ReceiptError):
            parse_receipt({"status": "0x2"})

    def test_non_numeric_gas_raises(self):
        with self.assertRaises(ReceiptError):
            parse_receipt({"gasUsed": "lots"})


class LoadReceiptsTest(unittest.TestCase):
    def test_reads_list_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "receipts.json"
            path.write_text(json.dumps(SAMPLE), encoding="utf-8")
            self.assertEqual(len(load_receipts(path)), 2)

    def test_reads_wrapped_object(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "receipts.json"
            path.write_text(json.dumps({"receipts": SAMPLE}), encoding="utf-8")
            self.assertEqual(len(load_receipts(path)), 2)


class SelectTotalsTest(unittest.TestCase):
    def test_failed_only(self):
        rows = [parse_receipt(item) for item in SAMPLE]
        self.assertEqual([row.tx_hash for row in select(rows, True)], ["0xbbb222"])

    def test_totals_aggregate(self):
        rows = [parse_receipt(item) for item in SAMPLE]
        summary = totals(rows)
        self.assertEqual(summary["count"], 2)
        self.assertEqual(summary["failed"], 1)
        self.assertEqual(summary["gas_used"], 23000)
        self.assertEqual(summary["logs"], 2)


if __name__ == "__main__":
    unittest.main()
