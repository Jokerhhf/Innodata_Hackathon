import unittest

from todo.manager import TodoManager, TodoError


class UpdateTests(unittest.TestCase):
    def setUp(self):
        self.m = TodoManager()
        self.m.add("old", priority="low")

    def test_update_title_strips(self):
        self.assertEqual(self.m.update(1, title="  new  ").title, "new")

    def test_update_priority(self):
        self.assertEqual(self.m.update(1, priority="high").priority, "high")

    def test_none_leaves_unchanged(self):
        t = self.m.update(1)
        self.assertEqual((t.title, t.priority), ("old", "low"))

    def test_returns_stored_task(self):
        self.assertIs(self.m.update(1, title="x"), self.m.get(1))

    def test_empty_title_raises(self):
        with self.assertRaises(TodoError):
            self.m.update(1, title="   ")

    def test_bad_priority_raises(self):
        with self.assertRaises(TodoError):
            self.m.update(1, priority="urgent")

    def test_missing_task_raises(self):
        with self.assertRaises(TodoError):
            self.m.update(9, title="x")

    def test_invalid_update_is_atomic(self):
        with self.assertRaises(TodoError):
            self.m.update(1, title="changed", priority="urgent")
        t = self.m.get(1)
        self.assertEqual((t.title, t.priority), ("old", "low"))
