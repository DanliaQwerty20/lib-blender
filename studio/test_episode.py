import json
import unittest
from unittest.mock import Mock

import episode
import render

PLAN = render.ROOT.parent / "production/kakhovka/episode.json"


class TimelineTests(unittest.TestCase):
    def test_complete_plan(self):
        shots = episode.load(PLAN)
        self.assertEqual(list(shots), [f"A{i}" for i in range(1, 9)])
        self.assertEqual(shots["A6"]["range"], [23, 29])

    def test_invalid_edits(self):
        for key, value in [
            ("range", [24, 29]),
            ("frames", [1, 143]),
            ("source", "absent.py"),
            ("id", "A1"),
        ]:
            with self.subTest(key=key):
                data = json.loads(PLAN.read_text(encoding="utf-8"))
                data["shots"][5][key] = value
                plan = Mock()
                plan.parent = PLAN.parent
                plan.read_text.return_value = json.dumps(data)
                with self.assertRaises(ValueError):
                    episode.load(plan)
