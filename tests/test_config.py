"""Tests de la configuration IA : priorité Gemini, fournisseur explicite et clé de session."""

from services import config


def _clear_keys(monkeypatch):
    for name in (
        "ANTHROPIC_API_KEY",
        "GEMINI_API_KEY",
        "ANTHROPIC_MODEL",
        "GEMINI_MODEL",
        "GEMINI_FALLBACK_MODEL",
        "AI_PROVIDER",
        "AI_TIMEOUT_SECONDS",
        "WEB_SEARCH_TIMEOUT_SECONDS",
    ):
        monkeypatch.delenv(name, raising=False)


def test_without_keys_gemini_is_the_default_demo_provider(monkeypatch):
    _clear_keys(monkeypatch)
    settings = config.load_ai_settings()
    assert settings.active_provider == config.PROVIDER_GEMINI
    assert settings.enabled is False
    assert settings.can_transcribe is False
    assert settings.api_key == ""
    assert settings.model == config.DEFAULT_GEMINI_MODEL


def test_auto_prefers_gemini_when_both_keys_exist(monkeypatch):
    _clear_keys(monkeypatch)
    monkeypatch.setenv("GEMINI_API_KEY", "gemini-secret")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "anthropic-secret")
    settings = config.load_ai_settings()
    assert settings.active_provider == config.PROVIDER_GEMINI
    assert settings.api_key == "gemini-secret"
    assert settings.enabled is True
    assert settings.can_transcribe is True


def test_auto_falls_back_to_anthropic_without_a_gemini_key(monkeypatch):
    _clear_keys(monkeypatch)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "anthropic-secret")
    settings = config.load_ai_settings()
    assert settings.active_provider == config.PROVIDER_ANTHROPIC
    assert settings.api_key == "anthropic-secret"
    assert settings.model == config.DEFAULT_ANTHROPIC_MODEL
    assert settings.can_transcribe is False


def test_explicit_provider_wins_over_auto_priority(monkeypatch):
    _clear_keys(monkeypatch)
    monkeypatch.setenv("AI_PROVIDER", "anthropic")
    monkeypatch.setenv("GEMINI_API_KEY", "gemini-secret")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "anthropic-secret")
    settings = config.load_ai_settings()
    assert settings.active_provider == config.PROVIDER_ANTHROPIC
    assert settings.api_key == "anthropic-secret"


def test_unknown_provider_value_falls_back_to_auto(monkeypatch):
    _clear_keys(monkeypatch)
    monkeypatch.setenv("AI_PROVIDER", "fournisseur-inconnu")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "anthropic-secret")
    settings = config.load_ai_settings()
    assert settings.active_provider == config.PROVIDER_ANTHROPIC


def test_runtime_gemini_key_enables_the_assistant_for_the_session(monkeypatch):
    _clear_keys(monkeypatch)
    settings = config.load_ai_settings(runtime_gemini_key="  cle-de-session  ")
    assert settings.active_provider == config.PROVIDER_GEMINI
    assert settings.api_key == "cle-de-session"
    assert settings.enabled is True
    assert settings.can_transcribe is True
    # La clé ne doit jamais apparaître dans une représentation de la configuration.
    assert "cle-de-session" not in repr(settings)


def test_models_and_timeouts_can_be_overridden(monkeypatch):
    _clear_keys(monkeypatch)
    monkeypatch.setenv("GEMINI_MODEL", "gemini-test")
    monkeypatch.setenv("ANTHROPIC_MODEL", "claude-test")
    monkeypatch.setenv("AI_TIMEOUT_SECONDS", "12.5")
    monkeypatch.setenv("WEB_SEARCH_TIMEOUT_SECONDS", "3")
    settings = config.load_ai_settings()
    assert settings.model == "gemini-test"
    assert settings.anthropic_model == "claude-test"
    assert settings.timeout == 12.5
    assert settings.search_timeout == 3.0


def test_gemini_fallback_model_defaults_and_can_be_overridden(monkeypatch):
    _clear_keys(monkeypatch)
    assert (
        config.load_ai_settings().gemini_fallback_model
        == config.DEFAULT_GEMINI_FALLBACK_MODEL
    )
    monkeypatch.setenv("GEMINI_FALLBACK_MODEL", "gemini-secours")
    assert config.load_ai_settings().gemini_fallback_model == "gemini-secours"


def test_invalid_or_non_positive_timeouts_use_defaults(monkeypatch):
    _clear_keys(monkeypatch)
    monkeypatch.setenv("AI_TIMEOUT_SECONDS", "abc")
    monkeypatch.setenv("WEB_SEARCH_TIMEOUT_SECONDS", "-4")
    settings = config.load_ai_settings()
    assert settings.timeout == config.DEFAULT_TIMEOUT
    assert settings.search_timeout == config.DEFAULT_SEARCH_TIMEOUT
