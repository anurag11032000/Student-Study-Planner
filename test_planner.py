import unittest
from datetime import date

import pandas as pd

from planner import analyse_tasks, build_schedule


class PlannerTests(unittest.TestCase):
    def setUp(self):
        self.tasks = pd.DataFrame([
            {"title": "Soon", "deadline": "2026-12-02", "grade_weight": 30, "difficulty": 3, "estimated_hours": 8, "progress": 25},
            {"title": "Done", "deadline": "2026-12-10", "grade_weight": 10, "difficulty": 1, "estimated_hours": 4, "progress": 100},
        ])

    def test_remaining_effort_and_completed_task(self):
        result = analyse_tasks(self.tasks, date(2026, 12, 1)).set_index("title")
        self.assertEqual(result.loc["Soon", "remaining_hours"], 6)
        self.assertEqual(result.loc["Done", "remaining_hours"], 0)
        self.assertEqual(result.loc["Done", "risk"], 0)
        self.assertEqual(result.loc["Done", "priority"], 0)

    def test_schedule_never_exceeds_weekly_budget(self):
        result = analyse_tasks(self.tasks, date(2026, 12, 1))
        schedule = build_schedule(result, 3, date(2026, 12, 1))
        self.assertLessEqual(schedule["Suggested hours"].sum(), 3.01)


if __name__ == "__main__":
    unittest.main()
