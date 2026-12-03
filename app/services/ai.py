import hashlib
from datetime import datetime, timezone
from typing import Any

import httpx
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models import AICache


_REWRITE_SYSTEM_PROMPT = (
    "Rewrite only the supplied text. Never invent eligibility rules, "
    "documents, links, guarantees, diagnoses, or treatment advice."
)


def _cache_key(prompt: str, provider: str, model: str) -> str:
    return hashlib.sha256(f"{provider}:{model}:{prompt}".encode("utf-8")).hexdigest()


def _provider_key_and_model(provider: str) -> tuple[str, str]:
    settings = get_settings()
    if provider == "gemini":
        return settings.gemini_api_key, settings.gemini_model
    if provider == "groq":
        return settings.groq_api_key, settings.groq_model
    return "", "template"


def _clean_output(output: Any) -> str:
    if not isinstance(output, str):
        raise ValueError("AI provider returned a non-text response.")
    cleaned = output.strip()
    if not cleaned or len(cleaned) > 20_000:
        raise ValueError("AI provider returned an empty or oversized response.")
    return cleaned


def _remote_explanation(
    prompt: str,
    provider: str,
    key: str,
    system_prompt: str | None = None,
) -> str:
    settings = get_settings()
    instruction = system_prompt or _REWRITE_SYSTEM_PROMPT
    if provider == "gemini":
        response = httpx.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{settings.gemini_model}:generateContent",
            headers={
                "x-goog-api-key": key,
                "Content-Type": "application/json",
            },
            json={
                "system_instruction": {"parts": [{"text": instruction}]},
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {
                    "temperature": settings.ai_temperature,
                    "maxOutputTokens": settings.ai_max_tokens,
                },
            },
            timeout=settings.ai_timeout_seconds,
        )
        response.raise_for_status()
        return _clean_output(response.json()["candidates"][0]["content"]["parts"][0]["text"])
    if provider == "groq":
        response = httpx.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {key}",
                "Content-Type": "application/json",
            },
            json={
                "model": settings.groq_model,
                "messages": [
                    {"role": "system", "content": instruction},
                    {"role": "user", "content": prompt},
                ],
                "temperature": settings.ai_temperature,
                "max_tokens": settings.ai_max_tokens,
            },
            timeout=settings.ai_timeout_seconds,
        )
        response.raise_for_status()
        return _clean_output(response.json()["choices"][0]["message"]["content"])
    raise ValueError(f"Unsupported AI provider: {provider}")


def provider_status() -> dict[str, str | bool | int]:
    settings = get_settings()
    key, model = _provider_key_and_model(settings.ai_provider)
    configured = settings.ai_provider == "noop" or bool(key)
    return {
        "provider": settings.ai_provider,
        "configured": configured,
        "model": model,
        "cache_ttl_seconds": settings.ai_cache_ttl_seconds,
    }


def explain(prompt: str, fallback: str, session: Session) -> tuple[str, str]:
    settings = get_settings()
    provider = settings.ai_provider
    key, model = _provider_key_and_model(provider)
    if provider == "noop" or not key:
        return fallback, "template"

    cache_key = _cache_key(prompt, provider, model)
    cached = session.get(AICache, cache_key)
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    if cached and (
        settings.ai_cache_ttl_seconds == 0
        or (now - cached.created_at).total_seconds() <= settings.ai_cache_ttl_seconds
    ):
        return cached.output_text, "ai"

    try:
        output = _remote_explanation(prompt, provider, key)
        session.add(
            AICache(
                input_hash=cache_key,
                output_text=output,
                provider=provider,
                created_at=now,
            )
        )
        session.commit()
        return output, "ai"
    except (httpx.HTTPError, KeyError, ValueError, TypeError):
        session.rollback()
        return fallback, "template"
