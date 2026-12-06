import unittest

from todo.manager import TodoManager, TodoError


class ReopenTests(unittest.TestCase):
    def test_reopen(self):
        m = TodoManager()
        m.add("x")
        m.complete(1)
        self.assertFalse(m.reopen(1).done)

    def test_reopen_pending_fails(self):
        m = TodoManager()
        m.add("x")
        with self.assertRaises(TodoError):
            m.reopen(1)
