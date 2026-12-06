import unittest

from todo.manager import TodoManager, TodoError


class ClearCompletedTests(unittest.TestCase):
    def setUp(self):
        self.m = TodoManager()
        for n in "abc":
            self.m.add(n)

    def test_removes_only_completed_and_counts(self):
        self.m.complete(1)
        self.m.complete(3)
        self.assertEqual(self.m.clear_completed(), 2)
        self.assertEqual([t.id for t in self.m.list_tasks()], [2])

    def test_zero_when_none_completed(self):
        self.assertEqual(self.m.clear_completed(), 0)
        self.assertEqual(len(self.m.list_tasks()), 3)

    def test_removed_ids_not_reused(self):
        self.m.complete(3)
        self.m.clear_completed()
        self.assertEqual(self.m.add("d").id, 4)

    def test_removed_task_is_gone(self):
        self.m.complete(1)
        self.m.clear_completed()
        with self.assertRaises(TodoError):
            self.m.get(1)
