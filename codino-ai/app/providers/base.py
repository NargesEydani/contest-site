"""Provider contract for language model backends."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(slots=True)
class ProviderResult:
    reply: str
    model: str
    usage: dict[str, int] | None = None


class ProviderError(RuntimeError):
    """Base class for upstream model failures."""


class ProviderTimeoutError(ProviderError):
    """The upstream model did not answer in time."""


class ProviderHTTPError(ProviderError):
    """The upstream model returned an HTTP error status."""

    def __init__(self, status_code: int, message: str) -> None:
        self.status_code = int(status_code)
        self.message = message
        super().__init__(f"upstream HTTP {self.status_code}: {message}")


class AIProvider(ABC):
    """Minimal interface every model provider must implement."""

    name = "base"

    @property
    @abstractmethod
    def model(self) -> str:
        """Identifier of the model that answers requests."""

    @abstractmethod
    async def complete(
        self,
        messages: list[dict[str, str]],
        *,
        max_tokens: int,
        temperature: float,
    ) -> ProviderResult:
        """Return a completion for an OpenAI-style list of chat messages."""
