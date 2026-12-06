# Bug: incorrect behaviour in `list_tasks`

## Report
After a recent change, `list_tasks` in `todo/manager.py` no longer behaves correctly. The existing test suite now reports 5 failing test(s):

- `tests.test_manager.ListTests.test_list_all_ordered` (Lists differ: [] != [1, 2, 3])
- `tests.test_manager.ListTests.test_list_by_tag` (Lists differ: [] != [2, 3])
- `tests.test_manager.ListTests.test_list_done` (Lists differ: [1, 2, 3] != [2])
- `tests.test_manager.ListTests.test_list_pending` (Lists differ: [1, 2, 3] != [1, 3])
- `tests.test_manager.ListTests.test_list_tag_and_done` (Lists differ: [2, 3] != [3])

## Task
Find and fix the defect so the whole test suite passes. Do not modify the tests.
