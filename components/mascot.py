"""Mascotte Floussi « Flo » : SVG inline, sans image ni ressource externe.

Flo est une pièce de monnaie personnifiée, pas une carte bancaire avec des yeux.
Le SVG est décoratif ou porte un titre accessible selon l'usage. Il ne contient
aucune donnée utilisateur et ne fait aucun appel réseau.

Expressions disponibles : heureuse, encourageante, surprise, réfléchie,
sérieuse et célébration. Elles restent discrètes dans l'interface.
"""

from __future__ import annotations

from html import escape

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


def normalize_expression(expression: str | None) -> str:
    return expression if expression in MASCOT_EXPRESSIONS else DEFAULT_EXPRESSION


def _face(expression: str) -> tuple[str, str, str, str, str]:
    """Renvoie (sourcils, yeux, bouche, joues, accents) pour une expression."""
    ink = COLORS["charcoal"]
    white = COLORS["white"]
    coral = COLORS["coral"]
    gold = COLORS["gold"]
    mint = COLORS["mint"]

    if expression == "encouraging":
        brows = f'<path d="M40 44 Q46 40 52 44" fill="none" stroke="{ink}" stroke-width="3" stroke-linecap="round"/>'
        brows += f'<path d="M68 42 Q74 38 80 43" fill="none" stroke="{ink}" stroke-width="3" stroke-linecap="round"/>'
        eyes = f'<path d="M41 56 Q46 51 51 56" fill="none" stroke="{ink}" stroke-width="3.4" stroke-linecap="round"/>'
        eyes += f'<circle cx="74" cy="55" r="5" fill="{white}"/><circle cx="75" cy="56" r="2.4" fill="{ink}"/>'
        mouth = f'<path d="M48 70 Q60 79 72 70" fill="none" stroke="{ink}" stroke-width="4" stroke-linecap="round"/>'
        cheeks = f'<circle cx="40" cy="67" r="5" fill="{coral}" opacity=".26"/><circle cx="80" cy="67" r="5" fill="{coral}" opacity=".26"/>'
        accents = f'<path d="M100 34 L102 40 L108 42 L102 44 L100 50 L98 44 L92 42 L98 40 Z" fill="{gold}"/>'
        return brows, eyes, mouth, cheeks, accents

    if expression == "surprised":
        brows = f'<path d="M39 43 Q46 37 53 43" fill="none" stroke="{ink}" stroke-width="3" stroke-linecap="round"/>'
        brows += f'<path d="M67 43 Q74 37 81 43" fill="none" stroke="{ink}" stroke-width="3" stroke-linecap="round"/>'
        eyes = f'<circle cx="46" cy="56" r="6" fill="{white}"/><circle cx="46" cy="57" r="2.6" fill="{ink}"/>'
        eyes += f'<circle cx="74" cy="56" r="6" fill="{white}"/><circle cx="74" cy="57" r="2.6" fill="{ink}"/>'
        mouth = f'<circle cx="60" cy="72" r="5" fill="none" stroke="{ink}" stroke-width="3.4"/>'
        cheeks = ""
        accents = (
            f'<path d="M24 38 L18 32 M96 38 L102 32 M30 24 L26 18" stroke="{gold}" '
            'stroke-width="2.4" stroke-linecap="round"/>'
        )
        return brows, eyes, mouth, cheeks, accents

    if expression == "thinking":
        brows = f'<path d="M40 44 L52 46" stroke="{ink}" stroke-width="3" stroke-linecap="round"/>'
        brows += f'<path d="M68 46 L80 42" stroke="{ink}" stroke-width="3" stroke-linecap="round"/>'
        eyes = f'<circle cx="46" cy="55" r="5" fill="{white}"/><circle cx="48" cy="53" r="2.4" fill="{ink}"/>'
        eyes += f'<circle cx="74" cy="55" r="5" fill="{white}"/><circle cx="76" cy="53" r="2.4" fill="{ink}"/>'
        mouth = f'<path d="M50 72 L70 72" stroke="{ink}" stroke-width="4" stroke-linecap="round"/>'
        cheeks = ""
        accents = (
            f'<circle cx="96" cy="28" r="3" fill="{gold}"/>'
            f'<circle cx="104" cy="22" r="2" fill="{gold}" opacity=".7"/>'
            f'<circle cx="108" cy="30" r="1.4" fill="{gold}" opacity=".5"/>'
        )
        return brows, eyes, mouth, cheeks, accents

    if expression == "serious":
        brows = f'<path d="M39 44 L52 47" stroke="{ink}" stroke-width="3" stroke-linecap="round"/>'
        brows += f'<path d="M68 47 L81 44" stroke="{ink}" stroke-width="3" stroke-linecap="round"/>'
        eyes = f'<circle cx="46" cy="55" r="4.4" fill="{white}"/><circle cx="46" cy="56" r="2.1" fill="{ink}"/>'
        eyes += f'<circle cx="74" cy="55" r="4.4" fill="{white}"/><circle cx="74" cy="56" r="2.1" fill="{ink}"/>'
        mouth = f'<path d="M50 72 L70 72" stroke="{ink}" stroke-width="4" stroke-linecap="round"/>'
        cheeks = ""
        accents = ""
        return brows, eyes, mouth, cheeks, accents

    if expression == "celebration":
        brows = f'<path d="M39 43 Q46 38 53 43" fill="none" stroke="{ink}" stroke-width="3" stroke-linecap="round"/>'
        brows += f'<path d="M67 43 Q74 38 81 43" fill="none" stroke="{ink}" stroke-width="3" stroke-linecap="round"/>'
        eyes = f'<path d="M41 57 Q46 50 51 57" fill="none" stroke="{ink}" stroke-width="3.6" stroke-linecap="round"/>'
        eyes += f'<path d="M69 57 Q74 50 79 57" fill="none" stroke="{ink}" stroke-width="3.6" stroke-linecap="round"/>'
        mouth = f'<path d="M46 68 Q60 84 74 68 Z" fill="{ink}"/>'
        cheeks = f'<circle cx="38" cy="68" r="5" fill="{coral}" opacity=".30"/><circle cx="82" cy="68" r="5" fill="{coral}" opacity=".30"/>'
        accents = (
            f'<path d="M22 28 L24 34 L30 36 L24 38 L22 44 L20 38 L14 36 L20 34 Z" fill="{gold}"/>'
            f'<path d="M98 30 L100 35 L105 37 L100 39 L98 44 L96 39 L91 37 L96 35 Z" fill="{gold}"/>'
            f'<circle cx="106" cy="54" r="2.2" fill="{coral}"/>'
            f'<circle cx="16" cy="58" r="2" fill="{mint}"/>'
        )
        return brows, eyes, mouth, cheeks, accents

    # happy (défaut)
    brows = f'<path d="M40 44 Q46 40 52 44" fill="none" stroke="{ink}" stroke-width="3" stroke-linecap="round"/>'
    brows += f'<path d="M68 44 Q74 40 80 44" fill="none" stroke="{ink}" stroke-width="3" stroke-linecap="round"/>'
    eyes = f'<circle cx="46" cy="55" r="5" fill="{white}"/><circle cx="47" cy="56" r="2.4" fill="{ink}"/>'
    eyes += f'<circle cx="74" cy="55" r="5" fill="{white}"/><circle cx="75" cy="56" r="2.4" fill="{ink}"/>'
    mouth = f'<path d="M48 70 Q60 80 72 70" fill="none" stroke="{ink}" stroke-width="4" stroke-linecap="round"/>'
    cheeks = f'<circle cx="40" cy="67" r="5" fill="{coral}" opacity=".26"/><circle cx="80" cy="67" r="5" fill="{coral}" opacity=".26"/>'
    accents = f'<path d="M96 26 L98 32 L104 34 L98 36 L96 42 L94 36 L88 34 L94 32 Z" fill="{gold}"/>'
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
    body = COLORS["petrol"]
    ring = COLORS["sage"]
    face = COLORS["ivory"]
    ink = COLORS["charcoal"]
    gold = COLORS["gold"]
    gold_dark = COLORS["gold_dark"]

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 120 120" class="{css_class}" data-expression="{expression}" {accessibility}>
{title}
<ellipse cx="60" cy="109" rx="30" ry="6" fill="{ink}" opacity=".10"/>
<circle cx="60" cy="58" r="38" fill="{body}"/>
<circle cx="60" cy="58" r="31" fill="none" stroke="{ring}" stroke-width="2.2" opacity=".75"/>
<path d="M36 28 C40 16, 54 14, 60 24 C66 14, 80 16, 84 28" fill="none" stroke="{ring}" stroke-width="4.5" stroke-linecap="round"/>
{accents}
{brows}
{eyes}
{mouth}
{cheeks}
<path d="M28 84 Q20 78 24 70" fill="none" stroke="{ring}" stroke-width="5" stroke-linecap="round"/>
<path d="M92 84 Q100 88 104 80" fill="none" stroke="{ring}" stroke-width="5" stroke-linecap="round"/>
<circle cx="94" cy="79" r="13" fill="{gold}" stroke="{gold_dark}" stroke-width="2"/>
<circle cx="94" cy="79" r="9" fill="none" stroke="{gold_dark}" stroke-width="1" opacity=".55"/>
<text x="94" y="84" text-anchor="middle" font-family="Manrope, Inter, Segoe UI, sans-serif" font-size="14" font-weight="700" fill="{gold_dark}">F</text>
</svg>"""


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
