# Feature: upcoming tasks view

## Background
Users can see overdue tasks but have no way to see what is coming up. Add a method that
lists pending tasks due within a window of days.

## Requirements
Add `TodoManager.due_soon(today, days)` where `today` is a `datetime.date` and `days` an `int`.

- Return tasks that are **not completed**, have a due date, and whose due date `d` satisfies
  `today <= d <= today + days` (both ends inclusive).
- Order the result by due date ascending, ties broken by task id ascending.
- Tasks with no due date, completed tasks, and overdue tasks (due before `today`) are excluded.
- If `days` is negative, raise `TodoError`.

## Out of scope
No changes to `overdue`, persistence, or formatting.
