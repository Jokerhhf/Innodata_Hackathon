# Bug: incorrect behaviour in `complete`

## Report
After a recent change, `complete` in `todo/manager.py` no longer behaves correctly. The existing test suite now reports 10 failing test(s):

- `tests.test_manager.LifecycleTests.test_complete_marks_done` (False is not true)
- `tests.test_manager.LifecycleTests.test_complete_twice_fails` (TodoError not raised)
- `tests.test_manager.ListTests.test_list_done` (Lists differ: [] != [2])
- `tests.test_manager.ListTests.test_list_pending` (Lists differ: [1, 2, 3] != [1, 3])
- `tests.test_manager.ListTests.test_list_tag_and_done` (Lists differ: [2, 3] != [3])
- `tests.test_manager.OverdueTests.test_completed_not_overdue` (6 unexpectedly found in [6, 1, 5])

## Task
Find and fix the defect so the whole test suite passes. Do not modify the tests.
