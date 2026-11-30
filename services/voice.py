"""Transcription vocale de l'assistant.

La transcription utilise l'API Gemini, qui accepte l'audio natif. Elle nécessite
une clé Gemini (`GEMINI_API_KEY` ou clé de session). Sans clé, l'interface
désactive le microphone et l'explique clairement.
"""

from __future__ import annotations

from services.config import AISettings, load_ai_settings
from services.llm_client import GeminiClient, LLMError


class VoiceError(Exception):
    """Erreur de transcription. Le message est destiné à l'utilisateur."""


def transcribe_audio(
    audio_bytes: bytes,
    *,
    mime_type: str = "audio/wav",
    settings: AISettings | None = None,
) -> str:
    """Transcrit un enregistrement audio en français."""
    settings = settings or load_ai_settings()
    if not settings.gemini_api_key:
        raise VoiceError(
            "La transcription vocale nécessite une clé Gemini. "
            "Ajoutez GEMINI_API_KEY dans .env ou saisissez-la dans Paramètres."
        )
    client = GeminiClient(settings.gemini_api_key, settings.gemini_model, settings.timeout)
    try:
        return client.transcribe_audio(audio_bytes, mime_type=mime_type)
    except LLMError as exc:
        raise VoiceError(str(exc)) from None
