"""Tests du pont entre les secrets Streamlit Cloud et l'environnement."""

import os

from components.runtime_secrets import apply_streamlit_secrets


def test_secrets_are_copied_as_environment_variables(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("AI_PROVIDER", raising=False)
    monkeypatch.delenv("AI_TIMEOUT_SECONDS", raising=False)

    apply_streamlit_secrets(
        {
            "GEMINI_API_KEY": "cle-cloud",
            "AI_PROVIDER": "gemini",
            "AI_TIMEOUT_SECONDS": 45,
            "section_imbriquee": {"ignoree": True},
        }
    )

    assert os.environ["GEMINI_API_KEY"] == "cle-cloud"
    assert os.environ["AI_PROVIDER"] == "gemini"
    assert os.environ["AI_TIMEOUT_SECONDS"] == "45"
    assert "section_imbriquee" not in os.environ


def test_existing_environment_is_not_overwritten(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "valeur-locale")

    apply_streamlit_secrets({"GEMINI_API_KEY": "valeur-cloud"})

    assert os.environ["GEMINI_API_KEY"] == "valeur-locale"


def test_missing_or_invalid_secrets_are_ignored():
    apply_streamlit_secrets({})
    apply_streamlit_secrets(None)
