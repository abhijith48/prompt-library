"""Load prompt templates from YAML files on disk."""

from __future__ import annotations

import os
from typing import List

import yaml

from .schema import Example, PromptTemplate, TemplateError

TEMPLATES_DIR = os.path.join(os.path.dirname(__file__), "..", "templates")


def _from_dict(data: dict, path: str) -> PromptTemplate:
    try:
        examples = [Example(inputs=e["inputs"]) for e in data.get("examples", [])]
        tmpl = PromptTemplate(
            name=data["name"],
            category=data["category"],
            version=str(data["version"]),
            description=data.get("description", ""),
            system_prompt=data["system_prompt"],
            user_template=data["user_template"],
            variables=list(data.get("variables", [])),
            model=data.get("model", "gpt-4o-mini"),
            temperature=float(data.get("temperature", 0.0)),
            checks=list(data.get("checks", [])),
            examples=examples,
            path=path,
        )
    except KeyError as exc:
        raise TemplateError(f"{path}: missing required field {exc}") from exc
    tmpl.validate()
    return tmpl


def load_template(path: str) -> PromptTemplate:
    with open(path, "r", encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
    return _from_dict(data, path)


def load_all(directory: str = TEMPLATES_DIR) -> List[PromptTemplate]:
    """Recursively load every .yaml/.yml template under a directory."""
    templates: List[PromptTemplate] = []
    for root, _, files in os.walk(directory):
        for fname in sorted(files):
            if fname.endswith((".yaml", ".yml")):
                templates.append(load_template(os.path.join(root, fname)))
    return templates
