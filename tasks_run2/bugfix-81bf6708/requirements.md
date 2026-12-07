# Bug: incorrect behaviour in `by_priority`

## Report
After a recent change, `by_priority` in `todo/manager.py` no longer behaves correctly. The existing test suite now reports 1 failing test(s):

- `tests.test_manager.PriorityAndStatsTests.test_by_priority_order` (Lists differ: [1, 3, 2, 4] != [2, 4, 3, 1])

## Task
Find and fix the defect so the whole test suite passes. Do not modify the tests.
