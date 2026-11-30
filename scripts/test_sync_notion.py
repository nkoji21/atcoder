import datetime as dt
import unittest
from unittest.mock import patch

from sync_notion import band, difficulty, first_accepts, report, submissions, JST


class SyncTests(unittest.TestCase):
    def test_difficulty(self):
        self.assertIsNone(difficulty({}))
        self.assertEqual(difficulty({"difficulty": 400}), 400)
        self.assertEqual(difficulty({"difficulty": 0}), 147)
        self.assertEqual(difficulty({"difficulty": 800}), 800)
        self.assertEqual(band(799), "茶")
        self.assertEqual(band(800), "緑")

    def test_first_ac(self):
        entries = [
            {"problem_id": "x", "result": "AC", "epoch_second": 20},
            {"problem_id": "x", "result": "AC", "epoch_second": 10},
            {"problem_id": "y", "result": "WA", "epoch_second": 15},
        ]
        self.assertEqual(first_accepts(entries), {"x": 10})

    @patch("sync_notion.request")
    def test_pagination(self, request):
        entries = [{"id": i, "epoch_second": i + 1} for i in range(500)]
        request.side_effect = [entries, [entries[-1], {"id": 500, "epoch_second": 501}]]
        self.assertEqual(len(submissions("test")), 501)
        self.assertIn("from_second=500", request.call_args.args[0])

    def test_report_excludes_old_ac(self):
        now = dt.datetime(2026, 11, 30, tzinfo=JST)
        epoch = int(now.timestamp())
        result = report({"old": epoch - 8 * 86400, "new": epoch - 86400},
                        {"new": {"difficulty": 900}}, now)
        self.assertIn("Total unique AC: 2", result)
        self.assertIn("New AC (last 7 days): 1", result)
        self.assertIn("緑 1", result)


if __name__ == "__main__":
    unittest.main()
