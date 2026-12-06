"""Feature-task specs.

These play the role of *recorded LLM responses* so the prototype runs offline and is
byte-for-byte repeatable. `llm.py` shows how the same JSON shape is produced live and cached.

Spec shape: slug, title, module, requirements (markdown), interfaces, edits (search/replace
blocks against the base repo), tests {filename: source}. Negative controls carry
`negative_control` + `expected_gate`: deliberately flawed tasks the validator MUST reject.
"""

MGR = "todo/manager.py"
FMT = "todo/formatting.py"
MGR_TAIL = '        return {"total": total, "done": done, "pending": total - done, "completion_rate": rate}\n'
FMT_TAIL = '    return "[" + "#" * filled + "-" * (width - filled) + f"] {pct}%"\n'


def append_method(code):
    return {"file": MGR, "old": MGR_TAIL, "new": MGR_TAIL + "\n" + code}


FEATURES = [
    {
        "slug": "due_soon",
        "title": "Add `TodoManager.due_soon` to list upcoming tasks",
        "module": MGR,
        "interfaces": ["due_soon"],
        "requirements": """# Feature: upcoming tasks view

## Background
Users can see overdue tasks but have no way to see what is coming up. Add a method that
lists pending tasks due within a window of days.

## Requirements
Add `TodoManager.due_soon(today, days)` where `today` is a `datetime.date` and `days` an `int`.

- Return tasks that are **not completed**, have a due date, and whose due date `d` satisfies
  `today <= d <= today + days` (both ends inclusive).
- Order the result by due date ascending, ties broken by task id ascending.
- Tasks with no due date, completed tasks, and overdue tasks (due before `today`) are excluded.
- If `days` is negative, raise `TodoError`.

## Out of scope
No changes to `overdue`, persistence, or formatting.
""",
        "edits": [
            {"file": MGR, "old": "from datetime import date\n", "new": "from datetime import date, timedelta\n"},
            append_method('''    def due_soon(self, today, days):
        if days < 0:
            raise TodoError("days must not be negative")
        limit = today + timedelta(days=days)
        soon = [t for t in self._tasks.values()
                if not t.done and t.due is not None and today <= t.due <= limit]
        return sorted(soon, key=lambda t: (t.due, t.id))
'''),
        ],
        "tests": {"test_feature_due_soon.py": '''import unittest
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
'''},
    },
    {
        "slug": "update",
        "title": "Add `TodoManager.update` to edit title and priority",
        "module": MGR,
        "interfaces": ["update"],
        "requirements": """# Feature: edit an existing task

## Background
Tasks cannot be edited after creation; users must delete and re-add them.

## Requirements
Add `TodoManager.update(task_id, title=None, priority=None)` returning the updated `Task`.

- `None` for an argument means "leave unchanged".
- A new `title` is stripped of surrounding whitespace; a title that is empty after stripping
  raises `TodoError`.
- An unknown `priority` (not in `PRIORITIES`) raises `TodoError`.
- An unknown `task_id` raises `TodoError`.
- The update is **atomic**: if any argument is invalid, the task is left completely unchanged.

## Out of scope
Updating due dates, tags, or completion state.
""",
        "edits": [append_method('''    def update(self, task_id, title=None, priority=None):
        task = self.get(task_id)
        if title is not None:
            title = title.strip()
            if not title:
                raise TodoError("title must not be empty")
        if priority is not None and priority not in PRIORITIES:
            raise TodoError(f"invalid priority: {priority}")
        if title is not None:
            task.title = title
        if priority is not None:
            task.priority = priority
        return task
''')],
        "tests": {"test_feature_update.py": '''import unittest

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
'''},
    },
    {
        "slug": "search",
        "title": "Add `TodoManager.search` for title search",
        "module": MGR,
        "interfaces": ["search"],
        "requirements": """# Feature: search tasks by title

## Requirements
Add `TodoManager.search(query)` returning a list of matching `Task` objects.

- Matching is a **case-insensitive substring** match against the task **title only** (not tags).
- `query` is stripped of surrounding whitespace before matching.
- An empty or whitespace-only query raises `TodoError`.
- Both pending and completed tasks are searched.
- Results are ordered by task id ascending.
""",
        "edits": [append_method('''    def search(self, query):
        needle = query.strip().lower()
        if not needle:
            raise TodoError("query must not be empty")
        return [t for t in self.list_tasks() if needle in t.title.lower()]
''')],
        "tests": {"test_feature_search.py": '''import unittest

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
'''},
    },
    {
        "slug": "clear_completed",
        "title": "Add `TodoManager.clear_completed`",
        "module": MGR,
        "interfaces": ["clear_completed"],
        "requirements": """# Feature: bulk-remove completed tasks

## Requirements
Add `TodoManager.clear_completed()` which deletes every completed task and returns the
**number of tasks removed** as an `int`.

- Pending tasks are untouched.
- Returns `0` when nothing is completed.
- Ids of removed tasks are never reused by later `add` calls.
""",
        "edits": [append_method('''    def clear_completed(self):
        finished = [tid for tid, t in self._tasks.items() if t.done]
        for tid in finished:
            del self._tasks[tid]
        return len(finished)
''')],
        "tests": {"test_feature_clear_completed.py": '''import unittest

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
'''},
    },
    {
        "slug": "format_task_list",
        "title": "Add `format_task_list` renderer",
        "module": FMT,
        "interfaces": ["format_task_list"],
        "requirements": """# Feature: render a list of tasks

## Requirements
Add `format_task_list(tasks)` to `todo/formatting.py`.

- Returns the `format_task` output of each task, joined with a single `"\\n"`, in the given order.
- No trailing newline.
- For an empty list, return the string `"No tasks."`.
""",
        "edits": [{"file": FMT, "old": FMT_TAIL, "new": FMT_TAIL + '''

def format_task_list(tasks):
    if not tasks:
        return "No tasks."
    return "\\n".join(format_task(t) for t in tasks)
'''}],
        "tests": {"test_feature_format_task_list.py": '''import unittest

from todo.formatting import format_task, format_task_list
from todo.manager import Task


class FormatTaskListTests(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(format_task_list([]), "No tasks.")

    def test_joined_in_order_without_trailing_newline(self):
        a, b = Task(1, "a"), Task(2, "b", done=True)
        out = format_task_list([b, a])
        self.assertEqual(out, format_task(b) + "\\n" + format_task(a))
        self.assertFalse(out.endswith("\\n"))

    def test_single(self):
        t = Task(1, "solo")
        self.assertEqual(format_task_list([t]), format_task(t))
'''},
    },

    # ---------------- negative controls: the validator must reject all three -------------
    {
        "slug": "reject_blank_title",
        "title": "Reject whitespace-only titles (VACUOUS: behaviour already exists)",
        "module": MGR,
        "interfaces": [],
        "negative_control": True,
        "expected_gate": "G1_baseline_fails",
        "requirements": """# Feature: reject blank titles

`TodoManager.add` must raise `TodoError` when the title is empty or only whitespace.
""",
        "edits": [{"file": MGR, "old": '    """Raised for invalid todo operations."""\n',
                   "new": '    """Raised for invalid todo operations (e.g. blank titles)."""\n'}],
        "tests": {"test_feature_reject_blank_title.py": '''import unittest

from todo.manager import TodoManager, TodoError


class BlankTitleTests(unittest.TestCase):
    def test_blank_rejected(self):
        with self.assertRaises(TodoError):
            TodoManager().add("   ")
'''},
    },
    {
        "slug": "reopen_underspecified",
        "title": "Reopen completed tasks (UNDER-SPECIFIED: spec never names the API)",
        "module": MGR,
        "interfaces": [],
        "negative_control": True,
        "expected_gate": "G5_spec_alignment",
        "requirements": """# Feature: undo completion

Users sometimes mark a task done by mistake. Let them put a completed task back to pending.
Trying to do this to a task that is not completed is an error.
""",
        "edits": [append_method('''    def reopen(self, task_id):
        task = self.get(task_id)
        if not task.done:
            raise TodoError(f"task is not completed: {task_id}")
        task.done = False
        return task
''')],
        "tests": {"test_feature_reopen.py": '''import unittest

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
'''},
    },
    {
        "slug": "count_by_priority_flaky",
        "title": "Count tasks per priority (FLAKY: tests use unseeded randomness)",
        "module": MGR,
        "interfaces": ["count_by_priority"],
        "negative_control": True,
        "expected_gate": "G4_deterministic",
        "requirements": """# Feature: priority histogram

Add `TodoManager.count_by_priority()` returning a dict with a key for every name in
`PRIORITIES` mapping to the number of tasks with that priority (0 when there are none).
""",
        "edits": [append_method('''    def count_by_priority(self):
        counts = {name: 0 for name in PRIORITIES}
        for t in self._tasks.values():
            counts[t.priority] += 1
        return counts
''')],
        "tests": {"test_feature_count_by_priority.py": '''import random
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
'''},
    },
]
