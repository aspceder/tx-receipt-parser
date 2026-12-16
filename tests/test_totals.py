import unittest

from receipt import Receipt, select, totals


ROWS = [
    Receipt("0xaaa111", 1, 21000, 16, 2),
    Receipt("0xbbb222", 0, 2000, 17, 0),
    Receipt("0xccc333", 0, 500, 18, 1),
]


class TotalsTest(unittest.TestCase):
    def test_counts_all_rows(self):
        summary = totals(ROWS)
        self.assertEqual(summary["count"], 3)
        self.assertEqual(summary["gas_used"], 23500)
        self.assertEqual(summary["logs"], 3)

    def test_failed_subset(self):
        summary = totals(select(ROWS, failed_only=True))
        self.assertEqual(summary["count"], 2)
        self.assertEqual(summary["failed"], 2)

    def test_empty_input(self):
        self.assertEqual(
            totals([]),
            {"count": 0, "failed": 0, "gas_used": 0, "logs": 0},
        )


if __name__ == "__main__":
    unittest.main()
