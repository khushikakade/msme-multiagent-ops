"""Provider-agnostic LLM interface with Gemini primary and mock mode."""

from abc import ABC, abstractmethod


class LLMProvider(ABC):
    """Abstract interface for LLM text/structured generation."""

    @abstractmethod
    def generate(self, prompt: str) -> str:
        """Generate a response for the given prompt."""


class MockLLMProvider(LLMProvider):
    """Deterministic mock LLM provider for unit/integration testing."""

    def generate(self, prompt: str) -> str:
        return f"[mock-llm] {prompt[:80]}"


class GeminiLLMProvider(LLMProvider):
    """Google Gemini provider (requires GOOGLE_API_KEY in environment)."""

    def __init__(self, model: str = "gemini-2.0-flash") -> None:
        self.model = model

    def generate(self, prompt: str) -> str:
        raise NotImplementedError(
            "Configure google-genai SDK and GOOGLE_API_KEY to enable live Gemini calls."
        )
