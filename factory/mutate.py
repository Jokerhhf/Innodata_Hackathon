"""Deterministic, line-level mutation engine used to create bug-fix tasks."""
import ast, random, re

OPERATORS = [
    ("lt_to_le",      r"(?<![<>=!-])<(?![<=])", "<="),
    ("le_to_lt",      r"<=",                     "<"),
    ("gt_to_ge",      r"(?<![<>=!-])>(?![>=])", ">="),
    ("ge_to_gt",      r">=",                     ">"),
    ("eq_to_ne",      r"==",                     "!="),
    ("ne_to_eq",      r"!=",                     "=="),
    ("and_to_or",     r" and ",                  " or "),
    ("or_to_and",     r" or ",                   " and "),
    ("true_to_false", r"\bTrue\b",               "False"),
    ("false_to_true", r"\bFalse\b",              "True"),
    ("drop_not",      r"\bnot ",                 ""),
    ("is_not_none",   r"is not None",            "is None"),
    ("is_none",       r"(?<!not )is None",       "is not None"),
    ("incr_by_two",   r"\+= 1",                  "+= 2"),
    ("minus_to_plus", r" - ",                    " + "),
    ("drop_negation", r"-PRIORITIES",            "PRIORITIES"),
    ("round_digits",  r", 1\)",                  ", 0)"),
    ("times_100",     r"\* 100",                 "* 10"),
]
SKIP_PREFIX = ("def ", "class ", "from ", "import ", "#", "@")


def _docstring_lines(tree):
    lines = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef)):
            b = node.body
            if b and isinstance(b[0], ast.Expr) and isinstance(getattr(b[0], "value", None), ast.Constant) \
                    and isinstance(b[0].value.value, str):
                lines.update(range(b[0].lineno, b[0].end_lineno + 1))
    return lines


def _enclosing(tree, lineno):
    """Innermost function containing the line; else the class (e.g. dataclass fields); else <module>."""
    best = None
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.lineno <= lineno <= node.end_lineno:
            if best is None or (isinstance(node, ast.FunctionDef) and not isinstance(best, ast.FunctionDef)) \
                    or (type(node) is type(best) and node.lineno >= best.lineno):
                best = node
    return best.name if best else "<module>"


def candidates(files):
    """All syntactically valid single-site mutants, in deterministic order."""
    out = []
    for path in sorted(files):
        src = files[path]
        tree = ast.parse(src)
        skip = _docstring_lines(tree)
        lines = src.splitlines(True)
        for i, line in enumerate(lines, 1):
            if i in skip or line.strip().startswith(SKIP_PREFIX):
                continue
            for name, pat, rep in OPERATORS:
                for occ, m in enumerate(re.finditer(pat, line)):
                    new_line = line[:m.start()] + rep + line[m.end():]
                    mutated = lines[:i - 1] + [new_line] + lines[i:]
                    text = "".join(mutated)
                    try:
                        ast.parse(text)
                    except SyntaxError:
                        continue
                    out.append({"file": path, "line": i, "op": name, "occ": occ,
                                "function": _enclosing(tree, i), "text": text})
    return out


def shuffled(cands, seed):
    rnd = random.Random(seed)
    cands = list(cands)
    rnd.shuffle(cands)
    return cands
