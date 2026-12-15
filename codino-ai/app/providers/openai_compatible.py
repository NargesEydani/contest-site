"""Provider for any OpenAI-compatible ``/chat/completions`` endpoint."""
from __future__ import annotations

import logging
from typing import Any

import httpx

from .base import (
    AIProvider,
    ProviderError,
    ProviderHTTPError,
    ProviderResult,
    ProviderTimeoutError,
)

logger = logging.getLogger("codino_ai.provider")

USAGE_KEYS = ("prompt_tokens", "completion_tokens", "total_tokens")


class OpenAICompatibleProvider(AIProvider):
    name = "openai-compatible"

    def __init__(
        self,
        *,
        base_url: str,
        api_key: str,
        model: str,
        timeout: float = 60.0,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self._model = model
        self.timeout = float(timeout)
        self.transport = transport

    @property
    def model(self) -> str:
        return self._model

    async def complete(
        self,
        messages: list[dict[str, str]],
        *,
        max_tokens: int,
        temperature: float,
    ) -> ProviderResult:
        url = f"{self.base_url}/chat/completions"
        payload = {
            "model": self._model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "stream": False,
        }
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

        try:
            async with httpx.AsyncClient(timeout=self.timeout, transport=self.transport) as client:
                response = await client.post(url, headers=headers, json=payload)
        except httpx.TimeoutException as exc:
            raise ProviderTimeoutError("upstream request timed out") from exc
        except httpx.HTTPError as exc:
            raise ProviderError(f"upstream connection failed: {exc.__class__.__name__}") from exc

        if response.status_code >= 400:
            raise ProviderHTTPError(response.status_code, self._extract_error(response))

        data: Any
        try:
            data = response.json()
        except ValueError as exc:
            raise ProviderError("upstream returned invalid JSON") from exc

        if not isinstance(data, dict):
            raise ProviderError("upstream returned an unexpected payload")

        choices = data.get("choices")
        if not isinstance(choices, list) or not choices:
            raise ProviderError("upstream response has no choices")

        first = choices[0] if isinstance(choices[0], dict) else {}
        message = first.get("message") if isinstance(first.get("message"), dict) else {}
        reply = message.get("content")
        if not isinstance(reply, str) or not reply.strip():
            raise ProviderError("upstream returned an empty reply")

        model = data.get("model")
        if not isinstance(model, str) or not model.strip():
            model = self._model

        return ProviderResult(reply=reply.strip(), model=model.strip(), usage=self._extract_usage(data))

    def _extract_usage(self, data: dict[str, Any]) -> dict[str, int] | None:
        usage = data.get("usage")
        if not isinstance(usage, dict):
            return None
        result: dict[str, int] = {}
        for key in USAGE_KEYS:
            value = usage.get(key)
            if isinstance(value, int) and not isinstance(value, bool) and value >= 0:
                result[key] = value
        return result or None

    def _extract_error(self, response: httpx.Response) -> str:
        message = ""
        try:
            body = response.json()
        except ValueError:
            body = None
        if isinstance(body, dict):
            error = body.get("error")
            if isinstance(error, dict) and isinstance(error.get("message"), str):
                message = error["message"]
            elif isinstance(error, str):
                message = error
            elif isinstance(body.get("message"), str):
                message = body["message"]
        if not message:
            message = response.reason_phrase or "request failed"
        return self._redact(message)[:300]

    def _redact(self, text: str) -> str:
        if self.api_key and self.api_key in text:
            text = text.replace(self.api_key, "***")
        return text
