"""Text rendering helpers."""


def format_task(task):
    box = "x" if task.done else " "
    text = f"[{box}] #{task.id} {task.title} ({task.priority})"
    if task.due is not None:
        text += f" due {task.due.isoformat()}"
    if task.tags:
        text += " " + " ".join(f"#{t}" for t in task.tags)
    return text


def progress_bar(done, total, width=10):
    if total <= 0:
        return "[" + "-" * width + "] 0%"
    filled = int(width * done / total)
    pct = round(100 * done / total)
    return "[" + "#" * filled + "-" * (width - filled) + f"] {pct}%"
