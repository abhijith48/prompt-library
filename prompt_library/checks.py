"""Output checks — small, deterministic validators that define what a correct
response looks like for a given prompt.

Each check takes the model's output string plus the check's config and returns a
(passed, detail) tuple. Checks are pure functions with no I/O, so they're trivial
to unit-test and reason about.
"""

from __future__ import annotations

import json
import re
from typing import Any, Callable, Dict, Tuple

CheckResult = Tuple[bool, str]


def _contains(output: str, cfg: Dict[str, Any]) -> CheckResult:
    needle = str(cfg["value"])
    ok = needle.lower() in output.lower()
    return ok, f"expected to contain '{needle}'"


def _not_contains(output: str, cfg: Dict[str, Any]) -> CheckResult:
    needle = str(cfg["value"])
    ok = needle.lower() not in output.lower()
    return ok, f"expected NOT to contain '{needle}'"


def _is_json(output: str, cfg: Dict[str, Any]) -> CheckResult:
    text = output.strip()
    # Tolerate ```json fenced blocks, a common model habit.
    if text.startswith("```"):
        text = text.strip("`")
        text = text[4:] if text.lower().startswith("json") else text
    try:
        json.loads(text)
        return True, "valid JSON"
    except json.JSONDecodeError as exc:
        return False, f"invalid JSON: {exc}"


def _max_words(output: str, cfg: Dict[str, Any]) -> CheckResult:
    limit = int(cfg["value"])
    n = len(output.split())
    return n <= limit, f"{n} words (max {limit})"


def _min_words(output: str, cfg: Dict[str, Any]) -> CheckResult:
    floor = int(cfg["value"])
    n = len(output.split())
    return n >= floor, f"{n} words (min {floor})"


def _regex(output: str, cfg: Dict[str, Any]) -> CheckResult:
    pattern = str(cfg["pattern"])
    ok = re.search(pattern, output) is not None
    return ok, f"expected to match /{pattern}/"


def _non_empty(output: str, cfg: Dict[str, Any]) -> CheckResult:
    return bool(output.strip()), "expected non-empty output"


def _one_of(output: str, cfg: Dict[str, Any]) -> CheckResult:
    options = [str(o).lower() for o in cfg["values"]]
    ok = output.strip().lower() in options
    return ok, f"expected one of {cfg['values']}"


_REGISTRY: Dict[str, Callable[[str, Dict[str, Any]], CheckResult]] = {
    "contains": _contains,
    "not_contains": _not_contains,
    "is_json": _is_json,
    "max_words": _max_words,
    "min_words": _min_words,
    "regex": _regex,
    "non_empty": _non_empty,
    "one_of": _one_of,
}


def run_check(output: str, cfg: Dict[str, Any]) -> CheckResult:
    """Dispatch a single check against the output."""
    ctype = cfg.get("type")
    fn = _REGISTRY.get(ctype)
    if fn is None:
        return False, f"unknown check type '{ctype}'"
    return fn(output, cfg)
