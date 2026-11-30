"""Tests de la mascotte Flo : expressions, SVG accessible, sans ressource externe."""

from components.mascot import (
    DEFAULT_EXPRESSION,
    MASCOT_EXPRESSIONS,
    mascot_svg,
    normalize_expression,
)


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
