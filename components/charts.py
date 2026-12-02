"""Graphiques Plotly interactifs. Les montants sont affichés en MAD au survol."""

from __future__ import annotations

from typing import Sequence

import plotly.graph_objects as go

from components.tokens import CHART_PALETTE, COLORS
from services.finance_engine import (
    BalanceHistoryPoint,
    BudgetStatus,
    CategoryAmount,
    MonthTotals,
)
from services.forecasting import KIND_OBSERVED, ForecastResult, ScenarioResult
from services.formatting import MONTHS_SHORT_FR, format_month_short, format_percent
from services.money import format_mad

NAVY = COLORS["ink"]
BLUE = COLORS["emerald"]
LIGHT_BLUE = COLORS["sky"]
GREEN = COLORS["mint"]
RED = COLORS["coral"]
AMBER = COLORS["gold"]
GREY = COLORS["muted"]
GRID = COLORS["surface_alt"]
PALETTE = CHART_PALETTE
CHART_CONFIG = {"displayModeBar": False, "responsive": True}


def _layout(
    fig: go.Figure,
    height: int,
    *,
    legend: dict | None = None,
    showlegend: bool = True,
    margin: dict | None = None,
) -> go.Figure:
    fig.update_layout(
        height=height,
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=margin or dict(l=8, r=8, t=40, b=8),
        font=dict(family="Inter, Segoe UI, sans-serif", size=12, color=COLORS["text"]),
        legend=legend or dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
        showlegend=showlegend,
        hoverlabel=dict(bgcolor="white", font_size=12),
    )
    fig.update_xaxes(showgrid=False, linecolor=COLORS["border"])
    fig.update_yaxes(gridcolor=GRID, zerolinecolor=COLORS["border"])
    return fig


def expense_donut(
    categories: Sequence[CategoryAmount], total_cents: int, height: int = 380
) -> go.Figure:
    fig = go.Figure(go.Pie(
        labels=[c.category for c in categories],
        values=[c.amount_cents for c in categories],
        hole=0.64,
        sort=False,
        direction="clockwise",
        marker=dict(colors=PALETTE[: len(categories)], line=dict(color="white", width=2)),
        customdata=[[format_mad(c.amount_cents), format_percent(c.share * 100)] for c in categories],
        hovertemplate="<b>%{label}</b><br>%{customdata[0]}<br>%{customdata[1]}<extra></extra>",
        textinfo="none",
    ))
    fig.update_layout(annotations=[dict(
        text=f"<b>{format_mad(total_cents)}</b><br><span style='font-size:11px;color:{COLORS['muted']}'>dépenses</span>",
        showarrow=False,
        font=dict(size=15, color=NAVY),
    )])
    return _layout(
        fig,
        height,
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.04,
            xanchor="center",
            x=0.5,
            font=dict(size=11),
        ),
        margin=dict(l=4, r=4, t=36, b=8),
    )


def income_expense_trend(months: Sequence[MonthTotals]) -> go.Figure:
    labels = [format_month_short(m.month) for m in months]
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=labels,
        y=[m.income_cents / 100 for m in months],
        name="Revenus",
        mode="lines+markers",
        line=dict(color=GREEN, width=2.5),
        marker=dict(size=7),
        customdata=[format_mad(m.income_cents) for m in months],
        hovertemplate="%{x}<br>Revenus : %{customdata}<extra></extra>",
    ))
    fig.add_trace(go.Scatter(
        x=labels,
        y=[m.expense_cents / 100 for m in months],
        name="Dépenses",
        mode="lines+markers",
        line=dict(color=RED, width=2.5),
        marker=dict(size=7),
        customdata=[format_mad(m.expense_cents) for m in months],
        hovertemplate="%{x}<br>Dépenses : %{customdata}<extra></extra>",
    ))
    return _layout(fig, 340)


def balance_history_area(points: Sequence[BalanceHistoryPoint]) -> go.Figure:
    """Courbe de solde compacte pour une carte de tableau de bord."""
    fig = go.Figure(go.Scatter(
        x=[MONTHS_SHORT_FR[p.month.month - 1] for p in points],
        y=[p.balance_cents / 100 for p in points],
        mode="lines",
        line=dict(color=NAVY, width=2.4, shape="spline", smoothing=0.6),
        fill="tozeroy",
        fillcolor="rgba(23, 63, 59, 0.10)",
        customdata=[
            [format_mad(p.balance_cents), format_month_short(p.month)] for p in points
        ],
        hovertemplate="%{customdata[1]}<br>Solde : %{customdata[0]}<extra></extra>",
    ))
    return _spark_layout(fig, 170)


def income_area(months: Sequence[MonthTotals]) -> go.Figure:
    return _amount_area(months, "income_cents", GREEN, "rgba(95, 138, 118, 0.16)", "Revenus")


def expense_area(months: Sequence[MonthTotals]) -> go.Figure:
    return _amount_area(months, "expense_cents", AMBER, "rgba(212, 184, 121, 0.22)", "Dépenses")


def _amount_area(
    months: Sequence[MonthTotals], attribute: str, color: str, fill_color: str, label: str
) -> go.Figure:
    fig = go.Figure(go.Scatter(
        x=[format_month_short(m.month) for m in months],
        y=[getattr(m, attribute) / 100 for m in months],
        mode="lines",
        line=dict(color=color, width=2.4, shape="spline", smoothing=0.6),
        fill="tozeroy",
        fillcolor=fill_color,
        customdata=[format_mad(getattr(m, attribute)) for m in months],
        hovertemplate=f"%{{x}}<br>{label} : %{{customdata}}<extra></extra>",
    ))
    return _spark_layout(fig, 150)


def mini_bars(values_cents: Sequence[int], color: str) -> go.Figure:
    """Barres compactes sans axes ; valeurs en centimes, affichage en MAD."""
    values = [value / 100 for value in values_cents]
    labels = [format_mad(value) for value in values_cents]
    fig = go.Figure(go.Bar(
        x=list(range(len(values))),
        y=values,
        marker_color=color,
        marker_line_width=0,
        width=0.58,
        customdata=labels,
        hovertemplate="%{customdata}<extra></extra>",
    ))
    fig = _layout(fig, 96, showlegend=False, margin=dict(l=0, r=0, t=4, b=0))
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    fig.update_layout(bargap=0.35)
    return fig


def cash_flow_bars(months: Sequence[MonthTotals]) -> go.Figure:
    """Revenus et dépenses côte à côte sur plusieurs mois."""
    labels = [format_month_short(m.month) for m in months]
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=labels,
        y=[m.income_cents / 100 for m in months],
        name="Revenus",
        marker_color=GREEN,
        marker_line_width=0,
        width=0.34,
        customdata=[format_mad(m.income_cents) for m in months],
        hovertemplate="%{x}<br>Revenus : %{customdata}<extra></extra>",
    ))
    fig.add_trace(go.Bar(
        x=labels,
        y=[m.expense_cents / 100 for m in months],
        name="Dépenses",
        marker_color=AMBER,
        marker_line_width=0,
        width=0.34,
        customdata=[format_mad(m.expense_cents) for m in months],
        hovertemplate="%{x}<br>Dépenses : %{customdata}<extra></extra>",
    ))
    fig.update_layout(barmode="group", bargap=0.35, bargroupgap=0.08)
    return _layout(
        fig,
        260,
        margin=dict(l=8, r=8, t=34, b=8),
        legend=dict(orientation="h", yanchor="bottom", y=1.0, xanchor="right", x=1),
    )


def forecast_sparkline(baseline: ForecastResult) -> go.Figure:
    """Projection compacte du solde à 30 jours."""
    points = baseline.points
    fig = go.Figure(go.Scatter(
        x=[p.day for p in points],
        y=[p.balance_cents / 100 for p in points],
        mode="lines",
        line=dict(color=BLUE, width=2.4, shape="spline", smoothing=0.5),
        fill="tozeroy",
        fillcolor="rgba(91, 124, 134, 0.12)",
        customdata=[format_mad(p.balance_cents) for p in points],
        hovertemplate="%{x|%d/%m}<br>Solde estimé : %{customdata}<extra></extra>",
    ))
    fig = _spark_layout(fig, 150)
    fig.update_xaxes(tickformat="%d %b")
    return fig


def _spark_layout(fig: go.Figure, height: int) -> go.Figure:
    fig = _layout(fig, height, showlegend=False, margin=dict(l=0, r=0, t=8, b=18))
    fig.update_xaxes(
        tickfont=dict(size=10, color=COLORS["muted"]),
        ticks="",
        tickangle=0,
        nticks=4,
        automargin=True,
    )
    fig.update_yaxes(visible=False, showgrid=False)
    return fig


def forecast_chart(baseline: ForecastResult, scenario: ScenarioResult | None = None) -> go.Figure:
    fig = go.Figure()
    observed = [p for p in baseline.points if p.kind == KIND_OBSERVED]
    projected = [p for p in baseline.points if p.kind != KIND_OBSERVED]
    if observed:
        fig.add_trace(go.Scatter(
            x=[p.day for p in observed],
            y=[p.balance_cents / 100 for p in observed],
            name="Solde observé",
            line=dict(color=NAVY, width=2.5),
            customdata=[format_mad(p.balance_cents) for p in observed],
            hovertemplate="%{x|%d/%m/%Y}<br>Solde observé : %{customdata}<extra></extra>",
        ))
    fig.add_trace(go.Scatter(
        x=[p.day for p in projected],
        y=[p.balance_cents / 100 for p in projected],
        name="Projection (estimation)",
        line=dict(color=BLUE, width=2.5, dash="dash"),
        customdata=[format_mad(p.balance_cents) for p in projected],
        hovertemplate="%{x|%d/%m/%Y}<br>Projection : %{customdata}<extra></extra>",
    ))
    if scenario is not None:
        scenario_points = [p for p in scenario.scenario.points if p.kind != KIND_OBSERVED]
        fig.add_trace(go.Scatter(
            x=[p.day for p in scenario_points],
            y=[p.balance_cents / 100 for p in scenario_points],
            name="Avec la simulation",
            line=dict(color=AMBER, width=2, dash="dot"),
            customdata=[format_mad(p.balance_cents) for p in scenario_points],
            hovertemplate="%{x|%d/%m/%Y}<br>Avec simulation : %{customdata}<extra></extra>",
        ))
    events = [f for f in baseline.flows if f.source == "planned"]
    if events:
        balance_by_day = {p.day: p.balance_cents for p in projected}
        fig.add_trace(go.Scatter(
            x=[f.on for f in events],
            y=[balance_by_day.get(f.on, 0) / 100 for f in events],
            mode="markers",
            name="Opérations planifiées",
            marker=dict(symbol="diamond", size=10, color=AMBER, line=dict(color="white", width=1)),
            customdata=[[f.label, format_mad(f.signed_cents, sign=True)] for f in events],
            hovertemplate="%{x|%d/%m/%Y}<br>%{customdata[0]}<br>%{customdata[1]}<extra></extra>",
        ))
    fig.add_hline(y=0, line=dict(color=RED, width=1, dash="dot"))
    return _layout(fig, 380)


def budget_chart(statuses: Sequence[BudgetStatus]) -> go.Figure:
    categories = [s.category for s in statuses]
    spent_colors = [
        RED if s.level == "over" else AMBER if s.level == "warning" else GREEN for s in statuses
    ]
    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="Budget prévu",
        y=categories,
        x=[s.planned_cents / 100 for s in statuses],
        orientation="h",
        marker_color=COLORS["surface_alt"],
        customdata=[format_mad(s.planned_cents) for s in statuses],
        hovertemplate="%{y}<br>Prévu : %{customdata}<extra></extra>",
    ))
    fig.add_trace(go.Bar(
        name="Dépenses réelles",
        y=categories,
        x=[s.spent_cents / 100 for s in statuses],
        orientation="h",
        marker_color=spent_colors,
        customdata=[format_mad(s.spent_cents) for s in statuses],
        hovertemplate="%{y}<br>Dépensé : %{customdata}<extra></extra>",
    ))
    fig.update_layout(barmode="group", bargap=0.25)
    fig.update_yaxes(autorange="reversed")
    return _layout(fig, max(260, 64 * len(statuses) + 90))
