import random
import unittest

from todo.manager import TodoManager


class CountTests(unittest.TestCase):
    def test_counts(self):
        m = TodoManager()
        m.add("a", priority="high")
        m.add("b", priority="high")
        self.assertEqual(m.count_by_priority(), {"low": 0, "medium": 0, "high": 2})

    def test_empty(self):
        self.assertEqual(TodoManager().count_by_priority(), {"low": 0, "medium": 0, "high": 0})

    # The flaw: assertions depend on unseeded randomness.
    def test_sample_1(self): self.assertLess(random.random(), 0.5)
    def test_sample_2(self): self.assertLess(random.random(), 0.5)
    def test_sample_3(self): self.assertLess(random.random(), 0.5)
    def test_sample_4(self): self.assertLess(random.random(), 0.5)
    def test_sample_5(self): self.assertLess(random.random(), 0.5)
    def test_sample_6(self): self.assertLess(random.random(), 0.5)
