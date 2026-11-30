"""Paramètres : profil, mot de passe, export des données, réinitialisation et état de l'assistant."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from components import theme
from components.assistant_chat import RUNTIME_GEMINI_KEY, current_ai_settings
from components.session import log_out, require_user
from components.widgets import demo_notice, page_header, section_title
from database import repositories as repo
from database.demo_data import reset_demo_account
from services import auth, plans
from services.categories import PROFILE_LABELS
from services.finance_engine import INCOME
from services.money import to_decimal_string

user = require_user()
page_header("Paramètres", "Votre profil, la sécurité de votre compte et la gestion de vos données.")
if user.is_demo:
    demo_notice()

section_title("Apparence", "Le thème clair est recommandé pour lire les montants ; le sombre reste un aperçu.")
current_mode = theme.current_theme()
choice = st.radio(
    "Thème",
    ["Clair", "Sombre"],
    index=1 if current_mode == theme.DARK else 0,
    horizontal=True,
    key="theme_choice",
)
wanted = theme.DARK if choice == "Sombre" else theme.LIGHT
if wanted != current_mode:
    st.session_state[theme.THEME_KEY] = wanted
    st.rerun()
st.caption("Le thème sombre couvre l'interface principale ; certains menus natifs peuvent rester clairs.")

section_title("Profil", "Le profil adapte les catégories et les indicateurs affichés.")
with st.form("profile_form"):
    name = st.text_input("Nom affiché", value=user.name, max_chars=80)
    profile = st.selectbox(
        "Profil",
        list(PROFILE_LABELS),
        index=list(PROFILE_LABELS).index(user.profile),
        format_func=PROFILE_LABELS.get,
    )
    if st.form_submit_button("Enregistrer le profil", type="primary"):
        if not name.strip():
            st.error("Le nom affiché ne peut pas être vide.")
        else:
            repo.update_user(user.id, name.strip(), profile)
            st.toast("Profil mis à jour.", icon=":material/check_circle:")
            st.rerun()

section_title("Mon offre", "Les fonctions incluses dans votre compte.")
st.markdown(f"**{plans.display_plan_label(user)}**")
if plans.is_premium(user):
    st.caption(
        "Les prévisions à 60/90 jours, le simulateur, l'assistant IA illimité et la personnalisation "
        "de la Floussi Card sont accessibles. Les comptes de démonstration bénéficient de toutes les fonctions."
    )
else:
    st.caption(
        "L'offre Free inclut le tableau de bord, les transactions, les budgets, les objectifs, "
        "la prévision à 30 jours, les opérations planifiées et "
        f"{plans.FREE_AI_MONTHLY_QUOTA} questions à l'assistant IA par mois. "
        "L'offre Premium est en préparation : aucun paiement n'est demandé dans cette version."
    )
    st.page_link("pages/plans.py", label="Comparer les offres", icon=":material/workspace_premium:")

if not user.is_demo:
    section_title("Mot de passe")
    with st.form("password_form", clear_on_submit=True):
        current = st.text_input("Mot de passe actuel", type="password")
        new = st.text_input("Nouveau mot de passe (8 caractères minimum)", type="password")
        confirm = st.text_input("Confirmer le nouveau mot de passe", type="password")
        if st.form_submit_button("Modifier le mot de passe"):
            if new != confirm:
                st.error("La confirmation ne correspond pas au nouveau mot de passe.")
            else:
                try:
                    auth.change_password(user.id, current, new)
                except auth.AuthError as exc:
                    st.error(str(exc))
                else:
                    st.toast("Mot de passe modifié.", icon=":material/lock:")

section_title("Exporter mes données", "Téléchargez vos opérations au format CSV, montants en MAD.")
transactions = repo.list_transactions(user.id)
if transactions:
    export = pd.DataFrame([
        {
            "date": t.occurred_on.isoformat(),
            "type": "revenu" if t.type == INCOME else "depense",
            "categorie": t.category,
            "description": t.description,
            "montant_mad": to_decimal_string(t.amount_cents),
        }
        for t in transactions
    ])
    st.download_button(
        "Télécharger le CSV",
        export.to_csv(index=False).encode("utf-8-sig"),
        file_name="floussi_transactions.csv",
        mime="text/csv",
    )
else:
    st.caption("Aucune transaction à exporter.")

if user.is_demo:
    section_title("Réinitialiser la démonstration", "Recrée des données fictives fraîches.")
    confirm_reset = st.checkbox("Je confirme la réinitialisation des données de démonstration")
    if st.button("Réinitialiser les données", disabled=not confirm_reset):
        reset_demo_account(user.id, user.profile)
        st.toast("Données de démonstration recréées.", icon=":material/refresh:")
        st.rerun()
else:
    section_title("Supprimer mes données", "Efface toutes vos opérations, budgets et objectifs. Action irréversible.")
    confirm_delete = st.checkbox("Je comprends que cette suppression est définitive")
    if st.button("Supprimer toutes mes données", type="primary", disabled=not confirm_delete):
        repo.delete_user_data(user.id)
        st.toast("Vos données ont été supprimées.", icon=":material/delete:")
        log_out()
        st.rerun()

section_title("Assistant IA et sécurité")
settings = current_ai_settings()
st.markdown(
    f"- Assistant : {'connecté à ' + settings.provider_label + ' (' + settings.model + ')' if settings.enabled else 'mode démonstration (aucune clé API configurée)'}\n"
    "- Les clés API ne sont jamais affichées dans l'interface ni dans les journaux.\n"
    "- La transcription vocale utilise Gemini et nécessite une clé Gemini.\n"
    "- Les mots de passe sont stockés sous forme hachée (PBKDF2-SHA256, sel aléatoire).\n"
    "- La Floussi Card est une carte interne (e-wallet) : ce n'est pas une carte bancaire. "
    "Les recharges PayPal et les achats de la boutique sont simulés ; aucun paiement réel n'est effectué.\n"
    "- Les mentions légales sont provisoires et doivent être validées par un juriste.\n"
    "- Ce prototype est local : consultez le README avant tout déploiement public."
)

with st.form("gemini_key_form", clear_on_submit=True):
    st.markdown("**Clé Gemini pour cette session**")
    runtime_key = st.text_input(
        "Clé API Gemini",
        type="password",
        help=(
            "La clé reste en mémoire pour la session uniquement. Elle n'est jamais affichée, "
            "journalisée ni écrite dans un fichier. Pour un usage durable, utilisez GEMINI_API_KEY dans .env."
        ),
    )
    if st.form_submit_button("Activer la clé pour cette session"):
        if runtime_key.strip():
            st.session_state[RUNTIME_GEMINI_KEY] = runtime_key.strip()
            st.success("Clé Gemini activée pour cette session. Elle n'a pas été enregistrée sur le disque.")
            st.rerun()
        else:
            st.warning("Saisissez une clé Gemini.")

if st.session_state.get(RUNTIME_GEMINI_KEY):
    st.caption("Une clé Gemini de session est active. Elle sera oubliée à la déconnexion.")
    if st.button("Oublier la clé de session", key="forget_runtime_gemini"):
        st.session_state.pop(RUNTIME_GEMINI_KEY, None)
        st.toast("Clé de session oubliée.", icon=":material/key_off:")
        st.rerun()
else:
    st.caption("Aucune clé de session active. La clé de `.env` reste prioritaire pour un usage durable.")
