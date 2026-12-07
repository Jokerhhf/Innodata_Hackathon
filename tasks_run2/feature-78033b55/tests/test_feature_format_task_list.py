import unittest

from todo.formatting import format_task, format_task_list
from todo.manager import Task


class FormatTaskListTests(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(format_task_list([]), "No tasks.")

    def test_joined_in_order_without_trailing_newline(self):
        a, b = Task(1, "a"), Task(2, "b", done=True)
        out = format_task_list([b, a])
        self.assertEqual(out, format_task(b) + "\n" + format_task(a))
        self.assertFalse(out.endswith("\n"))

    def test_single(self):
        t = Task(1, "solo")
        self.assertEqual(format_task_list([t]), format_task(t))
