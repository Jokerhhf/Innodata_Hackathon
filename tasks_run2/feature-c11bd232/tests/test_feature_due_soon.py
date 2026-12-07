import unittest
from datetime import date

from todo.manager import TodoManager, TodoError


class DueSoonTests(unittest.TestCase):
    TODAY = date(2026, 1, 10)

    def setUp(self):
        self.m = TodoManager()
        self.m.add("today", due=date(2026, 1, 10))
        self.m.add("in3", due=date(2026, 1, 13))
        self.m.add("in7", due=date(2026, 1, 17))
        self.m.add("in8", due=date(2026, 1, 18))
        self.m.add("overdue", due=date(2026, 1, 9))
        self.m.add("nodue")
        self.m.add("done", due=date(2026, 1, 11))
        self.m.complete(7)

    def ids(self, days):
        return [t.id for t in self.m.due_soon(self.TODAY, days)]

    def test_window_is_inclusive_on_both_ends(self):
        self.assertEqual(self.ids(7), [1, 2, 3])

    def test_zero_days_returns_only_today(self):
        self.assertEqual(self.ids(0), [1])

    def test_excludes_completed_overdue_and_undated(self):
        self.assertEqual(self.ids(30), [1, 2, 3, 4])

    def test_ties_broken_by_id(self):
        self.m.add("tie", due=date(2026, 1, 13))
        self.assertEqual(self.ids(7), [1, 2, 8, 3])

    def test_negative_days_raises(self):
        with self.assertRaises(TodoError):
            self.m.due_soon(self.TODAY, -1)
