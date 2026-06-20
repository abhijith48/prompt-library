"""Compare two versions of a prompt on the same inputs.

Prompt iteration is only meaningful if you can tell whether a change made things
better or worse. This runs two template versions against identical inputs and
reports how many checks each version passed — the smallest useful unit of
A/B prompt evaluation.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List

from .runner import RunResult, run_template
from .schema import PromptTemplate


@dataclass
class ComparisonRow:
    inputs: Dict[str, Any]
    a_passed: int
    a_total: int
    b_passed: int
    b_total: int

    @property
    def winner(self) -> str:
        if self.a_passed == self.b_passed:
            return "tie"
        return "A" if self.a_passed > self.b_passed else "B"


def compare(
    version_a: PromptTemplate,
    version_b: PromptTemplate,
    inputs_list: List[Dict[str, Any]],
) -> List[ComparisonRow]:
    """Run two template versions on the same inputs and tally check pass rates."""
    rows: List[ComparisonRow] = []
    for inputs in inputs_list:
        ra: RunResult = run_template(version_a, inputs)
        rb: RunResult = run_template(version_b, inputs)
        rows.append(
            ComparisonRow(
                inputs=inputs,
                a_passed=sum(c.passed for c in ra.checks),
                a_total=len(ra.checks),
                b_passed=sum(c.passed for c in rb.checks),
                b_total=len(rb.checks),
            )
        )
    return rows
