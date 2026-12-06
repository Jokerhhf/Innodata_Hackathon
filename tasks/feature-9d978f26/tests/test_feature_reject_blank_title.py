import unittest

from todo.manager import TodoManager, TodoError


class BlankTitleTests(unittest.TestCase):
    def test_blank_rejected(self):
        with self.assertRaises(TodoError):
            TodoManager().add("   ")
