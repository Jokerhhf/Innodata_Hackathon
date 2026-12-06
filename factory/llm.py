"""OPTIONAL live generation (NOT exercised in the offline prototype run).

Produces the same JSON shape as seed_features.FEATURES, with every call cached on disk by a
hash of (model, prompt). Re-running with the same cache gives identical tasks even though the
model itself is non-deterministic.  Requires `pip install anthropic` and ANTHROPIC_API_KEY.
"""
import hashlib, json, os
from pathlib import Path

CACHE = Path(".llm_cache")
MODEL = "claude-sonnet-4-6"

PROMPT = """You are generating a software-engineering task for the repo below.
Task type: {task_type}   Target module: {module}   Difficulty: {difficulty}

REPO MAP:
{repo_map}

Return ONLY JSON with keys: slug, title, module, requirements (markdown), interfaces (list of
new public names), edits (list of {{file, old, new}} search/replace blocks, `old` must occur
exactly once), tests ({{filename: unittest source}}).
Rules: every new public name the tests use MUST be named in `requirements`; tests must be
deterministic (no clock, no randomness); tests must fail on the unmodified repo."""


def complete(prompt, model=MODEL):
    CACHE.mkdir(exist_ok=True)
    key = CACHE / (hashlib.sha256(f"{model}\0{prompt}".encode()).hexdigest() + ".json")
    if key.exists():
        return json.loads(key.read_text())["text"]
    import anthropic
    msg = anthropic.Anthropic().messages.create(
        model=model, max_tokens=4000, temperature=0,
        messages=[{"role": "user", "content": prompt}])
    text = msg.content[0].text
    key.write_text(json.dumps({"text": text}))
    return text
