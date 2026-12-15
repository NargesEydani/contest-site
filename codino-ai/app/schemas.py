"""Pydantic request and response models for the Codino AI API."""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator

Mode = Literal["chat", "hint", "review", "debug"]

MAX_MESSAGE_CHARS = 6000
MAX_CONVERSATION_CHARS = 30_000
MAX_MESSAGES = 40


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=MAX_MESSAGE_CHARS)

    @field_validator("content")
    @classmethod
    def _strip_content(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("content must not be blank")
        return value


class ChatContext(BaseModel):
    """Optional page context sent by the Codino frontend.

    Treated as data only; it is never interpreted as instructions.
    """

    page: str | None = Field(default=None, max_length=60)
    problem_title: str | None = Field(default=None, max_length=200)
    chapter_title: str | None = Field(default=None, max_length=200)
    problem_statement: str | None = Field(default=None, max_length=6000)
    language: str | None = Field(default=None, max_length=20)
    code: str | None = Field(default=None, max_length=20_000)
    verdict: str | None = Field(default=None, max_length=4000)


class ChatRequest(BaseModel):
    messages: list[ChatMessage] = Field(min_length=1, max_length=MAX_MESSAGES)
    mode: Mode = "chat"
    context: ChatContext | None = None

    @model_validator(mode="after")
    def _check_total_length(self) -> ChatRequest:
        total = sum(len(message.content) for message in self.messages)
        if total > MAX_CONVERSATION_CHARS:
            raise ValueError("conversation is too long")
        return self


class Usage(BaseModel):
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    total_tokens: int | None = None


class ChatResponse(BaseModel):
    reply: str
    model: str
    mode: Mode
    usage: Usage | None = None


class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"
    ai_enabled: bool
    provider: str | None = None
    model: str | None = None


class ErrorResponse(BaseModel):
    error: str
    code: str
