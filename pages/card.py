"""Floussi Card : carte interne (e-wallet), recharge PayPal simulée et boutique.

Ce n'est **pas une carte bancaire** : aucun numéro complet, CVV, PIN ou IBAN
n'est demandé ni stocké. Le solde est un solde interne à l'application. Les
recharges PayPal et les achats de la boutique sont des simulations clairement
signalées. La première émission est offerte ; des frais de tenue simulés de
5 MAD par mois s'appliquent ensuite.
"""

from __future__ import annotations

from datetime import date
from html import escape

import streamlit as st

from components.mascot import mascot_svg
from components.session import require_user
from components.widgets import demo_notice, empty_state, page_header, section_title
from database import repositories as repo
from services import floussi_card as card
from services import plans
from services.categories import expense_categories
from services.formatting import format_date
from services.money import MoneyError, format_mad, parse_amount, require_positive

user = require_user()
today = date.today()
can_customize = plans.can_access(user, plans.FEATURE_FLOUSSI_CARD)

SECTIONS = ("Détails", "Recharger", "Boutique", "Frais", "Historique")
CATEGORY_ICONS = {
    "Alimentation": "🛒",
    "Transport": "🚌",
    "Études": "📚",
    "Éducation": "🎓",
    "Loisirs": "🎬",
    "Santé": "💊",
    "Shopping": "🛍️",
    "Logement": "🏠",
    "Abonnements": "📱",
}


def _relative_day(day: date) -> str:
    delta = (today - day).days
    if delta <= 0:
        return "Aujourd'hui"
    if delta == 1:
        return "Hier"
    if delta < 7:
        return f"Il y a {delta} jours"
    return format_date(day)


def _transaction_icon(item) -> str:
    if item.kind == "topup":
        return "➕"
    if item.kind == "fee":
        return "🧾"
    return CATEGORY_ICONS.get(item.category, "💳")


wallet_card = repo.get_wallet_card(user.id)
if wallet_card is None:
    page_header(
        "Floussi Card",
        "Votre carte interne Floussi : rechargez, payez dans la boutique et suivez votre solde. "
        "Ce n'est pas une carte bancaire.",
    )
    if user.is_demo:
        demo_notice()
    st.markdown(
        f'<div class="fl-legal-note"><strong>Important.</strong> {escape(card.WALLET_DISCLAIMER)}</div>',
        unsafe_allow_html=True,
    )
    section_title(
        "Créer ma carte interne",
        "Première émission offerte · validité 5 ans · frais de tenue 5 MAD/mois ensuite.",
    )
    left, right = st.columns([2, 3])
    with left:
        st.markdown(
            f'<div class="fl-card-stage">{mascot_svg(180, expression="encouraging", decorative=True)}</div>',
            unsafe_allow_html=True,
        )
        st.caption("Flo, votre mascotte, vous accompagne aussi sur la carte.")
    with right:
        default_first, default_last = card.split_name(user.name)
        st.markdown(
            "La carte interne Floussi vous permet de **recharger un solde** (PayPal simulé) "
            "et de **payer vos achats** dans la boutique interne. Chaque compte reçoit un "
            "**matricule unique** avec votre prénom et votre nom. Aucune donnée bancaire n'est demandée."
        )
        with st.form("create_wallet_card"):
            first = st.text_input("Prénom du titulaire", value=default_first, max_chars=40)
            last = st.text_input("Nom du titulaire", value=default_last, max_chars=40)
            st.markdown(
                f"- **Matricule** : généré automatiquement et unique à votre compte.\n"
                f"- **Validité** : {card.CARD_VALIDITY_YEARS} ans à partir de la date d'émission.\n"
                f"- **Frais** : émission offerte la première fois, puis "
                f"{format_mad(card.MONTHLY_FEE_CENTS)} par mois (simulation)."
            )
            submitted = st.form_submit_button("Créer ma carte Floussi", type="primary")
        if submitted:
            try:
                first_name = card.validate_person_name(first, "prénom")
                last_name = card.validate_person_name(last, "nom")
            except ValueError as exc:
                st.error(str(exc))
            else:
                repo.ensure_wallet(user.id)
                repo.create_wallet_card(
                    user.id,
                    card.build_matricule(user.id, today),
                    first_name,
                    last_name,
                    today,
                    card.add_years(today, card.CARD_VALIDITY_YEARS),
                    card.MONTHLY_FEE_CENTS,
                )
                st.toast("Carte créée. La première émission est offerte.", icon=":material/credit_card:")
                st.rerun()
    st.page_link("pages/legal.py", label="Consulter les mentions légales", icon=":material/gavel:")
    st.stop()

wallet = repo.get_wallet(user.id) or repo.ensure_wallet(user.id)
balance = wallet.balance_cents
design = card.card_design(wallet_card.design)
fees = card.fee_summary(wallet_card, today)
holder = f"{wallet_card.first_name} {wallet_card.last_name}".strip().upper()
is_frozen = wallet_card.status == card.CARD_STATUS_FROZEN
is_expired = today > wallet_card.expires_on
mood = "serious" if (is_frozen or is_expired or balance == 0) else "happy"

st.markdown(
    f'<div class="fl-card-hero"><div>'
    '<span class="fl-dash-eyebrow">Portefeuille</span>'
    "<h1>Floussi Card</h1>"
    "<p>Votre carte interne, vos recharges et vos achats en un coup d'œil.</p>"
    "</div>"
    f'<div class="fl-card-hero-avatar">{mascot_svg(42, expression=mood, decorative=True)}</div>'
    "</div>",
    unsafe_allow_html=True,
)
if user.is_demo:
    demo_notice()
st.markdown(
    f'<div class="fl-legal-note"><strong>Important.</strong> {escape(card.WALLET_DISCLAIMER)}</div>',
    unsafe_allow_html=True,
)


def render_card_visual() -> None:
    last_digits = wallet_card.matricule[-4:]
    palm = (
        '<svg class="fl-card-palm" viewBox="0 0 260 260" aria-hidden="true">'
        '<circle cx="158" cy="118" r="96" fill="currentColor" opacity=".55"/>'
        '<g fill="currentColor">'
        '<path d="M122 258c3-42 9-80 17-116l13 3c-9 36-15 74-17 113z"/>'
        '<path d="M146 146c-24-16-48-20-70-13 20-16 48-11 72 7z"/>'
        '<path d="M148 132c-9-26-9-50 2-70 0 24 4 45 11 65z"/>'
        '<path d="M152 132c15-22 35-35 57-37-18 13-33 28-44 46z"/>'
        '<path d="M150 146c24-7 46-2 63 11-22-7-44-7-63 0z"/>'
        '<path d="M143 152c-20 4-37 16-48 33 17-11 35-17 52-19z"/>'
        "</g></svg>"
    )
    st.markdown(
        f'<div class="fl-card-stage"><div class="fl-card-visual {design["css_class"]}">'
        f"{palm}"
        f'<div class="fl-card-balance"><span>Solde</span><strong>{format_mad(balance)}</strong></div>'
        '<div class="fl-card-tier">Personnelle</div>'
        '<div class="fl-card-footer">'
        f'<div class="fl-card-holder"><small>Titulaire</small><span>{escape(holder)}</span>'
        f'<div class="fl-card-number">•••• •••• {escape(last_digits)}</div></div>'
        '<div class="fl-card-corner"><div class="fl-card-chip"></div>'
        '<div class="fl-card-logo">Floussi<span>.</span>Card</div></div>'
        "</div>"
        "</div></div>",
        unsafe_allow_html=True,
    )


def render_status_line() -> None:
    state_label = (
        "Carte gelée · achats bloqués"
        if is_frozen
        else "Carte expirée"
        if is_expired
        else "Carte active · achats autorisés"
    )
    dot = "frozen" if (is_frozen or is_expired) else ""
    st.markdown(
        f'<div class="fl-card-status-line"><span class="fl-card-status-dot {dot}"></span>'
        f"{escape(state_label)} · <strong>{escape(wallet_card.matricule)}</strong></div>",
        unsafe_allow_html=True,
    )


def go_to_section(target: str) -> None:
    st.session_state["card_section"] = target


def toggle_freeze() -> None:
    wanted = card.CARD_STATUS_ACTIVE if is_frozen else card.CARD_STATUS_FROZEN
    repo.set_wallet_card_status(user.id, wanted)


def render_actions() -> None:
    actions = (
        ("topup", "add_card", "Recharger", "Recharger"),
        ("details", "credit_card", "Détails", "Détails"),
        (
            "freeze",
            "lock_open" if is_frozen else "lock",
            "Débloquer" if is_frozen else "Geler",
            None,
        ),
        ("more", "more_horiz", "Plus", "Boutique"),
    )
    columns = st.columns(4)
    for column, (slug, icon, label, target) in zip(columns, actions):
        with column:
            if target is None:
                st.button(
                    " ",
                    key=f"card_action_{slug}",
                    icon=f":material/{icon}:",
                    help=label,
                    on_click=toggle_freeze,
                )
            else:
                st.button(
                    " ",
                    key=f"card_action_{slug}",
                    icon=f":material/{icon}:",
                    help=label,
                    on_click=go_to_section,
                    args=(target,),
                )
            st.markdown(
                f'<div class="fl-card-action-label">{escape(label)}</div>',
                unsafe_allow_html=True,
            )


def render_recent_transactions() -> None:
    transactions = repo.list_wallet_transactions(user.id, limit=5)
    st.markdown('<div class="fl-card-tx-card"><div class="fl-card-tx-title">Transactions</div>', unsafe_allow_html=True)
    if not transactions:
        st.markdown(
            '<div class="fl-card-tx"><div class="fl-card-tx-main">'
            '<div class="fl-card-tx-label">Aucun mouvement</div>'
            '<div class="fl-card-tx-date">Rechargez votre carte pour commencer.</div>'
            "</div></div>",
            unsafe_allow_html=True,
        )
    else:
        rows = []
        for item in transactions:
            sign = "+" if item.kind == "topup" else "−"
            tone = "in" if item.kind == "topup" else ""
            rows.append(
                f'<div class="fl-card-tx">'
                f'<div class="fl-card-tx-icon">{_transaction_icon(item)}</div>'
                f'<div class="fl-card-tx-main">'
                f'<div class="fl-card-tx-label">{escape(item.label)}</div>'
                f'<div class="fl-card-tx-date">{escape(_relative_day(item.occurred_on))}</div>'
                f"</div>"
                f'<div class="fl-card-tx-amount {tone}">{sign}{format_mad(item.amount_cents)}</div>'
                f"</div>"
            )
        st.markdown("".join(rows), unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)


st.session_state.setdefault("card_section", "Détails")
with st.container(key="card-app"):
    section = st.segmented_control(
        "Section de la carte",
        SECTIONS,
        key="card_section",
        label_visibility="collapsed",
    )
    if section is None:
        st.session_state["card_section"] = "Détails"
        st.rerun()
    render_card_visual()
    render_status_line()
    render_actions()
    render_recent_transactions()

if is_expired:
    st.error(f"Carte expirée le {format_date(wallet_card.expires_on)}.")
elif is_frozen:
    st.info("Carte gelée : aucun achat ne peut être effectué. La recharge reste possible.")

if section == "Détails":
    section_title(
        "Titulaire et personnalisation",
        "Le matricule ne change pas ; le titulaire peut être corrigé.",
    )
    info_left, info_right = st.columns(2)
    with info_left:
        with st.form("wallet_holder_form"):
            first = st.text_input("Prénom", value=wallet_card.first_name, max_chars=40)
            last = st.text_input("Nom", value=wallet_card.last_name, max_chars=40)
            if st.form_submit_button("Mettre à jour le titulaire"):
                try:
                    first_name = card.validate_person_name(first, "prénom")
                    last_name = card.validate_person_name(last, "nom")
                except ValueError as exc:
                    st.error(str(exc))
                else:
                    repo.update_wallet_card_holder(user.id, first_name, last_name)
                    st.toast("Titulaire mis à jour.", icon=":material/check_circle:")
                    st.rerun()
    with info_right:
        if can_customize:
            design_key = st.selectbox(
                "Design de la carte",
                card.DESIGN_KEYS,
                index=card.DESIGN_KEYS.index(wallet_card.design)
                if wallet_card.design in card.DESIGN_KEYS
                else 0,
                format_func=lambda key: card.card_design(key)["label"],
                key="wallet_design",
            )
            if design_key != wallet_card.design:
                repo.update_wallet_card_design(user.id, design_key)
                st.rerun()
            st.caption(card.card_design(design_key)["description"])
        else:
            st.markdown(f"**Design : {design['label']}**")
            st.caption("La personnalisation du design est incluse dans Premium.")
            st.page_link("pages/plans.py", label="Découvrir Premium", icon=":material/workspace_premium:")

    st.markdown(
        f"- **Émise le** : {format_date(wallet_card.issued_on)}\n"
        f"- **Valable jusqu'au** : {format_date(wallet_card.expires_on)} "
        f"({card.CARD_VALIDITY_YEARS} ans)\n"
        f"- **Frais de tenue** : {format_mad(wallet_card.monthly_fee_cents)} par mois après le premier mois offert\n"
        f"- **Prochaine échéance** : {format_date(fees['next_date'])}"
    )

elif section == "Recharger":
    section_title("Recharger via PayPal", "Simulation : aucun paiement réel n'est effectué.")
    st.info(
        "La connexion PayPal sera ajoutée avec un partenaire agréé. Dans ce prototype, la recharge "
        "crédite simplement votre solde interne. Aucun identifiant PayPal ni donnée bancaire n'est demandé."
    )
    st.markdown(
        f'<div class="fl-wallet-label">Solde actuel</div>'
        f'<div class="fl-wallet-amount">{format_mad(balance)}</div>',
        unsafe_allow_html=True,
    )
    presets = st.columns(4)
    for column, amount_mad in zip(presets, (50, 100, 200, 500)):
        if column.button(f"+ {amount_mad} MAD", key=f"topup_{amount_mad}", width="stretch"):
            repo.topup_wallet(
                user.id,
                amount_mad * 100,
                f"Recharge PayPal simulée ({amount_mad} MAD)",
                today,
            )
            st.toast(f"Recharge simulée de {amount_mad} MAD.", icon=":material/add_card:")
            st.rerun()

    with st.form("wallet_topup_form"):
        amount_text = st.text_input("Montant personnalisé (MAD)", placeholder="100")
        if st.form_submit_button("Recharger via PayPal (simulation)", type="primary"):
            try:
                amount_cents = require_positive(parse_amount(amount_text))
                if amount_cents < card.WALLET_MIN_TOPUP_CENTS:
                    raise MoneyError(
                        f"Le montant minimum est de {format_mad(card.WALLET_MIN_TOPUP_CENTS)}."
                    )
                if amount_cents > card.WALLET_MAX_TOPUP_CENTS:
                    raise MoneyError(
                        f"Le montant maximum est de {format_mad(card.WALLET_MAX_TOPUP_CENTS)}."
                    )
            except (MoneyError, ValueError) as exc:
                st.error(str(exc))
            else:
                repo.topup_wallet(
                    user.id,
                    amount_cents,
                    "Recharge PayPal simulée",
                    today,
                )
                st.toast(f"Recharge simulée de {format_mad(amount_cents)}.", icon=":material/add_card:")
                st.rerun()

elif section == "Boutique":
    section_title(
        "Boutique Floussi",
        "Produits fictifs : les achats débitent votre solde interne, pas un compte bancaire.",
    )
    if is_frozen:
        st.warning("La carte est gelée : les achats sont bloqués. Débloquez-la depuis « Détails ».")
    elif is_expired:
        st.error("La carte est expirée. Contactez le support pour un renouvellement.")
    else:
        product_columns = st.columns(3)
        for index, product in enumerate(card.SHOP_PRODUCTS):
            with product_columns[index % 3]:
                with st.container(border=True):
                    st.markdown(f"**{escape(product['label'])}**")
                    st.caption(product["description"])
                    st.markdown(
                        f'<div class="fl-product-price">{format_mad(product["price_cents"])}</div>',
                        unsafe_allow_html=True,
                    )
                    if st.button(
                        "Acheter",
                        key=f"shop_{product['id']}",
                        width="stretch",
                        disabled=is_frozen or is_expired,
                    ):
                        if repo.spend_wallet(
                            user.id,
                            product["price_cents"],
                            f"{product['label']} (boutique Floussi)",
                            product["category"],
                            today,
                        ):
                            st.toast(
                                f"Achat simulé : {product['label']}.",
                                icon=":material/shopping_bag:",
                            )
                            st.rerun()
                        else:
                            st.error("Solde insuffisant. Rechargez votre carte dans « Recharger ».")

        section_title("Achat personnalisé", "Pour un achat qui n'est pas dans le catalogue.")
        with st.form("wallet_custom_purchase"):
            label = st.text_input("Libellé de l'achat", max_chars=120)
            amount_text = st.text_input("Montant (MAD)", placeholder="80")
            category = st.selectbox("Catégorie", expense_categories(user.profile))
            if st.form_submit_button("Payer avec ma carte Floussi", type="primary"):
                try:
                    amount_cents = require_positive(parse_amount(amount_text))
                except MoneyError as exc:
                    st.error(str(exc))
                else:
                    if not label.strip():
                        st.error("Indiquez un libellé pour l'achat.")
                    elif repo.spend_wallet(user.id, amount_cents, label.strip()[:120], category, today):
                        st.toast(f"Achat simulé de {format_mad(amount_cents)}.", icon=":material/shopping_bag:")
                        st.rerun()
                    else:
                        st.error("Solde insuffisant. Rechargez votre carte dans « Recharger ».")

elif section == "Frais":
    section_title("Frais et validité", "Première émission offerte, puis 5 MAD par mois (simulation).")
    fee_top = st.columns(2)
    fee_top[0].metric("Émission", "Offerte" if card.ISSUANCE_FEE_CENTS == 0 else format_mad(card.ISSUANCE_FEE_CENTS))
    fee_top[1].metric("Frais mensuels", format_mad(wallet_card.monthly_fee_cents))
    fee_bottom = st.columns(2)
    fee_bottom[0].metric("Validité", f"{card.CARD_VALIDITY_YEARS} ans")
    fee_bottom[1].metric("Prochaine échéance", format_date(fees["next_date"]))
    st.markdown(
        f"- **Émise le** : {format_date(wallet_card.issued_on)}\n"
        f"- **Expire le** : {format_date(wallet_card.expires_on)}\n"
        f"- **Dernière échéance payée** : "
        f"{format_date(fees['last_charged_on']) if fees['last_charged_on'] else 'aucune'}\n"
        f"- **Mois en attente** : {fees['months_due']}\n"
        f"- **Montant dû** : {format_mad(fees['amount_due_cents'])}"
    )
    if fees["amount_due_cents"] > 0:
        st.warning(
            f"{fees['months_due']} mois de frais de tenue en attente, soit "
            f"{format_mad(fees['amount_due_cents'])}. Le paiement est simulé et débité du solde interne."
        )
        if st.button("Régler les frais dus (simulation)", type="primary"):
            if repo.pay_wallet_fees(
                user.id,
                fees["amount_due_cents"],
                f"Frais de tenue ({fees['months_due']} mois, simulation)",
                today,
                today.replace(day=1),
            ):
                st.toast("Frais de tenue réglés (simulation).", icon=":material/receipt_long:")
                st.rerun()
            else:
                st.error(
                    "Solde interne insuffisant pour régler les frais. Rechargez d'abord votre carte."
                )
    else:
        st.success("Aucun frais de tenue en attente.")
    st.caption(
        "Le mois d'émission est offert. Les frais sont simulés : aucun prélèvement bancaire réel "
        "n'est effectué. Ils sont débités de votre solde interne."
    )

else:
    section_title("Historique du solde interne", "Recharges, achats et frais de la carte Floussi.")
    transactions = repo.list_wallet_transactions(user.id)
    if not transactions:
        empty_state("Aucun mouvement", "Rechargez votre carte pour commencer.")
    else:
        rows = []
        for item in transactions:
            sign = "+" if item.kind == "topup" else "−"
            rows.append(
                {
                    "Date": format_date(item.occurred_on),
                    "Type": card.wallet_transaction_label(item.kind),
                    "Libellé": item.label,
                    "Catégorie": item.category or "—",
                    "Montant": f"{sign}{format_mad(item.amount_cents)}",
                }
            )
        st.dataframe(rows, hide_index=True, width="stretch")
        st.caption(
            f"Solde actuel : {format_mad(balance)} · Ces mouvements concernent uniquement la carte "
            "interne et n'apparaissent pas dans vos transactions budgétaires."
        )

st.markdown(
    '<div class="fl-legal-note"><strong>Limites du prototype.</strong> La Floussi Card est une '
    "carte interne, pas une carte bancaire. Aucun numéro complet, CVV, PIN ou IBAN n'est demandé "
    "ni stocké. Les recharges PayPal, les achats et les frais sont simulés. Une carte de paiement "
    "réelle supposerait un partenariat avec un établissement agréé et une vérification d'identité.</div>",
    unsafe_allow_html=True,
)
st.page_link("pages/legal.py", label="Consulter les mentions légales", icon=":material/gavel:")
