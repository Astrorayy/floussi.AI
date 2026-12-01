"""Configuration de l'assistant IA, lue depuis les variables d'environnement.

Deux fournisseurs sont pris en charge :

- **Gemini** (Google) : recommandé pour la conversation et la transcription vocale.
  Variables : `GEMINI_API_KEY`, `GEMINI_MODEL`.
- **Anthropic** (Claude) : conservé pour compatibilité.
  Variables : `ANTHROPIC_API_KEY`, `ANTHROPIC_MODEL`.

`AI_PROVIDER` vaut `auto` par défaut : Gemini est prioritaire s'il est configuré,
sinon Anthropic. La clé n'est jamais affichée ni journalisée.

Une clé Gemini peut aussi être fournie pour la session uniquement depuis la page
Paramètres (`runtime_gemini_key`). Elle n'est jamais écrite dans un fichier.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field

from database.connection import load_dotenv_file

# Le fichier .env est lu une seule fois au démarrage. Toute modification de .env
# nécessite donc de relancer l'application, ce qui évite qu'une valeur lue vide
# au démarrage (clé absente) reste figée dans les variables d'environnement.
load_dotenv_file()

PROVIDER_ANTHROPIC = "anthropic"
PROVIDER_GEMINI = "gemini"
PROVIDERS = (PROVIDER_GEMINI, PROVIDER_ANTHROPIC)
PROVIDER_LABELS = {
    PROVIDER_GEMINI: "Gemini (Google)",
    PROVIDER_ANTHROPIC: "Claude (Anthropic)",
}

DEFAULT_ANTHROPIC_MODEL = "claude-sonnet-4-5"
DEFAULT_GEMINI_MODEL = "gemini-4-hydrogen"
# Modèle de secours si le modèle principal est indisponible, saturé ou trop lent.
DEFAULT_GEMINI_FALLBACK_MODEL = "gemini-3.5-flash"
DEFAULT_MODEL = DEFAULT_ANTHROPIC_MODEL  # compatibilité avec l'ancien code
DEFAULT_TIMEOUT = 90.0
DEFAULT_SEARCH_TIMEOUT = 8.0


@dataclass(frozen=True)
class AISettings:
    anthropic_api_key: str = field(default="", repr=False)
    gemini_api_key: str = field(default="", repr=False)
    anthropic_model: str = DEFAULT_ANTHROPIC_MODEL
    gemini_model: str = DEFAULT_GEMINI_MODEL
    gemini_fallback_model: str = DEFAULT_GEMINI_FALLBACK_MODEL
    provider: str = PROVIDER_GEMINI
    timeout: float = DEFAULT_TIMEOUT
    search_timeout: float = DEFAULT_SEARCH_TIMEOUT

    @property
    def active_provider(self) -> str:
        return self.provider if self.provider in PROVIDERS else PROVIDER_GEMINI

    @property
    def api_key(self) -> str:
        """Clé du fournisseur actif. Vide en mode démonstration."""
        if self.active_provider == PROVIDER_GEMINI:
            return self.gemini_api_key
        return self.anthropic_api_key

    @property
    def model(self) -> str:
        if self.active_provider == PROVIDER_GEMINI:
            return self.gemini_model
        return self.anthropic_model

    @property
    def provider_label(self) -> str:
        return PROVIDER_LABELS.get(self.active_provider, self.active_provider)

    @property
    def enabled(self) -> bool:
        return bool(self.api_key)

    @property
    def can_transcribe(self) -> bool:
        """La transcription vocale utilise l'API Gemini (audio natif)."""
        return bool(self.gemini_api_key)


def _normalize_provider(value: str | None) -> str | None:
    provider = (value or "").strip().lower()
    return provider if provider in PROVIDERS else None


def _float_env(name: str, default: float) -> float:
    try:
        value = float(os.getenv(name, default))
    except (TypeError, ValueError):
        return default
    return value if value > 0 else default


def load_ai_settings(runtime_gemini_key: str | None = None) -> AISettings:
    """Lit la configuration. `runtime_gemini_key` reste en mémoire uniquement.

    Les variables d'environnement ont été chargées depuis `.env` à l'import du
    module : modifier `.env` à chaud nécessite un redémarrage de l'application.
    """
    anthropic_key = os.getenv("ANTHROPIC_API_KEY", "").strip()
    gemini_key = (runtime_gemini_key or "").strip() or os.getenv("GEMINI_API_KEY", "").strip()

    requested = _normalize_provider(os.getenv("AI_PROVIDER", "auto"))
    if requested is None:
        # auto : Gemini prioritaire, sinon Anthropic, sinon Gemini (mode démo).
        if gemini_key:
            provider = PROVIDER_GEMINI
        elif anthropic_key:
            provider = PROVIDER_ANTHROPIC
        else:
            provider = PROVIDER_GEMINI
    else:
        provider = requested

    anthropic_model = os.getenv("ANTHROPIC_MODEL", "").strip() or DEFAULT_ANTHROPIC_MODEL
    gemini_model = os.getenv("GEMINI_MODEL", "").strip() or DEFAULT_GEMINI_MODEL
    gemini_fallback_model = (
        os.getenv("GEMINI_FALLBACK_MODEL", "").strip() or DEFAULT_GEMINI_FALLBACK_MODEL
    )

    return AISettings(
        anthropic_api_key=anthropic_key,
        gemini_api_key=gemini_key,
        anthropic_model=anthropic_model,
        gemini_model=gemini_model,
        gemini_fallback_model=gemini_fallback_model,
        provider=provider,
        timeout=_float_env("AI_TIMEOUT_SECONDS", DEFAULT_TIMEOUT),
        search_timeout=_float_env("WEB_SEARCH_TIMEOUT_SECONDS", DEFAULT_SEARCH_TIMEOUT),
    )
