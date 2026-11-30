"""Floussi : point d'entrée de l'application Streamlit.

Lancement : streamlit run app.py
"""

from __future__ import annotations

from datetime import date

import streamlit as st

from components.auth_view import render_login
from components.floating_assistant import render_floating_assistant
from components.session import current_user
from components.sidebar import render_brand, render_user_footer
from components.theme import inject_css
from database import repositories as repo
from database.connection import init_db
from services import analytics
from services import finance_engine as fe
from services import forecasting as fc
from services.models import User

st.set_page_config(
    page_title="Floussi — Votre argent. Vos projets.",
    page_icon="assets/favicon.png",
    layout="wide",
    initial_sidebar_state="expanded",
)


def _mascot_expression(user: User) -> str:
    """Expression de la mascotte selon la situation financière, sans écriture."""
    today = date.today()
    transactions = repo.list_transactions(user.id)
    planned = repo.list_planned(user.id)
    balance = fe.current_balance(transactions, today)
    forecast = fc.forecast_balance(transactions, planned, today, 30)
    budgets = fe.budget_statuses(
        repo.list_budgets(user.id, fe.month_key(today)), transactions, fe.month_period(today)
    )
    goals = [fe.goal_progress(goal, today) for goal in repo.list_goals(user.id)]
    return analytics.mascot_expression(balance, forecast.end_balance_cents, budgets, goals)


def main() -> None:
    init_db()
    inject_css()
    user = current_user()
    if user is None:
        login_page = st.navigation(
            [
                st.Page(render_login, title="Connexion", default=True),
                st.Page("pages/legal.py", title="Mentions légales", icon=":material/gavel:"),
            ],
            position="hidden",
        )
        login_page.run()
        st.stop()

    render_brand()
    navigation = st.navigation(
        [
            st.Page("pages/dashboard.py", title="Vue d'ensemble", icon=":material/dashboard:", default=True),
            st.Page("pages/transactions.py", title="Transactions", icon=":material/receipt_long:"),
            st.Page("pages/budgets.py", title="Budgets", icon=":material/account_balance_wallet:"),
            st.Page("pages/forecasts.py", title="Prévisions", icon=":material/trending_up:"),
            st.Page("pages/goals.py", title="Objectifs", icon=":material/flag:"),
            st.Page("pages/ai_assistant.py", title="Assistant IA", icon=":material/smart_toy:"),
            st.Page("pages/card.py", title="Floussi Card", icon=":material/credit_card:"),
            st.Page("pages/plans.py", title="Offres", icon=":material/workspace_premium:"),
            st.Page("pages/settings.py", title="Paramètres", icon=":material/settings:"),
            st.Page("pages/legal.py", title="Mentions légales", icon=":material/gavel:"),
        ],
        position="sidebar",
    )
    render_user_footer(user)
    render_floating_assistant(user, expression=_mascot_expression(user))
    navigation.run()


main()
