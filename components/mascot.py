"""Mascotte Floussi « Flo » : SVG inline, sans image ni ressource externe.

Flo est une **carte bancaire bleue cartoon** : un rectangle arrondi avec un
visage, des petits bras et des jambes. Elle n'est pas une vraie carte et ne
contient aucune donnée utilisateur. Le SVG est décoratif ou porte un titre
accessible selon l'usage. Il ne fait aucun appel réseau.

Expressions disponibles : heureuse, encourageante, surprise, réfléchie,
sérieuse et célébration. Elles peuvent être choisies selon la situation
financière (voir `services.analytics.mascot_expression`).
"""

from __future__ import annotations

from html import escape
from urllib.parse import quote

from components.tokens import COLORS

MASCOT_NAME = "Flo"
MASCOT_ALT = "Flo, la mascotte Floussi"

MASCOT_EXPRESSIONS = {
    "happy": "Heureuse",
    "encouraging": "Encourageante",
    "surprised": "Surprise",
    "thinking": "Réfléchie",
    "serious": "Sérieuse",
    "celebration": "Célébration",
}
DEFAULT_EXPRESSION = "happy"

# Palette propre à la mascotte : un bleu franc, lisible sur fond clair et sombre.
BLUE = "#2F6FED"
BLUE_DARK = "#1E4FB8"
BLUE_LIGHT = "#8FBCFF"
FACE = "#EAF3FF"
WHITE = "#FFFFFF"


def normalize_expression(expression: str | None) -> str:
    return expression if expression in MASCOT_EXPRESSIONS else DEFAULT_EXPRESSION


def _face(expression: str) -> tuple[str, str, str, str, str]:
    """Renvoie (sourcils, yeux, bouche, joues, accents) pour une expression."""
    ink = COLORS["charcoal"]
    coral = COLORS["coral"]
    gold = COLORS["gold"]
    mint = COLORS["mint"]

    if expression == "encouraging":
        brows = (
            f'<path d="M35 51 Q41 47 47 51" fill="none" stroke="{ink}" stroke-width="2.6" stroke-linecap="round"/>'
            f'<path d="M73 51 Q79 47 85 51" fill="none" stroke="{ink}" stroke-width="2.6" stroke-linecap="round"/>'
        )
        eyes = (
            f'<path d="M36 60 Q41 55 46 60" fill="none" stroke="{ink}" stroke-width="3" stroke-linecap="round"/>'
            f'<circle cx="78" cy="59" r="4.6" fill="{WHITE}"/><circle cx="79" cy="60" r="2.2" fill="{ink}"/>'
        )
        mouth = f'<path d="M50 71 Q60 79 70 71" fill="none" stroke="{ink}" stroke-width="3.6" stroke-linecap="round"/>'
        cheeks = (
            f'<circle cx="36" cy="70" r="4.4" fill="{coral}" opacity=".26"/>'
            f'<circle cx="84" cy="70" r="4.4" fill="{coral}" opacity=".26"/>'
        )
        accents = (
            f'<path d="M104 28 L106 34 L112 36 L106 38 L104 44 L102 38 L96 36 L102 34 Z" fill="{gold}"/>'
            f'<path d="M17 42 L15 48" stroke="{mint}" stroke-width="2.4" stroke-linecap="round"/>'
        )
        return brows, eyes, mouth, cheeks, accents

    if expression == "surprised":
        brows = (
            f'<path d="M34 50 Q41 44 48 50" fill="none" stroke="{ink}" stroke-width="2.8" stroke-linecap="round"/>'
            f'<path d="M72 50 Q79 44 86 50" fill="none" stroke="{ink}" stroke-width="2.8" stroke-linecap="round"/>'
        )
        eyes = (
            f'<circle cx="41" cy="60" r="5.6" fill="{WHITE}"/><circle cx="41" cy="61" r="2.4" fill="{ink}"/>'
            f'<circle cx="79" cy="60" r="5.6" fill="{WHITE}"/><circle cx="79" cy="61" r="2.4" fill="{ink}"/>'
        )
        mouth = f'<circle cx="60" cy="73" r="4.6" fill="none" stroke="{ink}" stroke-width="3.2"/>'
        cheeks = ""
        accents = (
            f'<path d="M22 36 L18 30 M98 36 L102 30 M30 26 L26 20" stroke="{gold}" '
            'stroke-width="2.2" stroke-linecap="round"/>'
        )
        return brows, eyes, mouth, cheeks, accents

    if expression == "thinking":
        brows = (
            f'<path d="M35 50 L47 52" stroke="{ink}" stroke-width="2.6" stroke-linecap="round"/>'
            f'<path d="M73 52 L85 48" stroke="{ink}" stroke-width="2.6" stroke-linecap="round"/>'
        )
        eyes = (
            f'<circle cx="41" cy="59" r="4.4" fill="{WHITE}"/><circle cx="43" cy="57" r="2.1" fill="{ink}"/>'
            f'<circle cx="79" cy="59" r="4.4" fill="{WHITE}"/><circle cx="81" cy="57" r="2.1" fill="{ink}"/>'
        )
        mouth = f'<path d="M51 73 L69 73" stroke="{ink}" stroke-width="3.6" stroke-linecap="round"/>'
        cheeks = ""
        accents = (
            f'<circle cx="99" cy="24" r="2.8" fill="{gold}"/>'
            f'<circle cx="106" cy="18" r="1.8" fill="{gold}" opacity=".7"/>'
            f'<circle cx="110" cy="26" r="1.2" fill="{gold}" opacity=".5"/>'
        )
        return brows, eyes, mouth, cheeks, accents

    if expression == "serious":
        brows = (
            f'<path d="M34 51 L47 54" stroke="{ink}" stroke-width="2.8" stroke-linecap="round"/>'
            f'<path d="M73 54 L86 51" stroke="{ink}" stroke-width="2.8" stroke-linecap="round"/>'
        )
        eyes = (
            f'<circle cx="41" cy="60" r="3.8" fill="{WHITE}"/><circle cx="41" cy="61" r="1.9" fill="{ink}"/>'
            f'<circle cx="79" cy="60" r="3.8" fill="{WHITE}"/><circle cx="79" cy="61" r="1.9" fill="{ink}"/>'
        )
        mouth = f'<path d="M51 73 L69 73" stroke="{ink}" stroke-width="3.6" stroke-linecap="round"/>'
        cheeks = ""
        accents = (
            f'<path d="M22 48 L18 52 L22 56" fill="none" stroke="{BLUE_LIGHT}" '
            'stroke-width="2" stroke-linecap="round"/>'
        )
        return brows, eyes, mouth, cheeks, accents

    if expression == "celebration":
        brows = (
            f'<path d="M34 50 Q41 45 48 50" fill="none" stroke="{ink}" stroke-width="2.6" stroke-linecap="round"/>'
            f'<path d="M72 50 Q79 45 86 50" fill="none" stroke="{ink}" stroke-width="2.6" stroke-linecap="round"/>'
        )
        eyes = (
            f'<path d="M36 61 Q41 54 46 61" fill="none" stroke="{ink}" stroke-width="3.2" stroke-linecap="round"/>'
            f'<path d="M74 61 Q79 54 84 61" fill="none" stroke="{ink}" stroke-width="3.2" stroke-linecap="round"/>'
        )
        mouth = f'<path d="M48 68 Q60 84 72 68 Z" fill="{ink}"/>'
        cheeks = (
            f'<circle cx="34" cy="71" r="4.6" fill="{coral}" opacity=".30"/>'
            f'<circle cx="86" cy="71" r="4.6" fill="{coral}" opacity=".30"/>'
        )
        accents = (
            f'<path d="M18 26 L20 32 L26 34 L20 36 L18 42 L16 36 L10 34 L16 32 Z" fill="{gold}"/>'
            f'<path d="M100 24 L102 29 L107 31 L102 33 L100 38 L98 33 L93 31 L98 29 Z" fill="{gold}"/>'
            f'<circle cx="106" cy="50" r="2" fill="{coral}"/>'
            f'<circle cx="14" cy="56" r="1.8" fill="{mint}"/>'
        )
        return brows, eyes, mouth, cheeks, accents

    # happy (défaut)
    brows = (
        f'<path d="M35 51 Q41 47 47 51" fill="none" stroke="{ink}" stroke-width="2.6" stroke-linecap="round"/>'
        f'<path d="M73 51 Q79 47 85 51" fill="none" stroke="{ink}" stroke-width="2.6" stroke-linecap="round"/>'
    )
    eyes = (
        f'<circle cx="41" cy="60" r="4.8" fill="{WHITE}"/><circle cx="42" cy="61" r="2.3" fill="{ink}"/>'
        f'<circle cx="79" cy="60" r="4.8" fill="{WHITE}"/><circle cx="80" cy="61" r="2.3" fill="{ink}"/>'
    )
    mouth = f'<path d="M50 70 Q60 80 70 70" fill="none" stroke="{ink}" stroke-width="3.8" stroke-linecap="round"/>'
    cheeks = (
        f'<circle cx="35" cy="70" r="4.4" fill="{coral}" opacity=".26"/>'
        f'<circle cx="85" cy="70" r="4.4" fill="{coral}" opacity=".26"/>'
    )
    accents = f'<path d="M101 25 L103 31 L109 33 L103 35 L101 41 L99 35 L93 33 L99 31 Z" fill="{gold}"/>'
    return brows, eyes, mouth, cheeks, accents


def mascot_svg(
    size: int = 96,
    *,
    expression: str = DEFAULT_EXPRESSION,
    decorative: bool = False,
    class_name: str = "fl-mascot",
) -> str:
    """Renvoie le SVG de Flo, dimensionné entre 24 et 320 pixels."""
    size = max(24, min(int(size), 320))
    expression = normalize_expression(expression)
    css_class = escape(class_name, quote=True)
    if decorative:
        accessibility = 'aria-hidden="true" focusable="false"'
        title = ""
    else:
        accessibility = 'role="img" aria-label="Flo, la mascotte Floussi"'
        title = "<title>Flo, la mascotte Floussi</title>"

    brows, eyes, mouth, cheeks, accents = _face(expression)
    ink = COLORS["charcoal"]
    gold = COLORS["gold"]
    gold_dark = COLORS["gold_dark"]

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 120 120" class="{css_class}" data-expression="{expression}" {accessibility}>
{title}
<defs>
<linearGradient id="flo-blue-{size}" x1="0" y1="0" x2="1" y2="1">
<stop offset="0%" stop-color="{BLUE_LIGHT}"/>
<stop offset="55%" stop-color="{BLUE}"/>
<stop offset="100%" stop-color="{BLUE_DARK}"/>
</linearGradient>
</defs>
<ellipse cx="60" cy="108" rx="31" ry="6" fill="{ink}" opacity=".12"/>
<path d="M42 92 L38 103" stroke="{BLUE_DARK}" stroke-width="5" stroke-linecap="round"/>
<path d="M78 92 L82 103" stroke="{BLUE_DARK}" stroke-width="5" stroke-linecap="round"/>
<path d="M16 58 Q6 54 8 44" fill="none" stroke="{BLUE_DARK}" stroke-width="5" stroke-linecap="round"/>
<path d="M104 58 Q114 54 112 44" fill="none" stroke="{BLUE_DARK}" stroke-width="5" stroke-linecap="round"/>
<circle cx="8" cy="43" r="3.6" fill="{BLUE_LIGHT}"/>
<circle cx="112" cy="43" r="3.6" fill="{BLUE_LIGHT}"/>
<rect x="14" y="30" width="92" height="62" rx="14" fill="url(#flo-blue-{size})" stroke="{BLUE_DARK}" stroke-width="2"/>
<rect x="22" y="37" width="16" height="11" rx="2.6" fill="{gold}" stroke="{gold_dark}" stroke-width="1"/>
<path d="M26 42 L34 42" stroke="{gold_dark}" stroke-width="1" opacity=".6"/>
<text x="98" y="45" text-anchor="end" font-family="Manrope, Inter, Segoe UI, sans-serif" font-size="7" font-weight="800" fill="{WHITE}" opacity=".92" letter-spacing=".6">FLOUSSI</text>
<rect x="24" y="50" width="72" height="34" rx="10" fill="{FACE}" opacity=".97"/>
{brows}
{eyes}
{mouth}
{cheeks}
{accents}
<circle cx="101" cy="78" r="3" fill="{WHITE}" opacity=".35"/>
<circle cx="108" cy="83" r="1.8" fill="{WHITE}" opacity=".28"/>
</svg>"""


def mascot_data_uri(
    expression: str = DEFAULT_EXPRESSION,
    *,
    size: int = 120,
    class_name: str = "fl-mascot-bubble",
) -> str:
    """SVG encodé pour servir de fond CSS (bulle flottante), sans ressource externe."""
    svg = mascot_svg(size, expression=expression, decorative=True, class_name=class_name)
    return "data:image/svg+xml," + quote(svg, safe="")


def render_mascot(
    size: int = 96,
    *,
    expression: str = DEFAULT_EXPRESSION,
    decorative: bool = False,
    caption: str | None = None,
) -> None:
    """Affiche Flo dans l'interface Streamlit."""
    import streamlit as st

    st.markdown(mascot_svg(size, expression=expression, decorative=decorative), unsafe_allow_html=True)
    if caption:
        st.caption(caption)
