"""Offres Free et Premium : comparaison informative, sans paiement."""

from __future__ import annotations

from html import escape

import streamlit as st

from components.paywall import render_plan_badge
from components.session import require_user
from components.widgets import demo_notice, page_header, section_title
from services import plans

user = require_user()
page_header(
    "Offres",
    "Les outils essentiels restent gratuits. Premium ajoute de la profondeur, jamais l'accès à vos données.",
)
if user.is_demo:
    demo_notice()

render_plan_badge(user)
st.caption(
    "L'offre Premium est en préparation : aucun prix n'est demandé et aucun paiement réel n'est traité. "
    "La carte interne Floussi fonctionne avec des recharges et des frais simulés, sans donnée bancaire."
)

section_title("Comparaison", "Ce qui est inclus dans chaque offre.")
rows = []
for label, free_value, premium_value in plans.COMPARISON_ROWS:
    free_class = "no" if free_value == "—" else "yes"
    premium_class = "no" if premium_value == "—" else "yes"
    rows.append(
        f"<tr><td>{escape(label)}</td>"
        f'<td class="{free_class}">{escape(free_value)}</td>'
        f'<td class="{premium_class}">{escape(premium_value)}</td></tr>'
    )
st.markdown(
    '<table class="fl-compare"><thead><tr><th>Fonction</th><th>Free</th><th>Premium</th></tr></thead>'
    f"<tbody>{''.join(rows)}</tbody></table>",
    unsafe_allow_html=True,
)

section_title("En détail", "Les mêmes garanties de calcul et de confidentialité dans les deux offres.")
free_column, premium_column = st.columns(2)
with free_column:
    with st.container(border=True):
        st.markdown(f"**{plans.PLAN_LABELS[plans.FREE]}**")
        for item in plans.FREE_FEATURES:
            st.markdown(f"- {item}")
with premium_column:
    with st.container(border=True):
        st.markdown(f"**{plans.PLAN_LABELS[plans.PREMIUM]}** · {plans.PREMIUM_PRICE_LABEL}")
        for item in plans.PREMIUM_BENEFITS:
            st.markdown(f"- {item}")

st.info(
    "L'assistant IA Free est limité à "
    f"{plans.FREE_AI_MONTHLY_QUOTA} questions par mois. Le quota est stocké séparément de "
    "l'historique : effacer la conversation ne le réinitialise pas. Les comptes de démonstration "
    "bénéficient de toutes les fonctions."
)
st.caption(
    "Aucune donnée financière personnelle n'est vendue. Les futures offres partenaires seront "
    "clairement identifiées et ne conditionneront pas l'accès à vos propres données."
)
st.page_link("pages/legal.py", label="Consulter les mentions légales", icon=":material/gavel:")
