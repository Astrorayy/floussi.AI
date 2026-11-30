"""Jetons de design Floussi.

Source unique des couleurs, espacements, rayons, ombres et typographies. Ce
module n'importe pas Streamlit : il peut être testé sans interface et alimente
à la fois le CSS (`components/theme.py`), les SVG (`components/mascot.py`) et
les graphiques Plotly (`components/charts.py`).

Palette officielle « Modern Moroccan FinTech » :
- vert pétrole #173F3B (confiance, couleur principale) ;
- vert sauge #A8C8B5 (sérénité, couleur secondaire) ;
- ivoire chaud #F4F0E7 (fonds) ;
- terracotta #D58B72 (accents humains) ;
- or doux #D4B879 (épargne et réussite) ;
- charbon vert #293431 (textes et thème sombre).
"""

from __future__ import annotations

BRAND_NAME = "Floussi"
BRAND_SUFFIX = ".AI"
BRAND_TAGLINE = "Votre argent. Vos projets. Votre avenir."

# Palette officielle, nommée comme dans la direction artistique.
BRAND_PALETTE = {
    "petrol": "#173F3B",
    "sage": "#A8C8B5",
    "ivory": "#F4F0E7",
    "terracotta": "#D58B72",
    "gold": "#D4B879",
    "charcoal": "#293431",
}

# Couleurs sémantiques. Les clés historiques (`ink`, `emerald`, `mint`, `gold`,
# `coral`, `sky`) sont conservées pour ne pas casser les pages existantes.
COLORS = {
    "ink": BRAND_PALETTE["petrol"],
    "ink_soft": BRAND_PALETTE["charcoal"],
    "emerald": BRAND_PALETTE["petrol"],
    "emerald_dark": "#0F2C29",
    "mint": "#5F8A76",
    "mint_soft": "#E7F0EA",
    "sage": BRAND_PALETTE["sage"],
    "sage_soft": "#EDF4EF",
    "gold": BRAND_PALETTE["gold"],
    "gold_dark": "#7A5C26",
    "gold_soft": "#F7EFDC",
    "coral": "#B85C43",
    "coral_soft": "#F8E6DF",
    "terracotta": BRAND_PALETTE["terracotta"],
    "terracotta_soft": "#FBEDE7",
    "sky": "#5B7C86",
    "sky_soft": "#E7EFF0",
    "petrol": BRAND_PALETTE["petrol"],
    "ivory": BRAND_PALETTE["ivory"],
    "charcoal": BRAND_PALETTE["charcoal"],
    "bg": BRAND_PALETTE["ivory"],
    "surface": "#FFFFFF",
    "surface_alt": "#EDE8DC",
    "border": "#DCD5C5",
    "text": BRAND_PALETTE["charcoal"],
    "muted": "#5F6B66",
    "white": "#FFFFFF",
}

# Thème sombre : mêmes rôles sémantiques, contrastes vérifiés sur le fond.
DARK_COLORS = {
    "ink": "#F4F0E7",
    "ink_soft": "#D9D3C5",
    "emerald": "#A8C8B5",
    "emerald_dark": "#C3DCCB",
    "mint": "#A8C8B5",
    "mint_soft": "#243430",
    "sage": "#A8C8B5",
    "sage_soft": "#26352F",
    "gold": "#D4B879",
    "gold_dark": "#E8D3A4",
    "gold_soft": "#3A3322",
    "coral": "#E0A08B",
    "coral_soft": "#3C2A24",
    "terracotta": "#D58B72",
    "terracotta_soft": "#3C2A24",
    "sky": "#9DB8BF",
    "sky_soft": "#253236",
    "petrol": "#A8C8B5",
    "ivory": "#1D2523",
    "charcoal": "#F4F0E7",
    "bg": "#1D2523",
    "surface": "#252F2C",
    "surface_alt": "#2E3935",
    "border": "#3B4743",
    "text": "#F0ECE2",
    "muted": "#A8B2AD",
    "white": "#FFFFFF",
}

SPACING = {
    "2xs": "0.2rem",
    "xs": "0.35rem",
    "sm": "0.6rem",
    "md": "1rem",
    "lg": "1.6rem",
    "xl": "2.4rem",
    "2xl": "3.2rem",
}

# Rayons volontairement contenus : une application financière premium n'est pas
# une succession de bulles.
RADIUS = {
    "sm": "6px",
    "md": "10px",
    "lg": "14px",
    "xl": "18px",
    "pill": "999px",
}

SHADOWS = {
    "sm": "0 1px 2px rgba(23, 63, 59, 0.06)",
    "md": "0 8px 24px rgba(23, 63, 59, 0.08)",
    "card": "0 14px 32px rgba(23, 63, 59, 0.22)",
}

FONT_SANS = 'Inter, "Segoe UI", system-ui, -apple-system, Roboto, sans-serif'
FONT_DISPLAY = 'Manrope, Inter, "Segoe UI", system-ui, sans-serif'
FONT_MONO = '"Cascadia Code", "SFMono-Regular", Consolas, monospace'

TYPE_SCALE = {
    "display": "2.1rem",
    "h1": "1.75rem",
    "h2": "1.3rem",
    "h3": "1.08rem",
    "body": "1rem",
    "small": "0.88rem",
    "caption": "0.78rem",
}

# Palette des graphiques : mêmes couleurs que l'interface, dans un ordre lisible.
CHART_PALETTE = [
    BRAND_PALETTE["petrol"],
    "#5F8A76",
    BRAND_PALETTE["gold"],
    BRAND_PALETTE["terracotta"],
    "#5B7C86",
    "#8A6A2F",
    BRAND_PALETTE["sage"],
    "#9CC9B8",
    "#E4C98C",
    "#A9C4D6",
]


def _declarations(colors: dict[str, str]) -> list[str]:
    lines = [f"--fl-color-{name.replace('_', '-')}: {value};" for name, value in colors.items()]
    lines += [f"--fl-space-{name}: {value};" for name, value in SPACING.items()]
    lines += [f"--fl-radius-{name}: {value};" for name, value in RADIUS.items()]
    lines += [f"--fl-shadow-{name}: {value};" for name, value in SHADOWS.items()]
    lines += [
        f"--fl-font-sans: {FONT_SANS};",
        f"--fl-font-display: {FONT_DISPLAY};",
        f"--fl-font-mono: {FONT_MONO};",
    ]
    return lines


def css_variables(dark: bool = False) -> str:
    """Déclarations CSS `--fl-*` et alias `--sb-*` pour compatibilité."""
    colors = DARK_COLORS if dark else COLORS
    lines = _declarations(colors)
    lines += [
        # Alias historiques : les composants existants continuent de fonctionner.
        "--sb-navy: var(--fl-color-ink);",
        "--sb-blue: var(--fl-color-emerald);",
        "--sb-text: var(--fl-color-text);",
        "--sb-muted: var(--fl-color-muted);",
        "--sb-border: var(--fl-color-border);",
        "--sb-card: var(--fl-color-surface);",
        "--sb-bg: var(--fl-color-bg);",
        "--sb-green: var(--fl-color-emerald);",
        "--sb-green-bg: var(--fl-color-mint-soft);",
        "--sb-red: var(--fl-color-coral);",
        "--sb-red-bg: var(--fl-color-coral-soft);",
        "--sb-amber: var(--fl-color-gold-dark);",
        "--sb-amber-bg: var(--fl-color-gold-soft);",
        "--sb-blue-bg: var(--fl-color-sky-soft);",
    ]
    return "\n  ".join(lines)


def _channel(value: int) -> float:
    normalized = value / 255
    return normalized / 12.92 if normalized <= 0.04045 else ((normalized + 0.055) / 1.055) ** 2.4


def relative_luminance(hex_color: str) -> float:
    """Luminance relative WCAG d'une couleur `#RRGGBB`."""
    value = hex_color.lstrip("#")
    if len(value) != 6:
        raise ValueError("Couleur hexadécimale attendue au format #RRGGBB.")
    red, green, blue = (int(value[index : index + 2], 16) for index in (0, 2, 4))
    return 0.2126 * _channel(red) + 0.7152 * _channel(green) + 0.0722 * _channel(blue)


def contrast_ratio(first: str, second: str) -> float:
    """Ratio de contraste WCAG entre deux couleurs."""
    high, low = sorted((relative_luminance(first), relative_luminance(second)), reverse=True)
    return (high + 0.05) / (low + 0.05)
