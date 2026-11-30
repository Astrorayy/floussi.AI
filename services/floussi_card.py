"""Données de la maquette Floussi Card.

Aucune carte réelle n'est émise, aucun paiement n'est possible et aucune donnée
bancaire (numéro complet, CVV, PIN, IBAN) n'est demandée ni stockée. Les designs,
plafonds et opérations ci-dessous sont fictifs et servent uniquement à montrer
le parcours envisagé.
"""

from __future__ import annotations

from datetime import date, timedelta

CARD_DISCLAIMER = (
    "Maquette : aucune carte réelle n'est émise, aucun paiement n'est possible et "
    "aucune donnée bancaire n'est collectée."
)

CARD_STATUS = (
    "Bientôt disponible — aucun partenariat avec un établissement de paiement agréé "
    "n'est encore actif."
)

CARD_STATUS_ACTIVE = "active"
CARD_STATUS_FROZEN = "frozen"
CARD_STATUSES = (CARD_STATUS_ACTIVE, CARD_STATUS_FROZEN)
CARD_STATUS_LABELS = {
    CARD_STATUS_ACTIVE: "Active (démonstration)",
    CARD_STATUS_FROZEN: "Gelée temporairement",
}

# Cinq designs originaux, sans reproduction d'une carte existante.
CARD_DESIGNS = (
    {
        "key": "petrol",
        "label": "Pétrole classique",
        "description": "Le vert pétrole de la marque, sobre et institutionnel.",
        "css_class": "design-petrol",
    },
    {
        "key": "sage",
        "label": "Sauge minimaliste",
        "description": "Un fond sauge clair, lisible et discret.",
        "css_class": "design-sage",
    },
    {
        "key": "ivory",
        "label": "Ivoire premium",
        "description": "Ivoire chaud et liseré or, pour une impression haut de gamme.",
        "css_class": "design-ivory",
    },
    {
        "key": "terracotta",
        "label": "Terracotta",
        "description": "Une teinte humaine et chaleureuse, inspirée de l'artisanat marocain.",
        "css_class": "design-terracotta",
    },
    {
        "key": "special",
        "label": "Édition spéciale Floussi",
        "description": "Charbon vert et or doux, réservée aux offres partenaires à venir.",
        "css_class": "design-special",
    },
)
DESIGN_KEYS = tuple(design["key"] for design in CARD_DESIGNS)
DEFAULT_DESIGN = DESIGN_KEYS[0]

CARD_LIMITS_CENTS = (100_000, 200_000, 500_000, 1_000_000)
DEFAULT_LIMIT_CENTS = 500_000

MOCK_CARD = {
    "holder": "TITULAIRE DÉMO",
    "number_masked": "•••• •••• •••• 4242",
    "expiry": "12/29",
    "network": "Floussi",
    "design": DEFAULT_DESIGN,
    "limit_cents": DEFAULT_LIMIT_CENTS,
    "status": CARD_STATUS_ACTIVE,
    "is_mock": True,
}

# Opérations fictives, relatives à la date du jour. Aucune donnée réelle.
MOCK_CARD_TRANSACTIONS = (
    {"days_ago": 2, "label": "Librairie universitaire", "category": "Éducation", "amount_cents": 12_000},
    {"days_ago": 4, "label": "Abonnement transport", "category": "Transport", "amount_cents": 25_000},
    {"days_ago": 7, "label": "Café et déjeuner", "category": "Alimentation", "amount_cents": 8_500},
    {"days_ago": 9, "label": "Boutique en ligne", "category": "Shopping", "amount_cents": 34_000},
    {"days_ago": 12, "label": "Pharmacie", "category": "Santé", "amount_cents": 6_500},
)

CARD_BENEFITS = (
    "Alertes de budget avant le dépassement, pas après.",
    "Prévision du solde restant jusqu'à la prochaine rentrée d'argent.",
    "Catégorisation automatique des dépenses de la carte.",
    "Plafond mensuel et blocage temporaire depuis l'application (maquette).",
)

CARD_STEPS = (
    "Vous gardez le contrôle : la carte est reliée à vos budgets, pas à un crédit.",
    "Chaque dépense est catégorisée et rapprochée de vos opérations.",
    "Les notifications et le plafond sont configurables depuis Floussi.",
    "L'émission réelle dépendra d'un partenaire agréé et de votre consentement.",
)

CARD_REQUIREMENTS = (
    "Partenariat avec un établissement de paiement ou une banque agréée au Maroc.",
    "Information précontractuelle, tarifs et conditions générales validés par un juriste.",
    "Parcours de vérification d'identité (KYC) et de consentement explicite.",
    "Politique de conservation des données bancaires et de gestion des incidents.",
    "Conformité PCI DSS et exigences de sécurité du prestataire de paiement.",
)


def card_design(key: str | None) -> dict:
    """Design demandé, ou design par défaut si la clé est inconnue."""
    for design in CARD_DESIGNS:
        if design["key"] == key:
            return design
    return CARD_DESIGNS[0]


def masked_number(card: dict | None = None) -> str:
    """Numéro masqué de la maquette. Ne contient jamais un numéro complet."""
    return (card or MOCK_CARD)["number_masked"]


def normalize_holder(value: str | None) -> str:
    """Nom affiché sur la carte : majuscules, 24 caractères, valeur de repli."""
    cleaned = " ".join((value or "").split()).upper()[:24]
    return cleaned or MOCK_CARD["holder"]


def normalize_limit(cents: int | None) -> int:
    """Plafond autorisé parmi les valeurs de démonstration."""
    return cents if cents in CARD_LIMITS_CENTS else DEFAULT_LIMIT_CENTS


def normalize_status(status: str | None) -> str:
    return status if status in CARD_STATUSES else CARD_STATUS_ACTIVE


def status_label(status: str | None) -> str:
    return CARD_STATUS_LABELS[normalize_status(status)]


def mock_transactions(today: date | None = None) -> list[dict]:
    """Historique fictif, daté relativement à aujourd'hui."""
    reference = today or date.today()
    return [
        {**item, "on": reference - timedelta(days=item["days_ago"])}
        for item in MOCK_CARD_TRANSACTIONS
    ]


# --- Carte interne Floussi (e-wallet) --------------------------------------
#
# La Floussi Card n'est pas une carte bancaire : c'est une carte interne à
# l'application. Elle porte un matricule, un titulaire et une validité. Le solde
# est rechargé par PayPal (simulation) et dépensé dans la boutique interne
# (simulation). Aucun PAN, CVV, PIN ou IBAN n'est demandé ni stocké.

WALLET_DISCLAIMER = (
    "Carte interne Floussi, pas une carte bancaire. La recharge PayPal et les achats "
    "de la boutique sont des simulations : aucun paiement réel n'est effectué et "
    "aucune donnée bancaire n'est collectée."
)

INTERNAL_CARD_LABEL = "Carte interne"
CARD_VALIDITY_YEARS = 5
MONTHLY_FEE_CENTS = 500  # 5 MAD par mois
ISSUANCE_FEE_CENTS = 0  # première émission offerte
WALLET_MIN_TOPUP_CENTS = 1_000
WALLET_MAX_TOPUP_CENTS = 1_000_000
MATRICULE_PREFIX = "FLS"

# Catalogue fictif de la boutique interne. Les prix sont en centimes.
SHOP_PRODUCTS = (
    {
        "id": "courses",
        "label": "Panier de courses",
        "price_cents": 15_000,
        "category": "Alimentation",
        "description": "Un panier de courses hebdomadaire (démonstration).",
    },
    {
        "id": "cafe",
        "label": "Café et déjeuner",
        "price_cents": 4_500,
        "category": "Alimentation",
        "description": "Une pause café et un déjeuner (démonstration).",
    },
    {
        "id": "livre",
        "label": "Livre ou manuel",
        "price_cents": 12_000,
        "category": "Études",
        "description": "Un ouvrage utile pour les études ou le travail.",
    },
    {
        "id": "transport",
        "label": "Abonnement transport",
        "price_cents": 25_000,
        "category": "Transport",
        "description": "Un abonnement de transport mensuel (démonstration).",
    },
    {
        "id": "streaming",
        "label": "Abonnement streaming",
        "price_cents": 6_000,
        "category": "Loisirs",
        "description": "Un mois de divertissement (démonstration).",
    },
    {
        "id": "pharmacie",
        "label": "Pharmacie",
        "price_cents": 8_000,
        "category": "Santé",
        "description": "Produits de première nécessité (démonstration).",
    },
)

WALLET_TRANSACTION_LABELS = {
    "topup": "Recharge",
    "purchase": "Achat",
    "fee": "Frais",
}


def build_matricule(user_id: int, issued_on: date) -> str:
    """Matricule interne stable, par exemple « FLS-2026-000123 »."""
    return f"{MATRICULE_PREFIX}-{issued_on.year}-{int(user_id):06d}"


def add_years(value: date, years: int) -> date:
    """Ajoute des années en gérant le 29 février."""
    try:
        return value.replace(year=value.year + years)
    except ValueError:
        return value.replace(year=value.year + years, day=28)


def split_name(name: str | None) -> tuple[str, str]:
    """Sépare un nom complet en prénom et nom. Valeurs de repli neutres."""
    parts = [part for part in (name or "").strip().split() if part]
    if not parts:
        return "Titulaire", "Floussi"
    if len(parts) == 1:
        return parts[0], "Floussi"
    return parts[0], " ".join(parts[1:])


def normalize_person_name(value: str | None, fallback: str = "") -> str:
    """Nettoie un prénom ou un nom : espaces, longueur et caractères de contrôle."""
    cleaned = " ".join((value or "").split())
    cleaned = "".join(char for char in cleaned if char.isprintable())
    return cleaned[:40].strip() or fallback


def validate_person_name(value: str | None, label: str) -> str:
    """Valide un prénom ou un nom affiché sur la carte."""
    cleaned = normalize_person_name(value)
    if len(cleaned) < 2:
        raise ValueError(f"Indiquez un {label} d'au moins 2 caractères.")
    if not any(char.isalpha() for char in cleaned):
        raise ValueError(f"Le {label} doit contenir des lettres.")
    return cleaned


def first_day_of_next_month(value: date) -> date:
    if value.month == 12:
        return date(value.year + 1, 1, 1)
    return date(value.year, value.month + 1, 1)


def _month_index(value: date) -> int:
    return value.year * 12 + value.month


def fee_months_due(
    issued_on: date, last_fee_charged_on: date | None, today: date
) -> int:
    """Nombre de mois de frais de tenue impayés.

    Le mois d'émission est offert. Les frais commencent le premier jour du mois
    suivant. Un paiement enregistré pour un mois donné ne le rend pas à nouveau dû.
    """
    start = first_day_of_next_month(issued_on)
    if today < start:
        return 0
    due = _month_index(today) - _month_index(start) + 1
    if last_fee_charged_on:
        charged = _month_index(last_fee_charged_on) - _month_index(start) + 1
        due -= max(0, charged)
    return max(0, due)


def due_fee_cents(
    issued_on: date,
    monthly_fee_cents: int,
    last_fee_charged_on: date | None,
    today: date,
) -> int:
    return fee_months_due(issued_on, last_fee_charged_on, today) * max(0, int(monthly_fee_cents))


def next_fee_date(
    issued_on: date, last_fee_charged_on: date | None, today: date
) -> date:
    """Prochaine échéance affichée (premier jour du mois concerné)."""
    if last_fee_charged_on:
        return first_day_of_next_month(last_fee_charged_on)
    return first_day_of_next_month(issued_on)


def fee_summary(card, today: date) -> dict:
    """Résumé des frais d'une carte interne, sans écriture en base."""
    months = fee_months_due(card.issued_on, card.last_fee_charged_on, today)
    return {
        "months_due": months,
        "amount_due_cents": months * max(0, card.monthly_fee_cents),
        "monthly_fee_cents": card.monthly_fee_cents,
        "issuance_fee_cents": ISSUANCE_FEE_CENTS,
        "next_date": next_fee_date(card.issued_on, card.last_fee_charged_on, today),
        "last_charged_on": card.last_fee_charged_on,
        "expires_on": card.expires_on,
        "validity_years": CARD_VALIDITY_YEARS,
    }


def wallet_transaction_label(kind: str) -> str:
    return WALLET_TRANSACTION_LABELS.get(kind, kind)


def wallet_status_label(status: str | None) -> str:
    return {
        "active": "Active",
        "frozen": "Gelée temporairement",
    }.get((status or "").lower(), "Active")


def shop_product(product_id: str) -> dict | None:
    for product in SHOP_PRODUCTS:
        if product["id"] == product_id:
            return product
    return None
