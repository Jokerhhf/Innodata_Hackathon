# Bug: incorrect behaviour in `Task`

## Report
After a recent change, `Task` in `todo/manager.py` no longer behaves correctly. The existing test suite now reports 3 failing test(s):

- `tests.test_formatting.FormatTaskTests.test_due_date` ('[x] #3 x (high) due 2026-03-04' != '[ ] #3 x (high) due 2026-03-04')
- `tests.test_formatting.FormatTaskTests.test_pending_plain` ('[x] #1 Buy milk (medium)' != '[ ] #1 Buy milk (medium)')
- `tests.test_formatting.FormatTaskTests.test_tags` ('[x] #4 x (medium) #a #b' != '[ ] #4 x (medium) #a #b')

## Task
Find and fix the defect so the whole test suite passes. Do not modify the tests.
