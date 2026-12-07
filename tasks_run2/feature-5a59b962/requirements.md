# Feature: search tasks by title

## Requirements
Add `TodoManager.search(query)` returning a list of matching `Task` objects.

- Matching is a **case-insensitive substring** match against the task **title only** (not tags).
- `query` is stripped of surrounding whitespace before matching.
- An empty or whitespace-only query raises `TodoError`.
- Both pending and completed tasks are searched.
- Results are ordered by task id ascending.
