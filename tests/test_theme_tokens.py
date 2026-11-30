"""Tests des jetons de design : palette officielle, contrastes et thèmes."""

from components import theme, tokens


def test_official_brand_palette_matches_the_brief():
    assert tokens.BRAND_PALETTE == {
        "petrol": "#173F3B",
        "sage": "#A8C8B5",
        "ivory": "#F4F0E7",
        "terracotta": "#D58B72",
        "gold": "#D4B879",
        "charcoal": "#293431",
    }


def test_required_colors_are_hex_values():
    for name in (
        "ink", "emerald", "mint", "sage", "gold", "coral", "terracotta",
        "bg", "surface", "surface_alt", "border", "text", "muted",
    ):
        value = tokens.COLORS[name]
        assert value.startswith("#") and len(value) == 7, name


def test_light_theme_contrasts_are_accessible():
    colors = tokens.COLORS
    assert tokens.contrast_ratio(colors["text"], colors["bg"]) >= 7.0
    assert tokens.contrast_ratio(colors["text"], colors["surface"]) >= 7.0
    assert tokens.contrast_ratio(colors["muted"], colors["bg"]) >= 4.5
    assert tokens.contrast_ratio(colors["ink"], colors["bg"]) >= 7.0


def test_dark_theme_contrasts_are_accessible():
    colors = tokens.DARK_COLORS
    assert tokens.contrast_ratio(colors["text"], colors["bg"]) >= 7.0
    assert tokens.contrast_ratio(colors["text"], colors["surface"]) >= 7.0
    assert tokens.contrast_ratio(colors["muted"], colors["bg"]) >= 4.5


def test_chart_palette_uses_theme_colors():
    assert len(tokens.CHART_PALETTE) >= 6
    assert all(color.startswith("#") and len(color) == 7 for color in tokens.CHART_PALETTE)
    assert tokens.CHART_PALETTE[0] == tokens.BRAND_PALETTE["petrol"]


def test_css_variables_expose_brand_and_legacy_aliases():
    css = tokens.css_variables()
    assert "--fl-color-petrol" in css
    assert "--fl-color-sage" in css
    assert "--fl-color-ivory" in css
    assert "--fl-color-terracotta" in css
    assert "--fl-space-md" in css
    assert "--fl-radius-lg" in css
    assert "--fl-font-display" in css
    assert "--sb-navy: var(--fl-color-ink)" in css


def test_dark_css_variables_are_distinct_from_light():
    light = tokens.css_variables(dark=False)
    dark = tokens.css_variables(dark=True)
    assert light != dark
    assert tokens.DARK_COLORS["bg"] in dark


def test_build_css_contains_theme_overrides_only_when_dark():
    light_css = theme.build_css(dark=False)
    dark_css = theme.build_css(dark=True)
    assert "design-petrol" in light_css
    assert "fl-card-status" in light_css
    assert "stAppViewContainer" not in light_css
    assert "stAppViewContainer" in dark_css
