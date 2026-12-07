# Bug: incorrect behaviour in `progress_bar`

## Report
After a recent change, `progress_bar` in `todo/formatting.py` no longer behaves correctly. The existing test suite now reports 4 failing test(s):

- `tests.test_formatting.ProgressBarTests.test_custom_width` ('[##----------] 25%' != '[##------] 25%')
- `tests.test_formatting.ProgressBarTests.test_full` ('[##########--------------------] 100%' != '[##########] 100%')
- `tests.test_formatting.ProgressBarTests.test_half` ('[#####---------------] 50%' != '[#####-----] 50%')
- `tests.test_formatting.ProgressBarTests.test_partial_rounds_down_bar` ('[###-------------] 33%' != '[###-------] 33%')

## Task
Find and fix the defect so the whole test suite passes. Do not modify the tests.
