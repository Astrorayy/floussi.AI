"""Éléments de la barre latérale : marque, offre, utilisateur, liens et déconnexion."""

from __future__ import annotations

from html import escape

import streamlit as st

from components.mascot import mascot_svg
from components.paywall import plan_badge_html
from components.session import log_out
from services.categories import profile_label
from services.models import User


def render_brand() -> None:
    st.sidebar.markdown(
        f'<div class="fl-brand-row">{mascot_svg(34, decorative=True)}'
        '<div><div class="fl-brand">Floussi<span>.AI</span></div>'
        '<div class="fl-brand-tag">Votre argent. Vos projets.</div></div></div>',
        unsafe_allow_html=True,
    )


def render_user_footer(user: User) -> None:
    initials = "".join(part[0] for part in user.name.split()[:2]).upper() or "?"
    with st.sidebar:
        st.divider()
        st.markdown(
            f'<div class="sb-user"><div class="sb-avatar">{escape(initials)}</div>'
            f'<div><div class="sb-user-name">{escape(user.name)}</div>'
            f'<div class="sb-user-profile">{escape(profile_label(user.profile))}</div></div></div>',
            unsafe_allow_html=True,
        )
        st.markdown(f'<div class="fl-plan-line">{plan_badge_html(user)}</div>', unsafe_allow_html=True)
        if user.is_demo:
            st.markdown('<span class="sb-badge">Données de démonstration</span>', unsafe_allow_html=True)
        st.page_link("pages/card.py", label="Floussi Card", icon=":material/credit_card:")
        st.page_link("pages/plans.py", label="Offres", icon=":material/workspace_premium:")
        st.page_link("pages/legal.py", label="Mentions légales", icon=":material/gavel:")
        st.write("")
        if st.button("Se déconnecter", key="sb_logout"):
            log_out()
            st.rerun()
        st.caption("Montants en dirhams (MAD)")
