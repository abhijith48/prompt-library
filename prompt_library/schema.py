"""Template schema and validation.

A prompt template is a small, self-describing contract: it declares the variables
it needs, the messages it sends, and the *checks* that define what a correct
response looks like. Keeping that contract explicit is what turns a pile of clever
prompts into a testable library.
"""

from __future__ import annotations

import re
import string
from dataclasses import dataclass, field
from typing import Any, Dict, List

VALID_CATEGORIES = {
    "extraction",
    "summarization",
    "classification",
    "generation",
    "conversation",
}

VALID_CHECK_TYPES = {
    "contains",
    "not_contains",
    "is_json",
    "max_words",
    "min_words",
    "regex",
    "non_empty",
    "one_of",
}


class TemplateError(ValueError):
    """Raised when a template is structurally invalid."""


@dataclass
class Example:
    inputs: Dict[str, Any]


@dataclass
class PromptTemplate:
    name: str
    category: str
    version: str
    description: str
    system_prompt: str
    user_template: str
    variables: List[str]
    model: str = "gpt-4o-mini"
    temperature: float = 0.0
    checks: List[Dict[str, Any]] = field(default_factory=list)
    examples: List[Example] = field(default_factory=list)
    path: str = ""

    # ---- validation -------------------------------------------------------

    def validate(self) -> None:
        """Raise TemplateError if anything about this template is malformed.

        This runs with no network access, so it's the cheap first line of defence
        against a broken prompt shipping into the library.
        """
        if not self.name:
            raise TemplateError("template is missing 'name'")
        if self.category not in VALID_CATEGORIES:
            raise TemplateError(
                f"{self.name}: invalid category '{self.category}'. "
                f"Expected one of {sorted(VALID_CATEGORIES)}"
            )
        if not re.fullmatch(r"\d+\.\d+", self.version or ""):
            raise TemplateError(
                f"{self.name}: version must look like '1.0', got '{self.version}'"
            )
        if not self.system_prompt.strip():
            raise TemplateError(f"{self.name}: empty system_prompt")
        if not self.user_template.strip():
            raise TemplateError(f"{self.name}: empty user_template")

        declared = set(self.variables)
        used = self._placeholders(self.user_template)
        missing = used - declared
        if missing:
            raise TemplateError(
                f"{self.name}: user_template uses undeclared variables {sorted(missing)}"
            )
        unused = declared - used
        if unused:
            raise TemplateError(
                f"{self.name}: declared variables never used {sorted(unused)}"
            )

        for chk in self.checks:
            ctype = chk.get("type")
            if ctype not in VALID_CHECK_TYPES:
                raise TemplateError(
                    f"{self.name}: unknown check type '{ctype}'. "
                    f"Expected one of {sorted(VALID_CHECK_TYPES)}"
                )

        for ex in self.examples:
            missing_inputs = declared - set(ex.inputs)
            if missing_inputs:
                raise TemplateError(
                    f"{self.name}: example is missing inputs {sorted(missing_inputs)}"
                )

    @staticmethod
    def _placeholders(template: str) -> set[str]:
        """Return the set of {placeholder} names in a template string."""
        return {
            field_name
            for _, field_name, _, _ in string.Formatter().parse(template)
            if field_name
        }

    # ---- rendering --------------------------------------------------------

    def render_user(self, inputs: Dict[str, Any]) -> str:
        """Fill the user template with the provided inputs."""
        return self.user_template.format(**inputs)
