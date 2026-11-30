"""Tests de la mascotte Flo : expressions, SVG accessible, sans ressource externe."""

from datetime import date
from urllib.parse import unquote

from components.mascot import (
    BLUE,
    DEFAULT_EXPRESSION,
    MASCOT_EXPRESSIONS,
    mascot_data_uri,
    mascot_svg,
    normalize_expression,
)
from services.analytics import mascot_expression
from services.finance_engine import BudgetStatus, GoalProgress, GOAL_STATUS_REACHED


def test_mascot_svg_is_accessible_by_default():
    svg = mascot_svg()
    assert svg.startswith("<svg")
    assert 'role="img"' in svg
    assert 'aria-label="Flo, la mascotte Floussi"' in svg
    assert "<title>Flo, la mascotte Floussi</title>" in svg
    assert 'data-expression="happy"' in svg


def test_decorative_mascot_is_hidden_from_screen_readers():
    svg = mascot_svg(decorative=True)
    assert 'aria-hidden="true"' in svg
    assert "<title>" not in svg


def test_mascot_size_is_bounded():
    assert 'width="24"' in mascot_svg(1)
    assert 'width="320"' in mascot_svg(1000)


def test_mascot_does_not_load_external_resources():
    for expression in MASCOT_EXPRESSIONS:
        svg = mascot_svg(expression=expression)
        assert "href=" not in svg
        assert "url(http" not in svg
        assert "<image" not in svg


def test_six_expressions_are_available_and_distinct():
    assert len(MASCOT_EXPRESSIONS) == 6
    assert DEFAULT_EXPRESSION in MASCOT_EXPRESSIONS
    rendered = {expression: mascot_svg(expression=expression) for expression in MASCOT_EXPRESSIONS}
    assert len(set(rendered.values())) == len(rendered)
    for expression, svg in rendered.items():
        assert f'data-expression="{expression}"' in svg


def test_unknown_expression_falls_back_to_default():
    assert normalize_expression("inconnue") == DEFAULT_EXPRESSION
    assert normalize_expression(None) == DEFAULT_EXPRESSION
    assert 'data-expression="happy"' in mascot_svg(expression="inconnue")


def test_expressions_have_french_labels():
    labels = " ".join(MASCOT_EXPRESSIONS.values()).lower()
    for word in ("heureuse", "encourageante", "surprise", "réfléchie", "sérieuse", "célébration"):
        assert word in labels


def test_mascot_is_a_blue_cartoon_card():
    svg = mascot_svg()
    assert BLUE in svg
    assert "linearGradient" in svg
    assert "FLOUSSI" in svg
    # Puce dorée et visage : la mascotte est bien une carte, pas un simple rond.
    assert '<rect x="22" y="37" width="16" height="11"' in svg
    assert "EAF3FF" in svg


def test_mascot_data_uri_is_self_contained_and_decorative():
    uri = mascot_data_uri()
    assert uri.startswith("data:image/svg+xml,")
    svg = unquote(uri.split(",", 1)[1])
    assert svg.startswith("<svg")
    assert 'aria-hidden="true"' in svg
    assert 'data-expression="happy"' in svg
    assert "<title>" not in svg
    assert "href=" not in svg
    assert "url(http" not in svg
    assert "<image" not in svg


def test_mascot_data_uri_changes_with_expression_and_size():
    happy = mascot_data_uri("happy")
    serious = mascot_data_uri("serious")
    assert happy != serious
    assert 'width="64"' in unquote(mascot_data_uri("happy", size=64))
    assert 'width="320"' in unquote(mascot_data_uri("happy", size=9999))


def _budget(level: str) -> BudgetStatus:
    return BudgetStatus(1, "Loisirs", 10_000, 8_000, level)


def _goal(status: str = GOAL_STATUS_REACHED) -> GoalProgress:
    return GoalProgress(
        goal_id=1,
        name="Voyage",
        deadline=date(2027, 1, 1),
        target_cents=100_000,
        saved_cents=100_000,
        remaining_cents=0,
        progress_pct=100.0,
        months_left=0,
        monthly_needed_cents=0,
        status=status,
    )


def test_mascot_expression_follows_financial_health():
    assert mascot_expression(50_000, 40_000, [], [_goal()]) == "celebration"
    assert mascot_expression(-1, 40_000) == "serious"
    assert mascot_expression(50_000, -1) == "serious"
    assert mascot_expression(50_000, 40_000, [_budget("over")]) == "serious"
    assert mascot_expression(50_000, 40_000, [_budget("warning")]) == "thinking"
    assert mascot_expression(50_000, 40_000) == "thinking"
    assert mascot_expression(40_000, 50_000) == "encouraging"
    assert mascot_expression(50_000, 50_000) == "happy"


def test_mascot_expression_prioritises_risk_over_celebration():
    assert mascot_expression(-10, -20, [], [_goal()]) == "serious"
    assert mascot_expression(50_000, 40_000, [_budget("over")], [_goal()]) == "serious"
