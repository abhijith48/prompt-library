"""Validate every shipped template and the schema rules — all without API calls.

This is the safety net for the library: a malformed prompt (undeclared variable,
bad category, missing example input) fails CI before it can ship.
"""

import pytest

from prompt_library.loader import load_all
from prompt_library.schema import Example, PromptTemplate, TemplateError

ALL = load_all()


def test_library_is_not_empty():
    assert len(ALL) >= 8


@pytest.mark.parametrize("tmpl", ALL, ids=[t.name for t in ALL])
def test_each_template_validates(tmpl):
    tmpl.validate()  # raises on any problem


@pytest.mark.parametrize("tmpl", ALL, ids=[t.name for t in ALL])
def test_each_template_has_examples_and_checks(tmpl):
    assert tmpl.examples, f"{tmpl.name} has no examples"
    assert tmpl.checks, f"{tmpl.name} has no checks"


@pytest.mark.parametrize("tmpl", ALL, ids=[t.name for t in ALL])
def test_examples_render(tmpl):
    # Rendering must succeed for every declared example.
    for ex in tmpl.examples:
        rendered = tmpl.render_user(ex.inputs)
        assert rendered.strip()


def test_undeclared_variable_is_rejected():
    bad = PromptTemplate(
        name="bad", category="extraction", version="1.0", description="",
        system_prompt="sys", user_template="Hello {name}", variables=[],
    )
    with pytest.raises(TemplateError):
        bad.validate()


def test_bad_category_is_rejected():
    bad = PromptTemplate(
        name="bad", category="not_a_category", version="1.0", description="",
        system_prompt="sys", user_template="Hi", variables=[],
    )
    with pytest.raises(TemplateError):
        bad.validate()


def test_bad_version_is_rejected():
    bad = PromptTemplate(
        name="bad", category="extraction", version="v1", description="",
        system_prompt="sys", user_template="Hi", variables=[],
    )
    with pytest.raises(TemplateError):
        bad.validate()
