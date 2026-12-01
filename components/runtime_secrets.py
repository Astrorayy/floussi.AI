"""Expose les secrets Streamlit Cloud comme variables d'environnement.

En local, la configuration vient du fichier `.env`. Sur Streamlit Community
Cloud, les secrets sont saisis dans le tableau de bord et exposés via
`st.secrets` : ils ne sont pas automatiquement visibles par `os.getenv`.
Ce module recopie donc les secrets `st.secrets` dans l'environnement, sans
jamais écraser une variable déjà définie (le `.env` local reste prioritaire).

Il vit dans `components/` car seul le niveau interface peut importer Streamlit.
"""

from __future__ import annotations

import os
from collections.abc import Mapping
from typing import Any


def apply_streamlit_secrets(secrets: Mapping[str, Any] | None = None) -> None:
    """Copie les secrets Streamlit dans `os.environ` (valeurs simples uniquement)."""
    if secrets is None:
        try:
            import streamlit as st

            secrets = st.secrets
        except Exception:  # pragma: no cover - hors exécution Streamlit
            return
    try:
        items = dict(secrets)
    except Exception:  # pragma: no cover - secrets indisponibles ou mal formés
        return
    for key, value in items.items():
        if not isinstance(value, (str, int, float, bool)):
            continue
        if not os.environ.get(key):
            os.environ[key] = str(value)
