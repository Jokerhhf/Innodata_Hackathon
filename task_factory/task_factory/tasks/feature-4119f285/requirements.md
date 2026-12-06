# Feature: edit an existing task

## Background
Tasks cannot be edited after creation; users must delete and re-add them.

## Requirements
Add `TodoManager.update(task_id, title=None, priority=None)` returning the updated `Task`.

- `None` for an argument means "leave unchanged".
- A new `title` is stripped of surrounding whitespace; a title that is empty after stripping
  raises `TodoError`.
- An unknown `priority` (not in `PRIORITIES`) raises `TodoError`.
- An unknown `task_id` raises `TodoError`.
- The update is **atomic**: if any argument is invalid, the task is left completely unchanged.

## Out of scope
Updating due dates, tags, or completion state.
