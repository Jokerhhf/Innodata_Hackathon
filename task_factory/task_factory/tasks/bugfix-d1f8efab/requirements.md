# Bug: incorrect behaviour in `stats`

## Report
After a recent change, `stats` in `todo/manager.py` no longer behaves correctly. The existing test suite now reports 1 failing test(s):

- `tests.test_manager.PriorityAndStatsTests.test_stats_values` ({'total': 3, 'done': 1, 'pending': 2, 'completion_rate': 33.0} != {'total': 3, 'done': 1, 'pending': 2, 'completion_rate': 33.3})

## Task
Find and fix the defect so the whole test suite passes. Do not modify the tests.
