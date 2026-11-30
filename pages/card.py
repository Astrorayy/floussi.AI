"""Floussi Card : aperçu d'une carte fictive, sans émission ni paiement."""

from __future__ import annotations

from datetime import date
from html import escape

import streamlit as st

from components.mascot import mascot_svg
from components.paywall import paywall
from components.session import require_user
from components.widgets import demo_notice, page_header, section_title
from services import floussi_card as card
from services import plans
from services.formatting import format_date
from services.money import format_mad

user = require_user()
today = date.today()
can_customize = plans.can_access(user, plans.FEATURE_FLOUSSI_CARD)

page_header(
    "Floussi Card",
    "Une carte pensée pour vos budgets. Aperçu d'une maquette, pas d'une carte réelle.",
)
if user.is_demo:
    demo_notice()
st.warning(card.CARD_DISCLAIMER)

if can_customize:
    st.session_state.setdefault("card_design", card.DEFAULT_DESIGN)
    st.session_state.setdefault("card_holder", card.MOCK_CARD["holder"])
    st.session_state.setdefault("card_limit", card.DEFAULT_LIMIT_CENTS)
    st.session_state.setdefault("card_frozen", False)
    st.session_state.setdefault("card_online", True)

design_key = st.session_state.get("card_design", card.DEFAULT_DESIGN) if can_customize else card.DEFAULT_DESIGN
holder = (
    card.normalize_holder(st.session_state.get("card_holder"))
    if can_customize
    else card.MOCK_CARD["holder"]
)
limit_cents = (
    card.normalize_limit(st.session_state.get("card_limit"))
    if can_customize
    else card.DEFAULT_LIMIT_CENTS
)
frozen = bool(st.session_state.get("card_frozen")) if can_customize else False
online = bool(st.session_state.get("card_online", True)) if can_customize else True
status = card.CARD_STATUS_FROZEN if frozen else card.CARD_STATUS_ACTIVE
design = card.card_design(design_key)


def render_card() -> None:
    """Carte fictive : aucun numéro complet, aucun CVV, aucune action de paiement."""
    number = escape(card.masked_number())
    expiry = escape(card.MOCK_CARD["expiry"])
    network = escape(card.MOCK_CARD["network"])
    st.markdown(
        f'<div class="fl-card-stage"><div class="fl-card-visual {design["css_class"]}">'
        f'<div class="fl-card-top"><div class="fl-card-brand">Floussi<span>.</span>Card</div>'
        f'<span class="fl-card-mock">Maquette</span></div>'
        f'<div class="fl-card-chip"></div>'
        f'<div class="fl-card-number">{number}</div>'
        f'<div class="fl-card-bottom">'
        f"<div><small>Titulaire</small>{escape(holder)}</div>"
        f"<div><small>Expire</small>{expiry}</div>"
        f"<div><small>Réseau</small>{network}</div>"
        f"</div></div></div>",
        unsafe_allow_html=True,
    )


tab_preview, tab_customize, tab_history, tab_before = st.tabs(
    ["Aperçu", "Personnalisation", "Historique", "Avant commercialisation"]
)

with tab_preview:
    left, right = st.columns([3, 2])
    with left:
        render_card()
        st.caption(
            f"Design « {design['label']} » · plafond simulé {format_mad(limit_cents)} · "
            f"{card.status_label(status)} · paiements en ligne "
            f"{'autorisés' if online else 'suspendus'} (maquette)"
        )
    with right:
        st.markdown(mascot_svg(72, expression="happy"), unsafe_allow_html=True)
        section_title("Statut", "Aucune inscription n'est ouverte pour le moment.")
        st.info(card.CARD_STATUS)
        st.markdown(
            f'<span class="fl-card-status {"frozen" if frozen else "active"}">'
            f"{escape(card.status_label(status))}</span>",
            unsafe_allow_html=True,
        )
        st.button("Rejoindre la liste d'attente", disabled=True, width="stretch")
        st.caption(
            "Le bouton est volontairement inactif : aucune adresse e-mail n'est collectée et "
            "aucune carte bancaire ne doit être saisie."
        )
        if not can_customize:
            st.page_link("pages/plans.py", label="Découvrir Premium", icon=":material/workspace_premium:")

with tab_customize:
    if not can_customize:
        paywall(
            user,
            plans.FEATURE_FLOUSSI_CARD,
            title="La personnalisation de la carte est incluse dans Premium",
            description="Choisissez un design, un nom et un plafond simulé. Aucune carte réelle n'est émise.",
        )
        st.caption("L'aperçu reste accessible à tous. Aucune donnée bancaire n'est demandée.")
    else:
        section_title(
            "Personnaliser la maquette",
            "Les choix restent dans votre session : rien n'est envoyé à un partenaire.",
        )
        control_left, control_right = st.columns(2)
        with control_left:
            st.selectbox(
                "Design",
                card.DESIGN_KEYS,
                format_func=lambda key: card.card_design(key)["label"],
                key="card_design",
            )
            st.caption(card.card_design(st.session_state["card_design"])["description"])
            st.text_input(
                "Nom affiché sur la carte",
                max_chars=24,
                key="card_holder",
                help="24 caractères maximum. Le nom est affiché en majuscules.",
            )
        with control_right:
            st.selectbox(
                "Plafond mensuel simulé",
                card.CARD_LIMITS_CENTS,
                format_func=format_mad,
                key="card_limit",
            )
            st.toggle("Geler temporairement la carte", key="card_frozen")
            st.toggle("Autoriser les paiements en ligne (maquette)", key="card_online")
        st.markdown(
            f'<div class="fl-card-status {"frozen" if frozen else "active"}">'
            f"{escape(card.status_label(status))}</div>",
            unsafe_allow_html=True,
        )
        if st.button("Réinitialiser la maquette", key="card_reset"):
            st.session_state["card_design"] = card.DEFAULT_DESIGN
            st.session_state["card_holder"] = card.MOCK_CARD["holder"]
            st.session_state["card_limit"] = card.DEFAULT_LIMIT_CENTS
            st.session_state["card_frozen"] = False
            st.session_state["card_online"] = True
            st.rerun()
        st.caption(
            "Le gel et le plafond sont des simulations d'interface. Ils ne bloquent aucun paiement "
            "réel, puisqu'aucune carte réelle n'existe."
        )

with tab_history:
    if not can_customize:
        paywall(
            user,
            plans.FEATURE_FLOUSSI_CARD,
            title="L'historique fictif est inclus dans Premium",
            description="Consultez des opérations de démonstration et leur rattachement aux catégories.",
        )
    else:
        section_title("Historique fictif", "Ces opérations n'ont pas eu lieu et ne débitent aucun compte.")
        transactions = card.mock_transactions(today)
        total = sum(item["amount_cents"] for item in transactions)
        rows = [
            {
                "Date": format_date(item["on"]),
                "Libellé": item["label"],
                "Catégorie": item["category"],
                "Montant": format_mad(item["amount_cents"]),
            }
            for item in transactions
        ]
        st.dataframe(rows, hide_index=True, width="stretch")
        st.progress(min(total / limit_cents, 1.0))
        st.caption(
            f"{format_mad(total)} simulés sur un plafond de {format_mad(limit_cents)} · "
            "aucune opération réelle."
        )

with tab_before:
    section_title("Ce que la carte apportera", "Des avantages liés à vos budgets, pas un crédit.")
    benefit_columns = st.columns(2)
    for index, benefit in enumerate(card.CARD_BENEFITS):
        with benefit_columns[index % 2]:
            st.markdown(f"- {benefit}")

    section_title("Comment ça marchera", "Un parcours en quatre étapes, encore à construire.")
    for index, step in enumerate(card.CARD_STEPS, start=1):
        st.markdown(f"**{index}.** {step}")

    section_title("À valider avant toute émission", "Points juridiques et partenaires.")
    for item in card.CARD_REQUIREMENTS:
        st.markdown(f"- {item}")

    st.markdown(
        '<div class="fl-legal-note"><strong>Important.</strong> Floussi n\'est ni une banque ni un '
        "établissement de paiement. L'émission d'une carte réelle suppose un partenariat agréé, "
        "une information précontractuelle et le consentement explicite du client. Aucune offre "
        "de carte n'est active dans cette version.</div>",
        unsafe_allow_html=True,
    )
    st.page_link("pages/legal.py", label="Consulter les mentions légales", icon=":material/gavel:")
