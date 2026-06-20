"""Unit tests for the output checks — pure functions, no API calls."""

from prompt_library.checks import run_check


def test_contains():
    assert run_check("hello world", {"type": "contains", "value": "world"})[0]
    assert not run_check("hello", {"type": "contains", "value": "world"})[0]


def test_not_contains():
    assert run_check("safe text", {"type": "not_contains", "value": "```"})[0]
    assert not run_check("```json", {"type": "not_contains", "value": "```"})[0]


def test_is_json():
    assert run_check('{"a": 1}', {"type": "is_json"})[0]
    assert run_check('```json\n{"a": 1}\n```', {"type": "is_json"})[0]  # fenced tolerated
    assert not run_check("not json", {"type": "is_json"})[0]


def test_word_limits():
    assert run_check("one two three", {"type": "max_words", "value": 3})[0]
    assert not run_check("one two three four", {"type": "max_words", "value": 3})[0]
    assert run_check("one two three", {"type": "min_words", "value": 2})[0]
    assert not run_check("one", {"type": "min_words", "value": 2})[0]


def test_regex():
    assert run_check("# Heading", {"type": "regex", "pattern": r"^#\s"})[0]
    assert not run_check("no heading", {"type": "regex", "pattern": r"^#\s"})[0]


def test_one_of():
    assert run_check("positive", {"type": "one_of", "values": ["positive", "negative"]})[0]
    assert run_check("  Negative ", {"type": "one_of", "values": ["positive", "negative"]})[0]
    assert not run_check("maybe", {"type": "one_of", "values": ["positive", "negative"]})[0]


def test_non_empty():
    assert run_check("text", {"type": "non_empty"})[0]
    assert not run_check("   ", {"type": "non_empty"})[0]


def test_unknown_check_fails_safe():
    passed, detail = run_check("x", {"type": "does_not_exist"})
    assert not passed
    assert "unknown" in detail.lower()
