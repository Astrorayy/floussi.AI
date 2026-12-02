"""Assistant financier : questions en langage naturel, voix et réponses calculées en Python."""

from __future__ import annotations

from datetime import date
from html import escape

import streamlit as st

from components.assistant_chat import (
    ask,
    current_ai_settings,
    quota_state,
    render_messages,
    render_quota,
    render_suggestion_cards,
    render_voice_input,
)
from components.paywall import paywall
from components.session import require_user
from components.widgets import demo_notice, greeting
from database import repositories as repo
from services import plans

PENDING_KEY = "ai_pending_question"

user = require_user()
today = date.today()
settings = current_ai_settings()
history = repo.list_messages(user.id)

if settings.enabled:
    status_class = ""
    status_label = f"Connecté · {settings.provider_label} · {settings.model}"
else:
    status_class = "demo"
    status_label = "Mode démonstration · réponses calculées localement"

st.markdown(
    f'<div class="fl-ai-hero">'
    '<div class="fl-ai-orb" aria-hidden="true"></div>'
    f"<h1>{escape(greeting(user.name))}</h1>"
    "<p>Posez une question sur votre argent. Les montants sont calculés par "
    "l'application, jamais inventés.</p>"
    f'<div class="fl-ai-status {status_class}"><i></i>{escape(status_label)}</div>'
    "</div>",
    unsafe_allow_html=True,
)
if user.is_demo:
    demo_notice()

render_quota(user, today)
_month, _used, remaining, _label = quota_state(user, today)

if not history:
    st.markdown(
        '<div class="fl-ai-ask"><span>Que voulez-vous savoir ?</span>'
        "<small>Choisissez une question ou écrivez la vôtre ci-dessous.</small></div>",
        unsafe_allow_html=True,
    )
    render_suggestion_cards(user, today, pending_key=PENDING_KEY)
else:
    top_bar = st.columns([5, 1])
    with top_bar[0]:
        st.markdown(
            '<div class="fl-ai-ask"><span>Votre conversation</span>'
            "<small>L'assistant reste en lecture seule.</small></div>",
            unsafe_allow_html=True,
        )
    with top_bar[1]:
        if st.button("Effacer", key="ai_clear", icon=":material/delete_sweep:", width="stretch"):
            repo.clear_messages(user.id)
            st.rerun()
    render_messages(user, limit=40)

if remaining == 0:
    paywall(
        user,
        plans.FEATURE_AI_ADVANCED,
        title="Votre quota mensuel est atteint",
        description=(
            f"L'offre Free inclut {plans.FREE_AI_MONTHLY_QUOTA} questions par mois. "
            "Votre historique reste conservé ; le quota se renouvelle le mois prochain. "
            "L'offre Premium est en préparation."
        ),
    )
    st.stop()

render_voice_input(
    settings,
    key_prefix="ai_page",
    pending_key=PENDING_KEY,
    disabled=remaining == 0,
)

prompt = st.chat_input("Posez votre question (ex. « Où va mon argent ? »)", max_chars=500)
question = prompt or st.session_state.pop(PENDING_KEY, None)
if question:
    ask(user, question, settings, today)
    st.rerun()

st.caption(
    "L'assistant ne modifie jamais vos données et n'effectue aucun paiement ni virement. "
    "Les résultats de recherche web sont indicatifs : vérifiez le prix et le vendeur avant un achat. "
    "Ses réponses sont des estimations et des pistes, non des garanties."
)
