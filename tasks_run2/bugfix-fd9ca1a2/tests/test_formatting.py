import unittest
from datetime import date

from todo.formatting import format_task, progress_bar
from todo.manager import Task


class FormatTaskTests(unittest.TestCase):
    def test_pending_plain(self):
        self.assertEqual(format_task(Task(1, "Buy milk")), "[ ] #1 Buy milk (medium)")

    def test_done_marker(self):
        self.assertTrue(format_task(Task(2, "x", done=True)).startswith("[x] #2"))

    def test_due_date(self):
        t = Task(3, "x", priority="high", due=date(2026, 3, 4))
        self.assertEqual(format_task(t), "[ ] #3 x (high) due 2026-03-04")

    def test_tags(self):
        t = Task(4, "x", tags=["a", "b"])
        self.assertEqual(format_task(t), "[ ] #4 x (medium) #a #b")

    def test_everything(self):
        t = Task(5, "x", "low", date(2026, 1, 2), True, ["t"])
        self.assertEqual(format_task(t), "[x] #5 x (low) due 2026-01-02 #t")


class ProgressBarTests(unittest.TestCase):
    def test_zero_total(self):
        self.assertEqual(progress_bar(0, 0), "[----------] 0%")

    def test_half(self):
        self.assertEqual(progress_bar(1, 2), "[#####-----] 50%")

    def test_full(self):
        self.assertEqual(progress_bar(4, 4), "[##########] 100%")

    def test_empty(self):
        self.assertEqual(progress_bar(0, 5), "[----------] 0%")

    def test_custom_width(self):
        self.assertEqual(progress_bar(1, 4, width=8), "[##------] 25%")

    def test_partial_rounds_down_bar(self):
        self.assertEqual(progress_bar(1, 3), "[###-------] 33%")

    def test_negative_total_treated_as_empty(self):
        self.assertEqual(progress_bar(1, -1, width=4), "[----] 0%")


if __name__ == "__main__":
    unittest.main()
