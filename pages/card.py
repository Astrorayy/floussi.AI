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

wallet_card = repo.get_wallet_card(user.id)
if wallet_card is None:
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


def render_card_visual() -> None:
    st.markdown(
        f'<div class="fl-card-stage"><div class="fl-card-visual {design["css_class"]}">'
        f'<div class="fl-card-top"><div class="fl-card-brand">Floussi<span>.</span>Card</div>'
        f'<span class="fl-card-internal-badge">Carte interne</span></div>'
        f'<div class="fl-card-matricule">{escape(wallet_card.matricule)}</div>'
        f'<div class="fl-card-bottom">'
        f"<div><small>Titulaire</small>{escape(holder)}</div>"
        f"<div><small>Valable jusqu'au</small>{format_date(wallet_card.expires_on)}</div>"
        f"<div><small>Solde</small>{format_mad(balance)}</div>"
        f"</div></div></div>",
        unsafe_allow_html=True,
    )


def toggle_freeze() -> None:
    wanted = card.CARD_STATUS_FROZEN if st.session_state.get("card_frozen_toggle") else card.CARD_STATUS_ACTIVE
    repo.set_wallet_card_status(user.id, wanted)


def wallet_action_allowed() -> bool:
    if is_frozen:
        st.warning("La carte est gelée : les achats sont bloqués. Réactivez-la depuis l'onglet « Ma carte ».")
        return False
    if is_expired:
        st.error("La carte est expirée. La validité est de 5 ans ; contactez le support pour un renouvellement.")
        return False
    return True


top_left, top_right = st.columns([3, 2])
with top_left:
    render_card_visual()
with top_right:
    st.markdown(
        f'<div class="fl-wallet-hero">'
        f'<div><div class="fl-wallet-label">Solde disponible</div>'
        f'<div class="fl-wallet-amount">{format_mad(balance)}</div></div>'
        f'<div class="fl-wallet-meta">Matricule<br><strong>{escape(wallet_card.matricule)}</strong><br>'
        f"Statut : {escape(card.wallet_status_label(wallet_card.status))}</div>"
        f"</div>",
        unsafe_allow_html=True,
    )
    st.markdown(mascot_svg(58, expression=mood, decorative=True), unsafe_allow_html=True)
    st.toggle(
        "Geler la carte",
        value=is_frozen,
        key="card_frozen_toggle",
        on_change=toggle_freeze,
        help="Le gel bloque les achats dans la boutique interne. La recharge reste possible.",
    )
    if is_expired:
        st.error(f"Carte expirée le {format_date(wallet_card.expires_on)}.")
    elif is_frozen:
        st.info("Carte gelée : aucun achat ne peut être effectué.")
    else:
        st.success("Carte active. Vous pouvez recharger et payer dans la boutique.")

tab_card, tab_topup, tab_shop, tab_fees, tab_history = st.tabs(
    ["Ma carte", "Recharger", "Boutique", "Frais & validité", "Historique"]
)

with tab_card:
    section_title("Titulaire et personnalisation", "Le matricule ne change pas ; le titulaire peut être corrigé.")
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

with tab_topup:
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

with tab_shop:
    section_title(
        "Boutique Floussi",
        "Produits fictifs : les achats débitent votre solde interne, pas un compte bancaire.",
    )
    if wallet_action_allowed():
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
                            st.error("Solde insuffisant. Rechargez votre carte dans l'onglet « Recharger ».")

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
                        st.error("Solde insuffisant. Rechargez votre carte dans l'onglet « Recharger ».")

with tab_fees:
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

with tab_history:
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
