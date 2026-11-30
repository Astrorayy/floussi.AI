"""Affichage de l'offre et barrières d'accès Free/Premium.

Le paywall est informatif : aucun paiement, aucune collecte de moyen de paiement.
L'offre Premium n'est pas encore commercialisée dans cette version.
"""

from __future__ import annotations

from html import escape

import streamlit as st

from components.mascot import mascot_svg
from services import plans
from services.models import User


def plan_badge_html(user: User) -> str:
    effective = plans.effective_plan(user)
    css = "premium" if effective == plans.PREMIUM else "free"
    return f'<span class="fl-plan-badge {css}">{escape(plans.display_plan_label(user))}</span>'


def render_plan_badge(user: User) -> None:
    st.markdown(plan_badge_html(user), unsafe_allow_html=True)


def _benefits_html() -> str:
    items = "".join(f"<li>{escape(item)}</li>" for item in plans.PREMIUM_BENEFITS)
    return f"<ul>{items}</ul>"


def paywall(
    user: User,
    feature: str,
    *,
    title: str | None = None,
    description: str | None = None,
) -> None:
    """Affiche l'offre Premium pour une fonction non accessible."""
    label = plans.FEATURE_LABELS[feature]
    heading = title or f"{label} fait partie de Premium"
    text = description or plans.FEATURE_DESCRIPTIONS[feature]
    st.markdown(
        f'<div class="fl-paywall"><div class="fl-paywall-grid">'
        f"{mascot_svg(78, expression='encouraging', decorative=True)}"
        f"<div><h3>{escape(heading)}</h3><p>{escape(text)}</p>"
        f"{_benefits_html()}</div></div>"
        f'<div class="fl-paywall-note">Offre {escape(plans.PLAN_LABELS[plans.PREMIUM])} · '
        f"{escape(plans.PREMIUM_PRICE_LABEL)}. Aucun paiement n'est traité dans cette version.</div></div>",
        unsafe_allow_html=True,
    )
    st.caption(
        "Les fonctions de base restent gratuites : tableau de bord, transactions, budgets, "
        "objectifs, prévision à 30 jours et opérations planifiées."
    )


def require_premium(
    user: User,
    feature: str,
    *,
    title: str | None = None,
    description: str | None = None,
) -> None:
    """Arrête la page avec un paywall si la fonction n'est pas accessible."""
    if plans.can_access(user, feature):
        return
    paywall(user, feature, title=title, description=description)
    st.stop()


def premium_teaser(user: User, feature: str = plans.FEATURE_AI_ADVANCED) -> None:
    """Encart discret pour les comptes Free. Rien pour les comptes Premium."""
    if plans.is_premium(user):
        return
    st.markdown(
        f'<div class="fl-paywall"><div class="fl-paywall-grid">'
        f"<div><h3>Passez à Premium quand vous voulez</h3>"
        f"<p>{escape(plans.FEATURE_DESCRIPTIONS[feature])}</p>"
        f'<div class="fl-paywall-note">Offre en préparation · aucune carte bancaire demandée.</div>'
        f"</div></div></div>",
        unsafe_allow_html=True,
    )
