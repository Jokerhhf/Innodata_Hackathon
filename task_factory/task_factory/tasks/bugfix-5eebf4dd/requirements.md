# Bug: incorrect behaviour in `get`

## Report
After a recent change, `get` in `todo/manager.py` no longer behaves correctly. The existing test suite now reports 18 failing test(s):

- `tests.test_manager.LifecycleTests.test_complete_marks_done` (no such task: 1)
- `tests.test_manager.LifecycleTests.test_complete_twice_fails` (no such task: 1)
- `tests.test_manager.LifecycleTests.test_delete_missing` (42)
- `tests.test_manager.LifecycleTests.test_delete_removes` (no such task: 1)
- `tests.test_manager.LifecycleTests.test_get_missing` (99)
- `tests.test_manager.LifecycleTests.test_ids_not_reused_after_delete` (no such task: 2)

## Task
Find and fix the defect so the whole test suite passes. Do not modify the tests.
