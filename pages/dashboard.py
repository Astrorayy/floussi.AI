"""Vue d'ensemble : tableau de bord analytique, alertes et recommandations."""

from __future__ import annotations

from datetime import date
from html import escape

import streamlit as st

from components import charts
from components.mascot import mascot_svg
from components.metric_cards import variation_hint
from components.paywall import premium_teaser
from components.session import require_user
from components.transaction_form import transaction_form
from components.widgets import (
    alert_block,
    demo_notice,
    empty_state,
    greeting,
    period_selector,
    section_title,
)
from database import repositories as repo
from services import analytics
from services import finance_engine as fe
from services import forecasting as fc
from services.categories import BUSINESS, profile_label
from services.formatting import format_date
from services.money import NBSP, format_mad

user = require_user()
today = date.today()
is_business = user.profile == BUSINESS

st.markdown(
    f'<div class="fl-dash-hero"><div>'
    '<span class="fl-dash-eyebrow">Vue d\'ensemble</span>'
    f"<h1>{escape(greeting(user.name))}</h1>"
    f"<p>Profil {escape(profile_label(user.profile))} · votre situation financière en un coup d'œil.</p>"
    "</div>"
    '<div class="fl-dash-hero-side">'
    f'<span class="fl-dash-chip">{escape(profile_label(user.profile))}</span>'
    f'<span class="fl-dash-date">{escape(format_date(today))}</span>'
    "</div></div>",
    unsafe_allow_html=True,
)
if user.is_demo:
    demo_notice()

controls, action = st.columns([3, 1])
with controls:
    period = period_selector(today)
with action:
    st.write("")
    with st.popover("＋ Transaction", width="stretch"):
        transaction_form(user, key="dashboard")

transactions = repo.list_transactions(user.id)
planned = repo.list_planned(user.id)
if not transactions and not planned:
    empty_state(
        "Bienvenue sur Floussi",
        "Ajoutez votre première transaction avec le bouton « ＋ Transaction ». "
        "Vos indicateurs, graphiques et alertes apparaîtront ici.",
    )
    st.stop()

previous = fe.previous_period(period)
now = fe.totals(transactions, period)
before = fe.totals(transactions, previous)
balance = fe.current_balance(transactions, today)
forecast = fc.forecast_balance(transactions, planned, today, 30)
reference = "la période précédente"

income_hint, income_tone = variation_hint(
    fe.variation_pct(now.income_cents, before.income_cents),
    good_when_up=True,
    reference=reference,
    compact=True,
)
expense_hint, expense_tone = variation_hint(
    fe.variation_pct(now.expense_cents, before.expense_cents),
    good_when_up=False,
    reference=reference,
    compact=True,
)

history = fe.balance_history(transactions, period.end, 6)
trend_start = min(period.start, fe.shift_months(period.end, -5))
months = fe.monthly_totals(transactions, fe.Period(trend_start, period.end))


def _amount(value: str) -> str:
    """Sépare le nombre de l'unité pour alléger la typographie des cartes."""
    if NBSP in value:
        number, unit = value.rsplit(NBSP, 1)
        return f'{escape(number)} <span class="sb-unit">{escape(unit)}</span>'
    return escape(value)


def _short_period(start: date, end: date) -> str:
    """Période compacte pour l'en-tête d'une carte (sans année si même année)."""
    if start.year == end.year:
        return f"{start:%d/%m} – {end:%d/%m}"
    return f"{start:%d/%m/%y} – {end:%d/%m/%y}"


def _card_head(title: str, meta: str) -> None:
    st.markdown(
        f'<div class="fl-dash-card-head"><span class="fl-dash-title">{escape(title)}</span>'
        f'<span class="fl-dash-card-meta">{escape(meta)}</span></div>',
        unsafe_allow_html=True,
    )


def _big_amount(value: str, hint: str = "", tone: str = "neutral") -> None:
    hint_html = f'<div class="fl-dash-sub {tone}">{escape(hint)}</div>' if hint else ""
    st.markdown(
        f'<div class="fl-dash-big">{_amount(value)}</div>{hint_html}',
        unsafe_allow_html=True,
    )


def _perf_amount(label: str, value: str, hint: str = "", tone: str = "neutral") -> None:
    """Libellé et montant dans un seul bloc : évite tout chevauchement visuel."""
    hint_html = f'<div class="fl-dash-sub {tone}">{escape(hint)}</div>' if hint else ""
    st.markdown(
        f'<div class="fl-dash-perf-label">{escape(label)}</div>'
        f'<div class="fl-dash-big">{_amount(value)}</div>{hint_html}',
        unsafe_allow_html=True,
    )


top_left, top_right = st.columns([1, 1], gap="medium")

with top_left:
    with st.container(key="dash-card-balance"):
        _card_head("Compte Floussi" if not is_business else "Trésorerie", "Solde actuel")
        _big_amount(
            format_mad(balance),
            f"Projection à 30 jours : {format_mad(forecast.end_balance_cents)}",
            "positive" if forecast.end_balance_cents >= balance else "negative",
        )
        st.plotly_chart(
            charts.balance_history_area(history),
            width="stretch",
            config=charts.CHART_CONFIG,
        )

with top_right:
    with st.container(key="dash-card-performance"):
        _card_head("Performance du mois", _short_period(period.start, period.end))
        income_col, expense_col = st.columns(2)
        with income_col:
            _perf_amount(
                "Encaissements" if is_business else "Revenus",
                format_mad(now.income_cents),
                income_hint,
                income_tone,
            )
            st.plotly_chart(
                charts.mini_bars([m.income_cents for m in months], charts.GREEN),
                width="stretch",
                config=charts.CHART_CONFIG,
            )
        with expense_col:
            _perf_amount(
                "Charges" if is_business else "Dépenses",
                format_mad(now.expense_cents),
                expense_hint,
                expense_tone,
            )
            st.plotly_chart(
                charts.mini_bars([m.expense_cents for m in months], charts.AMBER),
                width="stretch",
                config=charts.CHART_CONFIG,
            )

middle_left, middle_right = st.columns([1, 1], gap="medium")

with middle_left:
    with st.container(key="dash-card-forecast"):
        _card_head("Prévision à 30 jours", "Estimation")
        _big_amount(
            format_mad(forecast.end_balance_cents),
            f"Solde aujourd'hui : {format_mad(balance)}",
            "positive" if forecast.end_balance_cents >= 0 else "negative",
        )
        st.plotly_chart(
            charts.forecast_sparkline(forecast),
            width="stretch",
            config=charts.CHART_CONFIG,
        )

categories = fe.totals_by_category(transactions, fe.EXPENSE, period)
with middle_right:
    with st.container(key="dash-card-categories"):
        _card_head("Où va votre argent", "Dépenses · période")
        if categories:
            st.plotly_chart(
                charts.expense_donut(categories, now.expense_cents, height=320),
                width="stretch",
                config=charts.CHART_CONFIG,
            )
        else:
            empty_state("Aucune dépense", "Les dépenses de cette période apparaîtront ici.")

with st.container(key="dash-card-flow"):
    _card_head("Revenus et dépenses", "6 derniers mois")
    if any(m.income_cents or m.expense_cents for m in months):
        st.plotly_chart(
            charts.cash_flow_bars(months),
            width="stretch",
            config=charts.CHART_CONFIG,
        )
    else:
        empty_state("Pas encore de tendance", "Enregistrez des opérations sur plusieurs mois.")

premium_teaser(user)

month_key = fe.month_key(today)
budget_statuses = fe.budget_statuses(
    repo.list_budgets(user.id, month_key), transactions, fe.month_period(today)
)
goals = [fe.goal_progress(goal, today) for goal in repo.list_goals(user.id)]
alerts = analytics.build_alerts(
    user.profile,
    forecast,
    budget_statuses,
    goals,
    fe.variation_pct(now.expense_cents, before.expense_cents),
)
recommendations = analytics.build_recommendations(user.profile, now, categories, goals, forecast)
mood = analytics.mascot_expression(balance, forecast.end_balance_cents, budget_statuses, goals)

section_title("Synthèse", "Faits, estimations et recommandations")
synth_left, synth_right = st.columns(2)
with synth_left:
    alert_block(alerts)
with synth_right:
    with st.container(border=True):
        st.markdown(
            f'<div class="fl-mascot-inline">{mascot_svg(40, expression=mood, decorative=True)}'
            "<p><strong>Recommandations</strong></p></div>",
            unsafe_allow_html=True,
        )
        for item in recommendations:
            st.markdown(f"- {item}")
        st.caption("Les estimations sont indicatives et ne constituent pas une garantie.")
