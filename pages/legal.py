"""Mentions légales : informations sur l'éditeur, les données et les limites du service."""

from __future__ import annotations

import streamlit as st

from components.widgets import page_header
from services.legal import LEGAL_VERSION, load_legal_text

page_header(
    "Mentions légales",
    "Éditeur, données personnelles, assistant IA, Floussi Card et limites du service.",
)
st.warning(
    "Document provisoire : les champs « [À COMPLÉTER] » doivent être renseignés et "
    "l'ensemble doit être validé par un juriste avant publication."
)
st.caption(f"Version du {LEGAL_VERSION} · droit marocain · Floussi n'est pas un conseil financier.")
st.markdown(
    """
**En résumé**

- Floussi est un outil de gestion budgétaire, pas une banque ni un établissement de paiement.
- Les offres Free et Premium ne donnent lieu à aucun paiement dans cette version.
- La Floussi Card est une maquette ; Floussi Shop et Floussi Invest ne sont pas actifs.
- Les activités réglementées supposeront des partenaires habilités et une validation juridique.
"""
)
st.markdown(load_legal_text())
st.divider()
st.caption(
    "Floussi n'est ni une banque, ni un établissement de paiement. Aucun virement ni paiement "
    "n'est exécuté depuis l'application. La Floussi Card présentée est une maquette."
)
