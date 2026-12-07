"""Task packaging helpers: diffs, ids, on-disk layout."""
import difflib, hashlib, json
from pathlib import Path


def unified_patch(old, new):
    chunks = []
    for path in sorted(set(old) | set(new)):
        a, b = old.get(path, ""), new.get(path, "")
        if a != b:
            chunks.extend(difflib.unified_diff(a.splitlines(True), b.splitlines(True),
                                               f"a/{path}", f"b/{path}"))
    return "".join(chunks)


def lines_changed(patch):
    return sum(1 for l in patch.splitlines()
               if l[:1] in "+-" and not l.startswith(("+++", "---")))


def make_id(kind, patch, requirements):
    h = hashlib.sha256((kind + "\0" + patch + "\0" + requirements).encode()).hexdigest()[:8]
    return f"{kind}-{h}"


def read_package(root):
    root = Path(root)
    return {p.relative_to(root).as_posix(): p.read_text(encoding="utf-8") for p in sorted(root.glob("todo/*.py"))}


def read_tests(root):
    return {p.name: p.read_text(encoding="utf-8") for p in sorted(Path(root).glob("tests/test_*.py"))}


def write_task(out, meta, base_files, tests_files, patch, requirements):
    d = Path(out) / meta["id"]
    for rel, text in base_files.items():
        (d / "base" / rel).parent.mkdir(parents=True, exist_ok=True)
        (d / "base" / rel).write_bytes(text.encode())
    for name, text in tests_files.items():
        (d / "tests").mkdir(parents=True, exist_ok=True)
        (d / "tests" / name).write_bytes(text.encode())
    (d / "solution.patch").write_bytes(patch.encode())
    (d / "requirements.md").write_bytes(requirements.encode())
    (d / "task.json").write_bytes((json.dumps(meta, indent=2, sort_keys=True) + "\n").encode())
    return d


def load_task(d):
    d = Path(d)
    meta = json.loads((d / "task.json").read_text(encoding="utf-8"))
    base = {p.relative_to(d / "base").as_posix(): p.read_text(encoding="utf-8") for p in sorted((d / "base").rglob("*.py"))}
    tests = {p.name: p.read_text(encoding="utf-8") for p in sorted((d / "tests").glob("test_*.py"))}
    return meta, base, tests, (d / "solution.patch").read_text(encoding="utf-8"), (d / "requirements.md").read_text(encoding="utf-8")


def manifest_hash(out):
    """Hash of every task's id + patch + requirements: identical iff reruns are identical."""
    h = hashlib.sha256()
    for d in sorted(Path(out).iterdir()):
        if (d / "task.json").exists():
            h.update(d.name.encode())
            h.update((d / "solution.patch").read_bytes())
            h.update((d / "requirements.md").read_bytes())
    return h.hexdigest()
