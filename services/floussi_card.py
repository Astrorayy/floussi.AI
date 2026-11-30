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
