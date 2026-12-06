# Bug: incorrect behaviour in `add`

## Report
After a recent change, `add` in `todo/manager.py` no longer behaves correctly. The existing test suite now reports 14 failing test(s):

- `tests.test_manager.AddTests.test_add_assigns_sequential_ids` (3 != 2)
- `tests.test_manager.LifecycleTests.test_complete_marks_done` (no such task: 2)
- `tests.test_manager.LifecycleTests.test_ids_not_reused_after_delete` (no such task: 2)
- `tests.test_manager.ListTests.test_list_all_ordered` (no such task: 2)
- `tests.test_manager.ListTests.test_list_by_tag` (no such task: 2)
- `tests.test_manager.ListTests.test_list_done` (no such task: 2)

## Task
Find and fix the defect so the whole test suite passes. Do not modify the tests.
