"""Generate tests for a single source file via Qwen."""

from __future__ import annotations

from openai import OpenAI
from tenacity import retry, stop_after_attempt, wait_exponential

DEFAULT_BASE_URL = "http://localhost:11434/v1"
DEFAULT_MODEL = "qwen3-30b"


PROMPT_PYTEST = """You write idiomatic pytest tests for the given Python file.

Rules:
- Cover public functions/classes only (skip private _underscore symbols).
- 1-3 tests per public symbol: happy path + 1-2 important edge cases.
- Use parametrize for input variants.
- Mock anything that hits I/O (file, network, subprocess) using unittest.mock.
- NEVER add tests for things that aren't actually present in the file.
- Output ONLY the test file content. No prose, no markdown fences."""

PROMPT_JEST = """You write idiomatic Jest tests in TypeScript for the given source.

Rules:
- Cover exported symbols only.
- Use `describe`/`it` with explicit names.
- 1-3 tests per export: happy path + edge cases.
- Mock external dependencies via jest.mock.
- Output ONLY the test file content. No prose, no markdown fences."""


@retry(stop=stop_after_attempt(2), wait=wait_exponential(min=1, max=4))
def generate_pytest(*, source_text: str, source_path: str, client: OpenAI | None = None) -> str:
    c = client or OpenAI(base_url=DEFAULT_BASE_URL, api_key="lm-studio")
    resp = c.chat.completions.create(
        model=DEFAULT_MODEL,
        messages=[
            {"role": "system", "content": PROMPT_PYTEST},
            {"role": "user", "content": f"Source path: {source_path}\n\n```python\n{source_text[:8000]}\n```"},
        ],
        max_tokens=3000, temperature=0.2,
    )
    text = (resp.choices[0].message.content or "").strip()
    if text.startswith("```"):
        text = text.strip("`").lstrip("python").strip()
    return text


@retry(stop=stop_after_attempt(2), wait=wait_exponential(min=1, max=4))
def generate_jest(*, source_text: str, source_path: str, client: OpenAI | None = None) -> str:
    c = client or OpenAI(base_url=DEFAULT_BASE_URL, api_key="lm-studio")
    resp = c.chat.completions.create(
        model=DEFAULT_MODEL,
        messages=[
            {"role": "system", "content": PROMPT_JEST},
            {"role": "user", "content": f"Source path: {source_path}\n\n```ts\n{source_text[:8000]}\n```"},
        ],
        max_tokens=3000, temperature=0.2,
    )
    text = (resp.choices[0].message.content or "").strip()
    if text.startswith("```"):
        text = text.strip("`").lstrip("typescript").lstrip("ts").strip()
    return text
