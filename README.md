# Prompt Library & Testing Suite

A curated, **versioned** collection of production prompt templates — with an
automated, check-based test runner that tells you whether a prompt actually does
what it claims.

Most prompt collections are a folder of `.txt` files nobody trusts. This treats
prompts like code: each template declares its inputs, its messages, and the
**checks** that define a correct response — so prompts can be validated, tested,
and A/B compared as they evolve.

---

## Why this exists

Prompt engineering only compounds if it's **systematic**. A good prompt isn't "the
clever one" — it's the one you can re-run on new inputs and trust. This library
makes three things first-class:

1. **Structure** — every prompt is a self-describing contract (variables, model,
   checks, examples).
2. **Testability** — a runner grades outputs against declared checks (valid JSON,
   single-label, word budget, must-contain, regex…).
3. **Iteration** — a `compare` tool runs two versions on the same inputs and tells
   you which passed more checks.

It's the companion discipline to my
[prompt-eval-framework](https://github.com/abhijith48/prompt-eval-framework): that
benchmarks prompt *performance*; this organizes and regression-tests a *library*.

---

## What's inside

```
templates/
  extraction/      invoice_data, resume_parser        -> strict JSON output
  summarization/   article_summary, meeting_notes     -> faithful, structured
  classification/  sentiment, intent                  -> single-label routing
  generation/      ad_copy, blog_outline              -> constrained creative
prompt_library/
  schema.py    template contract + validation
  checks.py    deterministic output validators
  loader.py    load templates from YAML
  runner.py    render -> call model -> grade checks
  compare.py   A/B two versions on the same inputs
cli.py         list / validate / run
tests/         schema + check tests (no API calls)
```

**Stack:** Python · OpenAI · PyYAML · Rich · pytest

---

## A template looks like this

```yaml
name: sentiment_classifier
category: classification
version: "1.0"
system_prompt: |
  Respond with EXACTLY ONE word, lowercase: "positive", "negative", or "neutral".
user_template: |
  Message: {message}
variables: [message]
checks:
  - type: one_of
    values: ["positive", "negative", "neutral"]
  - type: max_words
    value: 1
examples:
  - inputs: { message: "Best support experience I've had!" }
```

The `checks` block *is* the test. Change the prompt, re-run, and you immediately
know if it still behaves.

---

## Quick start

```bash
git clone https://github.com/abhijith48/prompt-library.git
cd prompt-library
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

### List and validate (no API key needed)

```bash
python cli.py list
python cli.py validate
```

### Run a prompt's examples (needs an OpenAI key)

```bash
cp .env.example .env   # add OPENAI_API_KEY
python cli.py run sentiment_classifier
```

```
sentiment_classifier v1.0 — running 3 example(s)

PASS inputs="Best support experience I've had! Sorted in minutes!"
    ✓ one_of: expected one of ['positive', 'negative', 'neutral']
    ✓ max_words: 1 words (max 1)
    positive

3/3 examples passed all checks
```

---

## Available checks

| Check | Purpose |
|-------|---------|
| `contains` / `not_contains` | substring must / must not appear |
| `is_json` | output parses as JSON (tolerates ```json fences) |
| `max_words` / `min_words` | enforce a length budget |
| `one_of` | output must equal one of a fixed label set |
| `regex` | output must match a pattern |
| `non_empty` | output must not be blank |

Adding a new check is one function in `checks.py` plus its name in the schema.

---

## Tests

```bash
pytest -q
```

Tests validate the schema rules and every shipped template (undeclared variables,
bad categories, malformed versions, renderability) — and exercise each check
function. They run **without any API calls**, so CI is fast and free.

---

## Prompt-engineering principles applied here

- **Constrain the output shape.** Single-label classifiers return one lowercase
  word; extractors return JSON-only. Predictable shapes are safe to branch on.
- **Make correctness explicit.** If you can't write a check for it, you can't
  trust it at scale.
- **Version everything.** A prompt is a dependency; treat changes like code
  changes and compare before you ship.
- **Resist hallucination by instruction.** Extraction prompts say *use null, never
  invent* — the cheapest guardrail there is.

---

Built by [Abhijith B Lal](https://abhijith48.github.io) — Prompt Engineer (ex-NVIDIA).
