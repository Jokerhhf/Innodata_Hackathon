import unittest

from todo.manager import TodoManager, TodoError


class SearchTests(unittest.TestCase):
    def setUp(self):
        self.m = TodoManager()
        self.m.add("Buy Milk", tags=["errand"])
        self.m.add("write report")
        self.m.add("buy stamps")
        self.m.complete(3)

    def ids(self, q):
        return [t.id for t in self.m.search(q)]

    def test_case_insensitive(self):
        self.assertEqual(self.ids("MILK"), [1])

    def test_substring_and_order_include_done(self):
        self.assertEqual(self.ids("buy"), [1, 3])

    def test_query_is_stripped(self):
        self.assertEqual(self.ids("  report "), [2])

    def test_tags_not_searched(self):
        self.assertEqual(self.ids("errand"), [])

    def test_no_match(self):
        self.assertEqual(self.ids("zzz"), [])

    def test_blank_query_raises(self):
        with self.assertRaises(TodoError):
            self.m.search("   ")
