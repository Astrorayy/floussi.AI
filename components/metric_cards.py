"""Cartes d'indicateurs principaux."""

from __future__ import annotations

from html import escape

import streamlit as st

from services.formatting import format_percent

NEUTRAL = "neutral"
POSITIVE = "positive"
NEGATIVE = "negative"


def metric_card(label: str, value: str, hint: str | None = None, tone: str = NEUTRAL) -> None:
    hint_html = f'<div class="sb-hint {tone}">{escape(hint)}</div>' if hint else ""
    number, unit = value, ""
    marker = "\u00a0MAD"
    if value.endswith(marker):
        number, unit = value[: -len(marker)], "MAD"
    unit_html = f' <span class="sb-unit">{unit}</span>' if unit else ""
    st.markdown(
        f'<div class="sb-card"><div class="sb-label">{escape(label)}</div>'
        f'<div class="sb-value">{escape(number)}{unit_html}</div>{hint_html}</div>',
        unsafe_allow_html=True,
    )


def variation_hint(
    variation: float | None, *, good_when_up: bool, reference: str, compact: bool = False
) -> tuple[str, str]:
    """Texte et couleur de comparaison avec la période précédente.

    `compact` abrège la formulation pour les cartes étroites du tableau de bord.
    """
    if variation is None:
        text = "Pas de comparaison" if compact else f"Pas de comparaison avec {reference}"
        return text, NEUTRAL
    if abs(variation) < 0.5:
        text = "Stable" if compact else f"Stable par rapport à {reference}"
        return text, NEUTRAL
    improved = (variation > 0) == good_when_up
    amount = format_percent(variation, signed=True)
    text = f"{amount} vs période précédente" if compact else f"{amount} par rapport à {reference}"
    return text, (POSITIVE if improved else NEGATIVE)
