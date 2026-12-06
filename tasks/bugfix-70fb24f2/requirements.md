# Bug: incorrect behaviour in `format_task`

## Report
After a recent change, `format_task` in `todo/formatting.py` no longer behaves correctly. The existing test suite now reports 5 failing test(s):

- `tests.test_formatting.FormatTaskTests.test_done_marker` ('NoneType' object has no attribute 'isoformat')
- `tests.test_formatting.FormatTaskTests.test_due_date` ('[ ] #3 x (high)' != '[ ] #3 x (high) due 2026-03-04')
- `tests.test_formatting.FormatTaskTests.test_everything` ('[x] #5 x (low) #t' != '[x] #5 x (low) due 2026-01-02 #t')
- `tests.test_formatting.FormatTaskTests.test_pending_plain` ('NoneType' object has no attribute 'isoformat')
- `tests.test_formatting.FormatTaskTests.test_tags` ('NoneType' object has no attribute 'isoformat')

## Task
Find and fix the defect so the whole test suite passes. Do not modify the tests.
