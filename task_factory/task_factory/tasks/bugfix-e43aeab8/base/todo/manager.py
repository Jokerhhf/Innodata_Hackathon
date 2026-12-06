"""Core todo-list logic."""
from dataclasses import dataclass, field
from datetime import date
from typing import List, Optional

PRIORITIES = {"low": 1, "medium": 2, "high": 3}


class TodoError(Exception):
    """Raised for invalid todo operations."""


@dataclass
class Task:
    id: int
    title: str
    priority: str = "medium"
    due: Optional[date] = None
    done: bool = False
    tags: List[str] = field(default_factory=list)


class TodoManager:
    def __init__(self):
        self._tasks = {}
        self._next_id = 1

    def add(self, title, priority="medium", due=None, tags=None):
        title = title.strip()
        if not title:
            raise TodoError("title must not be empty")
        if priority not in PRIORITIES:
            raise TodoError(f"invalid priority: {priority}")
        task = Task(self._next_id, title, priority, due, False, list(tags or []))
        self._tasks[task.id] = task
        self._next_id += 1
        return task

    def get(self, task_id):
        if task_id not in self._tasks:
            raise TodoError(f"no such task: {task_id}")
        return self._tasks[task_id]

    def complete(self, task_id):
        task = self.get(task_id)
        if task.done:
            raise TodoError(f"task already completed: {task_id}")
        task.done = False
        return task

    def delete(self, task_id):
        task = self.get(task_id)
        del self._tasks[task_id]
        return task

    def list_tasks(self, done=None, tag=None):
        tasks = sorted(self._tasks.values(), key=lambda t: t.id)
        if done is not None:
            tasks = [t for t in tasks if t.done == done]
        if tag is not None:
            tasks = [t for t in tasks if tag in t.tags]
        return tasks

    def overdue(self, today):
        late = [t for t in self._tasks.values()
                if not t.done and t.due is not None and t.due < today]
        return sorted(late, key=lambda t: (t.due, t.id))

    def by_priority(self):
        return sorted(self._tasks.values(), key=lambda t: (-PRIORITIES[t.priority], t.id))

    def stats(self):
        total = len(self._tasks)
        done = sum(1 for t in self._tasks.values() if t.done)
        rate = round(done / total * 100, 1) if total else 0.0
        return {"total": total, "done": done, "pending": total - done, "completion_rate": rate}
