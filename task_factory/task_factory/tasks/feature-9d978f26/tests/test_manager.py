import unittest
from datetime import date

from todo.manager import TodoManager, TodoError


class AddTests(unittest.TestCase):
    def setUp(self):
        self.m = TodoManager()

    def test_add_assigns_sequential_ids(self):
        self.assertEqual(self.m.add("a").id, 1)
        self.assertEqual(self.m.add("b").id, 2)

    def test_add_strips_title(self):
        self.assertEqual(self.m.add("  hello  ").title, "hello")

    def test_add_rejects_empty_title(self):
        with self.assertRaises(TodoError):
            self.m.add("")

    def test_add_rejects_whitespace_title(self):
        with self.assertRaises(TodoError):
            self.m.add("   ")

    def test_add_rejects_bad_priority(self):
        with self.assertRaises(TodoError):
            self.m.add("x", priority="urgent")

    def test_add_defaults(self):
        t = self.m.add("x")
        self.assertEqual((t.priority, t.done, t.due, t.tags), ("medium", False, None, []))

    def test_add_copies_tags(self):
        tags = ["a"]
        t = self.m.add("x", tags=tags)
        tags.append("b")
        self.assertEqual(t.tags, ["a"])

    def test_add_keeps_tags(self):
        self.assertEqual(self.m.add("x", tags=["a", "b"]).tags, ["a", "b"])


class LifecycleTests(unittest.TestCase):
    def setUp(self):
        self.m = TodoManager()
        self.t1 = self.m.add("one")
        self.t2 = self.m.add("two")

    def test_get_missing(self):
        with self.assertRaises(TodoError):
            self.m.get(99)

    def test_complete_marks_done(self):
        self.m.complete(1)
        self.assertTrue(self.m.get(1).done)
        self.assertFalse(self.m.get(2).done)

    def test_complete_twice_fails(self):
        self.m.complete(1)
        with self.assertRaises(TodoError):
            self.m.complete(1)

    def test_delete_removes(self):
        removed = self.m.delete(1)
        self.assertEqual(removed.id, 1)
        with self.assertRaises(TodoError):
            self.m.get(1)

    def test_delete_missing(self):
        with self.assertRaises(TodoError):
            self.m.delete(42)

    def test_ids_not_reused_after_delete(self):
        self.m.delete(2)
        self.assertEqual(self.m.add("three").id, 3)


class ListTests(unittest.TestCase):
    def setUp(self):
        self.m = TodoManager()
        self.m.add("a", tags=["home"])
        self.m.add("b", tags=["work"])
        self.m.add("c", tags=["work", "home"])
        self.m.complete(2)

    def test_list_all_ordered(self):
        self.assertEqual([t.id for t in self.m.list_tasks()], [1, 2, 3])

    def test_list_done(self):
        self.assertEqual([t.id for t in self.m.list_tasks(done=True)], [2])

    def test_list_pending(self):
        self.assertEqual([t.id for t in self.m.list_tasks(done=False)], [1, 3])

    def test_list_by_tag(self):
        self.assertEqual([t.id for t in self.m.list_tasks(tag="work")], [2, 3])

    def test_list_tag_and_done(self):
        self.assertEqual([t.id for t in self.m.list_tasks(done=False, tag="work")], [3])


class OverdueTests(unittest.TestCase):
    TODAY = date(2026, 1, 10)

    def setUp(self):
        self.m = TodoManager()
        self.m.add("late", due=date(2026, 1, 5))
        self.m.add("today", due=date(2026, 1, 10))
        self.m.add("future", due=date(2026, 1, 20))
        self.m.add("nodue")
        self.m.add("later-late", due=date(2026, 1, 8))
        self.m.add("done-late", due=date(2026, 1, 1))
        self.m.complete(6)

    def test_overdue_contents_and_order(self):
        self.assertEqual([t.id for t in self.m.overdue(self.TODAY)], [1, 5])

    def test_due_today_is_not_overdue(self):
        self.assertNotIn(2, [t.id for t in self.m.overdue(self.TODAY)])

    def test_completed_not_overdue(self):
        self.assertNotIn(6, [t.id for t in self.m.overdue(self.TODAY)])

    def test_no_due_not_overdue(self):
        self.assertNotIn(4, [t.id for t in self.m.overdue(self.TODAY)])

    def test_overdue_tie_broken_by_id(self):
        self.m.add("same-day", due=date(2026, 1, 5))
        self.assertEqual([t.id for t in self.m.overdue(self.TODAY)], [1, 7, 5])


class PriorityAndStatsTests(unittest.TestCase):
    def test_by_priority_order(self):
        m = TodoManager()
        m.add("l", priority="low")
        m.add("h1", priority="high")
        m.add("m", priority="medium")
        m.add("h2", priority="high")
        self.assertEqual([t.id for t in m.by_priority()], [2, 4, 3, 1])

    def test_stats_empty(self):
        self.assertEqual(TodoManager().stats(),
                         {"total": 0, "done": 0, "pending": 0, "completion_rate": 0.0})

    def test_stats_values(self):
        m = TodoManager()
        for n in "abc":
            m.add(n)
        m.complete(1)
        self.assertEqual(m.stats(),
                         {"total": 3, "done": 1, "pending": 2, "completion_rate": 33.3})

    def test_stats_all_done(self):
        m = TodoManager()
        m.add("a")
        m.complete(1)
        self.assertEqual(m.stats()["completion_rate"], 100.0)
        self.assertEqual(m.stats()["pending"], 0)


if __name__ == "__main__":
    unittest.main()
