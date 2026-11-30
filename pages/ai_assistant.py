"""Assistant financier : questions en langage naturel, voix et réponses calculées en Python."""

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
from components.mascot import mascot_svg
from components.paywall import paywall
from components.session import require_user
from components.widgets import demo_notice, page_header, section_title
from database import repositories as repo
from services import plans

PENDING_KEY = "ai_pending_question"

user = require_user()
today = date.today()
settings = current_ai_settings()

page_header(
    "Assistant IA",
    "Posez vos questions à l'écrit ou à la voix. Les montants sont calculés par l'application.",
)
if user.is_demo:
    demo_notice()

render_quota(user, today)
_month, _used, remaining, _label = quota_state(user, today)

st.markdown(
    f'<div class="fl-mascot-inline">{mascot_svg(52, expression="thinking", decorative=True)}'
    "<p>Je réponds à partir des calculs de l'application, jamais à partir d'un chiffre inventé. "
    "Je peux aussi chercher des prix indicatifs sur le web avant un achat.</p></div>",
    unsafe_allow_html=True,
)

if settings.enabled:
    st.success(
        f"Assistant connecté à {settings.provider_label} · modèle {settings.model}. "
        "Les montants sont calculés par l'application."
    )
else:
    st.info(
        "**Mode démonstration.** Aucune clé API n'est configurée : les réponses sont calculées "
        "localement par des règles simples. Pour activer l'IA, ajoutez `GEMINI_API_KEY` dans le "
        "fichier `.env` (ou saisissez la clé dans **Paramètres**) puis relancez l'application."
    )

section_title("Questions suggérées")
render_suggestions(user, today, pending_key=PENDING_KEY)

history = repo.list_messages(user.id)
top_bar = st.columns([4, 1])
with top_bar[1]:
    if history and st.button("Effacer", key="ai_clear"):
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
