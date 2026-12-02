"""Logique partagée de l'assistant : messages, quota, voix et envoi d'une question.

Utilisé par la page « Assistant IA » et par la bulle flottante présente sur
toutes les pages. Les montants restent calculés par `services/ai_agent.py` ;
ce module ne fait que de l'orchestration d'interface et de base de données.
"""

from __future__ import annotations

import hashlib
from datetime import date
from html import escape

import streamlit as st

from components.runtime_secrets import apply_streamlit_secrets
from database import repositories as repo
from services import plans
from services.ai_agent import AgentError, answer_question
from services.config import AISettings, load_ai_settings
from services.models import User
from services.voice import VoiceError, transcribe_audio

SUGGESTION_CARDS = {
    "student": [
        ("Où va mon argent ce mois-ci ?", "Où va mon argent", "La répartition de vos dépenses", "📊"),
        ("Comment économiser 500 MAD par mois ?", "Économiser 500 MAD", "Des pistes concrètes pour votre budget", "🎯"),
        ("Puis-je me permettre un achat de 800 MAD ?", "Simuler un achat", "Vérifier l'impact avant de dépenser", "🛒"),
        ("Quel budget devrais-je fixer pour mes loisirs ?", "Fixer un budget loisirs", "Un plafond adapté à vos revenus", "🎛️"),
    ],
    "individual": [
        ("Où va mon argent ce mois-ci ?", "Où va mon argent", "La répartition de vos dépenses", "📊"),
        ("Pourquoi mes dépenses ont-elles augmenté ?", "Analyser mes dépenses", "Comprendre la hausse du mois", "📈"),
        (
            "Quel est le risque de manquer d'argent avant la fin du mois ?",
            "Risque de découvert",
            "La projection avant la fin du mois",
            "⚠️",
        ),
        ("Puis-je me permettre un achat de 800 MAD ?", "Simuler un achat", "Vérifier l'impact avant de dépenser", "🛒"),
    ],
    "business": [
        ("Quelle est ma trésorerie prévue à 30 jours ?", "Trésorerie à 30 jours", "La projection de votre solde", "🏦"),
        ("Quels paiements fournisseurs dois-je anticiper ?", "Paiements à venir", "Anticiper les prochaines échéances", "🗓️"),
        ("Quel est le risque de trésorerie insuffisante ?", "Risque de trésorerie", "Alertes et marges de sécurité", "⚠️"),
        ("Quel est mon bénéfice estimé sur 30 jours ?", "Bénéfice estimé", "Revenus moins charges sur 30 jours", "📈"),
    ],
}

SUGGESTIONS = {
    "student": [
        "Où va mon argent ce mois-ci ?",
        "Comment économiser 500 MAD par mois ?",
        "Puis-je me permettre un achat de 800 MAD ?",
        "Quel budget devrais-je fixer pour mes loisirs ?",
    ],
    "individual": [
        "Où va mon argent ce mois-ci ?",
        "Pourquoi mes dépenses ont-elles augmenté ?",
        "Quel est le risque de manquer d'argent avant la fin du mois ?",
        "Puis-je me permettre un achat de 800 MAD ?",
    ],
    "business": [
        "Quelle est ma trésorerie prévue à 30 jours ?",
        "Quels paiements fournisseurs dois-je anticiper ?",
        "Quel est le risque de trésorerie insuffisante ?",
        "Quel est mon bénéfice estimé sur 30 jours ?",
    ],
}

RUNTIME_GEMINI_KEY = "runtime_gemini_api_key"


def current_ai_settings() -> AISettings:
    """Configuration IA active, avec la clé Gemini de session si elle existe."""
    apply_streamlit_secrets()
    return load_ai_settings(runtime_gemini_key=st.session_state.get(RUNTIME_GEMINI_KEY))


def quota_state(user: User, today: date) -> tuple[str, int, int | None, str]:
    month = today.strftime("%Y-%m")
    used = repo.ai_questions_used(user.id, month)
    remaining = plans.ai_quota_remaining(user, used)
    return month, used, remaining, plans.ai_quota_label(user, used)


def ask(user: User, question: str, settings: AISettings, today: date) -> str | None:
    """Envoie une question, enregistre l'échange et renvoie la réponse.

    Renvoie `None` si le quota mensuel est atteint (aucune écriture).
    """
    question = (question or "").strip()
    if not question:
        return None
    month, _used, remaining, _label = quota_state(user, today)
    if remaining == 0:
        return None
    history = repo.list_messages(user.id)
    repo.add_message(user.id, "user", question)
    answered = False
    with st.spinner("Analyse de vos données…"):
        try:
            reply = answer_question(
                user,
                question,
                history,
                api_key=settings.api_key,
                model=settings.model,
                timeout=settings.timeout,
                search_timeout=settings.search_timeout,
                provider=settings.active_provider,
                fallback_model=settings.gemini_fallback_model,
                today=today,
            )
            content = reply.text
            answered = True
        except AgentError as exc:
            content = f"Je n'ai pas pu répondre : {exc}"
    if answered:
        repo.increment_ai_usage(user.id, month)
    repo.add_message(user.id, "assistant", content)
    return content


def render_quota(user: User, today: date) -> None:
    _month, _used, _remaining, label = quota_state(user, today)
    plan_chip = "" if plans.is_premium(user) else '<span class="fl-plan-badge free">Free</span>'
    st.markdown(
        f'<div class="fl-quota"><strong>Assistant</strong><span>{escape(label)}</span>{plan_chip}</div>',
        unsafe_allow_html=True,
    )


def render_messages(user: User, *, limit: int = 20) -> None:
    for message in repo.list_messages(user.id, limit=limit):
        with st.chat_message(message["role"]):
            st.markdown(message["content"])


def render_suggestions(
    user: User,
    today: date,
    *,
    pending_key: str,
    max_items: int = 4,
    columns: int = 2,
) -> None:
    _month, _used, remaining, _label = quota_state(user, today)
    if remaining == 0:
        st.caption("Quota mensuel atteint : les suggestions reviennent le mois prochain.")
        return
    suggestions = SUGGESTIONS.get(user.profile, SUGGESTIONS["student"])[:max_items]
    grid = st.columns(columns)
    for index, question in enumerate(suggestions):
        if grid[index % columns].button(question, key=f"{pending_key}_suggest_{index}", width="stretch"):
            st.session_state[pending_key] = question


def render_suggestion_cards(
    user: User, today: date, *, pending_key: str, max_items: int = 4
) -> None:
    """Cartes d'accueil de l'assistant : icône, titre court et description."""
    _month, _used, remaining, _label = quota_state(user, today)
    if remaining == 0:
        st.caption("Quota mensuel atteint : les suggestions reviennent le mois prochain.")
        return
    cards = SUGGESTION_CARDS.get(user.profile, SUGGESTION_CARDS["student"])[:max_items]
    grid = st.columns(2)
    for index, (question, title, description, icon) in enumerate(cards):
        with grid[index % 2]:
            with st.container(key=f"ai_sugg_card_{index}"):
                st.markdown(
                    f'<div class="fl-ai-sugg">'
                    f'<div class="fl-ai-sugg-icon">{icon}</div>'
                    f'<div class="fl-ai-sugg-title">{escape(title)}</div>'
                    f'<div class="fl-ai-sugg-desc">{escape(description)}</div>'
                    f"</div>",
                    unsafe_allow_html=True,
                )
                # Bouton invisible couvrant la carte : toute la surface est cliquable.
                st.button(
                    title,
                    key=f"{pending_key}_card_{index}",
                    on_click=_select_suggestion,
                    args=(pending_key, question),
                )


def _select_suggestion(pending_key: str, question: str) -> None:
    st.session_state[pending_key] = question


def render_voice_input(
    settings: AISettings,
    *,
    key_prefix: str,
    pending_key: str,
    disabled: bool = False,
) -> None:
    """Microphone : enregistre un court audio et le transcrit via Gemini."""
    if disabled:
        st.caption("Microphone désactivé : quota mensuel atteint.")
        return
    if not settings.can_transcribe:
        st.caption(
            "🎙️ Microphone : ajoutez `GEMINI_API_KEY` dans `.env` ou saisissez la clé "
            "dans **Paramètres** pour parler à l'assistant."
        )
        return
    try:
        audio = st.audio_input("🎙️ Parler à l'assistant", key=f"{key_prefix}_audio")
    except Exception:  # pragma: no cover - dépend du navigateur/Streamlit
        st.caption("Le microphone n'est pas disponible dans ce navigateur.")
        return
    if audio is None:
        return
    data = audio.read()
    if not data:
        return
    digest = hashlib.sha256(data).hexdigest()
    digest_key = f"{key_prefix}_audio_digest"
    if st.session_state.get(digest_key) == digest:
        return
    st.session_state[digest_key] = digest
    with st.spinner("Transcription de votre question…"):
        try:
            text = transcribe_audio(
                data,
                mime_type=getattr(audio, "type", None) or "audio/wav",
                settings=settings,
            )
        except VoiceError as exc:
            st.error(str(exc))
            return
    if text:
        st.session_state[pending_key] = text
        st.rerun()
