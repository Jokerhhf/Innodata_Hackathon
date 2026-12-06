# Feature: bulk-remove completed tasks

## Requirements
Add `TodoManager.clear_completed()` which deletes every completed task and returns the
**number of tasks removed** as an `int`.

- Pending tasks are untouched.
- Returns `0` when nothing is completed.
- Ids of removed tasks are never reused by later `add` calls.
