from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any

from openai import OpenAI

# Optional .env autoload for local/dev runs (PowerShell `python -m src.main`, etc.)
try:
    from dotenv import load_dotenv
except Exception:  # pragma: no cover
    load_dotenv = None


class LLMConfigError(RuntimeError):
    pass


@dataclass(frozen=True)
class LLMConfig:
    base_url: str
    api_key: str
    model: str


def load_llm_config() -> LLMConfig:
    # Load `.env` if present (does not override already-exported variables).
    if load_dotenv is not None:
        load_dotenv(override=False)

    base_url = os.getenv("OPENAI_BASE_URL", "https://chat.velocity.online/api/v1/").rstrip("/")
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise LLMConfigError(
            "Missing OPENAI_API_KEY. Set OPENAI_BASE_URL=https://chat.velocity.online/api/v1/ and OPENAI_API_KEY=<velocity key>."
        )

    model = os.getenv("MODEL") or os.getenv("OPENAI_MODEL") or "openai.openai/gpt-5.2"
    return LLMConfig(base_url=base_url, api_key=api_key, model=model)


def build_openai_client(cfg: LLMConfig) -> OpenAI:
    # OpenAI python SDK supports OpenAI-compatible providers via base_url.
    return OpenAI(api_key=cfg.api_key, base_url=cfg.base_url)


def _extract_output_text(resp: Any) -> str:
    if resp is None:
        return ""

    # Responses API style
    output_text = getattr(resp, "output_text", None)
    if isinstance(output_text, str) and output_text.strip():
        return output_text.strip()

    # Chat Completions style
    try:
        choice0 = resp.choices[0]
        msg = getattr(choice0, "message", None)
        content = getattr(msg, "content", None)
        if isinstance(content, str):
            return content.strip()
    except Exception:
        pass

    # Fallback best-effort
    txt = str(resp)
    return txt.strip()


def generate_text(*, client: OpenAI, model: str, system_prompt: str, user_prompt: str) -> str:
    """Generate assistant text using an OpenAI-compatible provider.

    Tries Responses API first, then falls back to Chat Completions.
    """

    try:
        resp = client.responses.create(
            model=model,
            input=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        return _extract_output_text(resp)
    except Exception:
        resp = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        return _extract_output_text(resp)
