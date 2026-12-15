"""Codino AI API — a standalone FastAPI service for the Codino tutor.

Run locally:
    uvicorn app.main:app --reload --port 8000

The service is stateless: it forwards a prepared, safety-minded prompt to an
OpenAI-compatible model and returns the answer. The model key never leaves
the server.
"""
from __future__ import annotations

import hmac
import logging
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from . import __version__
from .config import Settings, get_settings
from .prompts import build_system_prompt, trim_history
from .providers.base import (
    AIProvider,
    ProviderError,
    ProviderHTTPError,
    ProviderTimeoutError,
)
from .providers.openai_compatible import OpenAICompatibleProvider
from .rate_limit import RateLimiter
from .schemas import ChatRequest, ChatResponse, ErrorResponse, HealthResponse, Usage

logger = logging.getLogger("codino_ai")

ERROR_RESPONSES = {
    401: {"model": ErrorResponse, "description": "توکن دسترسی نامعتبر است."},
    422: {"model": ErrorResponse, "description": "درخواست نامعتبر است."},
    429: {"model": ErrorResponse, "description": "تعداد درخواست‌ها زیاد است."},
    502: {"model": ErrorResponse, "description": "خطا در سرویس هوش مصنوعی."},
    503: {"model": ErrorResponse, "description": "دستیار فعال نیست."},
    504: {"model": ErrorResponse, "description": "پاسخ سرویس هوش مصنوعی طول کشید."},
}


def _error(
    status_code: int,
    code: str,
    message: str,
    headers: dict[str, str] | None = None,
) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={"error": message, "code": code},
        headers=headers,
    )


def _client_key(request: Request, trust_proxy: bool) -> str:
    if trust_proxy:
        forwarded = request.headers.get("X-Forwarded-For", "")
        hops = [hop.strip() for hop in forwarded.split(",") if hop.strip()]
        if hops:
            # The right-most hop is the address added by the trusted proxy;
            # earlier hops may have been supplied by the client.
            return hops[-1]
    return request.client.host if request.client else "unknown"


def create_app(settings: Settings | None = None, provider: AIProvider | None = None) -> FastAPI:
    settings = settings or get_settings()

    logging.basicConfig(
        level=getattr(logging, settings.log_level, logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    if provider is None and settings.ai_enabled:
        provider = OpenAICompatibleProvider(
            base_url=settings.ai_base_url,
            api_key=settings.ai_api_key,
            model=settings.ai_model,
            timeout=settings.ai_timeout,
        )

    app = FastAPI(
        title="Codino AI API",
        version=__version__,
        description="سرویس مستقل دستیار آموزشی Codino؛ سازگار با هر مدل OpenAI-compatible.",
        docs_url="/docs",
        redoc_url=None,
        openapi_url="/openapi.json",
    )
    app.state.settings = settings
    app.state.provider = provider
    app.state.limiter = RateLimiter(
        limit=settings.rate_limit_requests,
        window=settings.rate_limit_window,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=False,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["Content-Type", "X-Codino-Token"],
        max_age=600,
    )

    @app.exception_handler(RequestValidationError)
    async def _validation_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
        logger.info("request validation failed on %s", request.url.path)
        return _error(
            422,
            "validation_error",
            "درخواست نامعتبر است. متن پیام و ساختار آن را بررسی کنید.",
        )

    @app.get("/", tags=["meta"], summary="معرفی سرویس")
    async def root() -> dict[str, Any]:
        return {
            "name": "Codino AI API",
            "version": __version__,
            "ai_enabled": app.state.provider is not None,
            "docs": "/docs",
            "health": "/health",
            "chat": "POST /v1/chat",
        }

    @app.get("/health", response_model=HealthResponse, tags=["meta"], summary="سلامت سرویس")
    async def health() -> HealthResponse:
        active: AIProvider | None = app.state.provider
        return HealthResponse(
            status="ok",
            ai_enabled=active is not None,
            provider=active.name if active is not None else None,
            model=active.model if active is not None else None,
        )

    @app.post(
        "/v1/chat",
        response_model=ChatResponse,
        responses=ERROR_RESPONSES,
        tags=["chat"],
        summary="گفت‌وگو با دستیار",
    )
    async def chat(payload: ChatRequest, request: Request) -> Any:
        if settings.client_token:
            supplied = request.headers.get("X-Codino-Token", "")
            if not supplied or not hmac.compare_digest(supplied, settings.client_token):
                return _error(401, "unauthorized", "توکن دسترسی ارسال نشده یا درست نیست.")

        client_key = _client_key(request, settings.trust_proxy)
        retry_after = app.state.limiter.hit(client_key)
        if retry_after is not None:
            return _error(
                429,
                "rate_limited",
                "تعداد درخواست‌ها زیاد است؛ کمی صبر کنید و دوباره تلاش کنید.",
                headers={"Retry-After": str(retry_after)},
            )

        active: AIProvider | None = app.state.provider
        if active is None:
            return _error(503, "ai_disabled", "دستیار هوش مصنوعی در این نسخه فعال نیست.")

        if payload.messages[-1].role != "user":
            return _error(422, "validation_error", "آخرین پیام گفت‌وگو باید از طرف کاربر باشد.")

        system_prompt = build_system_prompt(payload.mode, payload.context)
        history = trim_history([message.model_dump() for message in payload.messages])
        messages = [{"role": "system", "content": system_prompt}, *history]

        try:
            result = await active.complete(
                messages,
                max_tokens=settings.ai_max_tokens,
                temperature=settings.ai_temperature,
            )
        except ProviderTimeoutError:
            logger.warning("provider timeout model=%s", active.model)
            return _error(504, "ai_timeout", "پاسخ دستیار طول کشید؛ لطفاً دوباره تلاش کنید.")
        except ProviderHTTPError as exc:
            logger.warning("provider HTTP error status=%s detail=%s", exc.status_code, exc.message)
            if exc.status_code == 429:
                return _error(503, "ai_busy", "دستیار کمی شلوغ است؛ لطفاً چند لحظه بعد دوباره تلاش کنید.")
            if exc.status_code in (401, 403):
                return _error(502, "ai_auth", "اتصال دستیار به سرویس هوش مصنوعی برقرار نشد.")
            return _error(502, "ai_error", "سرویس هوش مصنوعی پاسخ نداد؛ لطفاً دوباره تلاش کنید.")
        except ProviderError as exc:
            logger.warning("provider failure: %s", exc)
            logger.debug("provider failure detail", exc_info=True)
            return _error(502, "ai_error", "سرویس هوش مصنوعی پاسخ نداد؛ لطفاً دوباره تلاش کنید.")

        usage = Usage(**result.usage) if result.usage else None
        return ChatResponse(reply=result.reply, model=result.model, mode=payload.mode, usage=usage)

    return app


app = create_app()


if __name__ == "__main__":  # pragma: no cover
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=False)
