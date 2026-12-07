# Bug: incorrect behaviour in `overdue`

## Report
After a recent change, `overdue` in `todo/manager.py` no longer behaves correctly. The existing test suite now reports 3 failing test(s):

- `tests.test_manager.OverdueTests.test_completed_not_overdue` (6 unexpectedly found in [6])
- `tests.test_manager.OverdueTests.test_overdue_contents_and_order` (Lists differ: [6] != [1, 5])
- `tests.test_manager.OverdueTests.test_overdue_tie_broken_by_id` (Lists differ: [6] != [1, 7, 5])

## Task
Find and fix the defect so the whole test suite passes. Do not modify the tests.
