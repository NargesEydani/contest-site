from __future__ import annotations

import asyncio
import json
from typing import Any

import httpx
import pytest

from app.providers.base import ProviderError, ProviderHTTPError, ProviderResult, ProviderTimeoutError
from app.providers.openai_compatible import OpenAICompatibleProvider

MESSAGES = [{"role": "system", "content": "تو کودی هستی"}, {"role": "user", "content": "سلام"}]


def run(coro: Any) -> ProviderResult:
    return asyncio.run(coro)


def make_provider(handler: Any, **overrides: Any) -> OpenAICompatibleProvider:
    transport = httpx.MockTransport(handler)
    options: dict[str, Any] = {
        "base_url": "https://ai.example.test/v1/",
        "api_key": "sk-test-secret",
        "model": "test-model",
        "timeout": 5.0,
        "transport": transport,
    }
    options.update(overrides)
    return OpenAICompatibleProvider(**options)


def test_complete_sends_request_and_parses_reply() -> None:
    captured: dict[str, Any] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["url"] = str(request.url)
        captured["auth"] = request.headers.get("authorization")
        captured["content_type"] = request.headers.get("content-type")
        captured["payload"] = json.loads(request.content.decode("utf-8"))
        return httpx.Response(
            200,
            json={
                "model": "test-model-2026",
                "choices": [{"message": {"role": "assistant", "content": "  سلام! چطور کمکت کنم؟  "}}],
                "usage": {"prompt_tokens": 21, "completion_tokens": 7, "total_tokens": 28, "extra": 1},
            },
        )

    provider = make_provider(handler)
    result = run(provider.complete(MESSAGES, max_tokens=500, temperature=0.3))

    assert captured["url"] == "https://ai.example.test/v1/chat/completions"
    assert captured["auth"] == "Bearer sk-test-secret"
    assert captured["content_type"].startswith("application/json")
    assert captured["payload"] == {
        "model": "test-model",
        "messages": MESSAGES,
        "max_tokens": 500,
        "temperature": 0.3,
        "stream": False,
    }
    assert result == ProviderResult(
        reply="سلام! چطور کمکت کنم؟",
        model="test-model-2026",
        usage={"prompt_tokens": 21, "completion_tokens": 7, "total_tokens": 28},
    )


def test_complete_falls_back_to_configured_model_and_no_usage() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"choices": [{"message": {"content": "باشه"}}]})

    result = run(make_provider(handler).complete(MESSAGES, max_tokens=100, temperature=0.0))
    assert result.reply == "باشه"
    assert result.model == "test-model"
    assert result.usage is None


def test_http_error_is_raised_and_secret_is_redacted() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            401,
            json={"error": {"message": "Incorrect API key provided: sk-test-secret"}},
        )

    provider = make_provider(handler)
    with pytest.raises(ProviderHTTPError) as excinfo:
        run(provider.complete(MESSAGES, max_tokens=100, temperature=0.0))
    assert excinfo.value.status_code == 401
    assert "sk-test-secret" not in str(excinfo.value)
    assert "sk-test-secret" not in excinfo.value.message


def test_non_json_http_error_uses_reason_phrase() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(503, text="Service Unavailable")

    with pytest.raises(ProviderHTTPError) as excinfo:
        run(make_provider(handler).complete(MESSAGES, max_tokens=100, temperature=0.0))
    assert excinfo.value.status_code == 503
    assert excinfo.value.message


def test_timeout_raises_provider_timeout_error() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("timed out", request=request)

    with pytest.raises(ProviderTimeoutError):
        run(make_provider(handler).complete(MESSAGES, max_tokens=100, temperature=0.0))


def test_connection_failure_raises_provider_error() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("connection refused", request=request)

    with pytest.raises(ProviderError) as excinfo:
        run(make_provider(handler).complete(MESSAGES, max_tokens=100, temperature=0.0))
    assert not isinstance(excinfo.value, ProviderTimeoutError)


@pytest.mark.parametrize(
    "response",
    [
        httpx.Response(200, text="not json"),
        httpx.Response(200, json={"choices": []}),
        httpx.Response(200, json={"choices": [{"message": {"content": "   "}}]}),
        httpx.Response(200, json=["unexpected"]),
    ],
)
def test_unexpected_payloads_raise_provider_error(response: httpx.Response) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return response

    with pytest.raises(ProviderError):
        run(make_provider(handler).complete(MESSAGES, max_tokens=100, temperature=0.0))
