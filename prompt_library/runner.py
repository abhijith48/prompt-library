"""Run a prompt template against the LLM and validate the response with its checks.

The runner is the bridge between the deterministic template contract and the live
model. It renders the prompt, calls the API, then grades the output against every
declared check — turning "does this prompt work?" into a concrete pass/fail.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Any, Dict, List

from dotenv import load_dotenv

from .checks import run_check
from .schema import PromptTemplate

load_dotenv()


@dataclass
class CheckOutcome:
    type: str
    passed: bool
    detail: str


@dataclass
class RunResult:
    template: str
    version: str
    inputs: Dict[str, Any]
    output: str
    checks: List[CheckOutcome] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return all(c.passed for c in self.checks) if self.checks else True


def _client():
    from openai import OpenAI

    key = os.getenv("OPENAI_API_KEY")
    if not key:
        raise RuntimeError(
            "OPENAI_API_KEY is not set. Copy .env.example to .env and add your key."
        )
    return OpenAI(api_key=key)


def call_llm(template: PromptTemplate, user_message: str) -> str:
    """Send a single rendered prompt to the chat model and return the text."""
    client = _client()
    resp = client.chat.completions.create(
        model=template.model,
        temperature=template.temperature,
        messages=[
            {"role": "system", "content": template.system_prompt},
            {"role": "user", "content": user_message},
        ],
    )
    return resp.choices[0].message.content or ""


def run_template(template: PromptTemplate, inputs: Dict[str, Any]) -> RunResult:
    """Render, call, and grade a template for a single set of inputs."""
    user_message = template.render_user(inputs)
    output = call_llm(template, user_message)

    outcomes = [
        CheckOutcome(type=chk.get("type", "?"), passed=ok, detail=detail)
        for chk in template.checks
        for ok, detail in [run_check(output, chk)]
    ]
    return RunResult(
        template=template.name,
        version=template.version,
        inputs=inputs,
        output=output,
        checks=outcomes,
    )


def run_examples(template: PromptTemplate) -> List[RunResult]:
    """Run a template against all of its declared examples."""
    return [run_template(template, ex.inputs) for ex in template.examples]
