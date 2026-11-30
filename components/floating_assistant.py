"""Bulle flottante de l'assistant, présente sur toutes les pages.

La bulle est fixée en bas à droite et affiche la mascotte Flo. Un clic ouvre un
panneau de conversation compact. Le panneau réutilise l'historique et le quota
de la page Assistant IA ; il respecte les mêmes règles de lecture seule.
"""

from __future__ import annotations

from datetime import date

import streamlit as st

from components.assistant_chat import (
    ask,
    current_ai_settings,
    quota_state,
    render_messages,
    render_quota,
    render_suggestions,
    render_voice_input,
)
from components.mascot import mascot_data_uri, mascot_svg
from services.models import User

PANEL_KEY = "floating_assistant_open"
PENDING_KEY = "floating_assistant_pending"
FORM_KEY = "floating_assistant_form"
INPUT_KEY = "floating_assistant_input"


def render_floating_assistant(user: User, *, expression: str = "happy") -> None:
    """Affiche la bulle et, si ouverte, le panneau de conversation."""
    today = date.today()
    settings = current_ai_settings()
    _month, _used, remaining, _label = quota_state(user, today)
    is_open = bool(st.session_state.get(PANEL_KEY))

    with st.container(key="floating-assistant"):
        # Fond du bouton : la mascotte, encodée en data URI (aucune ressource externe).
        st.markdown(
            "<style>"
            ".st-key-floating_assistant_toggle .stButton button {"
            f"background-image: url('{mascot_data_uri(expression)}') !important;"
            "}"
            "</style>",
            unsafe_allow_html=True,
        )

        if is_open:
            with st.container(border=True, key="floating-assistant-panel"):
                header = st.columns([1, 5, 1])
                with header[0]:
                    st.markdown(
                        mascot_svg(34, expression=expression, decorative=True),
                        unsafe_allow_html=True,
                    )
                with header[1]:
                    st.markdown(
                        '<div class="fl-assistant-title">Assistant Floussi</div>'
                        '<div class="fl-assistant-sub">Calculs Python · lecture seule</div>',
                        unsafe_allow_html=True,
                    )
                with header[2]:
                    if st.button("✕", key="floating_assistant_close", help="Fermer l'assistant"):
                        st.session_state[PANEL_KEY] = False
                        st.rerun()

                render_quota(user, today)
                render_messages(user, limit=8)

                if remaining == 0:
                    st.caption(
                        "Quota mensuel atteint. Votre historique reste disponible ; "
                        "le quota se renouvelle le mois prochain."
                    )
                    st.page_link(
                        "pages/plans.py",
                        label="Voir les offres",
                        icon=":material/workspace_premium:",
                    )
                else:
                    render_suggestions(
                        user, today, pending_key=PENDING_KEY, max_items=2, columns=1
                    )
                    with st.form(FORM_KEY, clear_on_submit=True):
                        typed = st.text_input(
                            "Votre question",
                            key=INPUT_KEY,
                            max_chars=500,
                            label_visibility="collapsed",
                            placeholder="Posez votre question…",
                        )
                        submitted = st.form_submit_button(
                            "Envoyer", type="primary", width="stretch"
                        )
                    pending = st.session_state.pop(PENDING_KEY, None)
                    question = typed.strip() if submitted else (pending or "")
                    if question:
                        ask(user, question, settings, today)
                        st.rerun()
                    render_voice_input(
                        settings,
                        key_prefix="floating_assistant",
                        pending_key=PENDING_KEY,
                    )

                st.page_link(
                    "pages/ai_assistant.py",
                    label="Ouvrir la page complète",
                    icon=":material/open_in_new:",
                )

        label = "Fermer l'assistant Floussi" if is_open else "Ouvrir l'assistant Floussi"
        if st.button(label, key="floating_assistant_toggle", help="Assistant Floussi"):
            st.session_state[PANEL_KEY] = not is_open
            st.rerun()
