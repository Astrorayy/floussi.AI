"""Offres Free et Premium, et droits d'accès aux fonctions.

Aucun paiement n'est traité par l'application : ce module décrit uniquement les
droits. Les comptes de démonstration bénéficient de l'offre Premium pour que
toutes les fonctions restent explorables, sans modifier leur offre stockée.

Philosophie : les outils essentiels restent gratuits. L'assistant IA est
accessible aux comptes Free dans la limite d'un quota mensuel raisonnable ;
les analyses avancées et les fonctions de confort sont réservées à Premium.
"""

from __future__ import annotations

from services.models import User

FREE = "free"
PREMIUM = "premium"
PLANS = (FREE, PREMIUM)
PLAN_LABELS = {FREE: "Free", PREMIUM: "Premium"}

# --- Fonctions et droits ---------------------------------------------------
FEATURE_BASE = "base"
FEATURE_EXTENDED_FORECAST = "extended_forecast"
FEATURE_SIMULATOR = "simulator"
FEATURE_AI_ASSISTANT = "ai_assistant"
FEATURE_AI_ADVANCED = "ai_advanced"
FEATURE_FLOUSSI_CARD = "floussi_card"

FEATURE_MIN_PLAN = {
    FEATURE_BASE: FREE,
    FEATURE_EXTENDED_FORECAST: PREMIUM,
    FEATURE_SIMULATOR: PREMIUM,
    # L'assistant de base est inclus dans Free, avec un quota mensuel.
    FEATURE_AI_ASSISTANT: FREE,
    FEATURE_AI_ADVANCED: PREMIUM,
    FEATURE_FLOUSSI_CARD: PREMIUM,
}

FEATURE_LABELS = {
    FEATURE_BASE: "Fonctions essentielles",
    FEATURE_EXTENDED_FORECAST: "Prévisions à 60 et 90 jours",
    FEATURE_SIMULATOR: "Simulateur de scénarios",
    FEATURE_AI_ASSISTANT: "Assistant IA",
    FEATURE_AI_ADVANCED: "Assistant IA avancé",
    FEATURE_FLOUSSI_CARD: "Personnalisation de la carte interne Floussi",
}

FEATURE_DESCRIPTIONS = {
    FEATURE_BASE: "Tableau de bord, transactions, budgets, objectifs et prévision à 30 jours.",
    FEATURE_EXTENDED_FORECAST: "Anticipez votre solde sur un horizon plus long.",
    FEATURE_SIMULATOR: "Testez un achat, un revenu ou un décalage de paiement sans modifier vos données.",
    FEATURE_AI_ASSISTANT: "Posez vos questions en français et obtenez des réponses calculées par l'application.",
    FEATURE_AI_ADVANCED: "Questions illimitées et analyses plus approfondies de vos habitudes.",
    FEATURE_FLOUSSI_CARD: "Personnalisez le design de votre carte interne (e-wallet).",
}

# Quota mensuel de l'assistant pour les comptes Free. Les comptes Premium et de
# démonstration n'ont pas de limite.
FREE_AI_MONTHLY_QUOTA = 5

FREE_FEATURES = (
    "Tableau de bord, transactions et alertes",
    "Budgets et objectifs d'épargne",
    "Prévision de base à 30 jours",
    "Opérations planifiées",
    f"Assistant IA : {FREE_AI_MONTHLY_QUOTA} questions par mois",
    "Carte interne Floussi : création, solde et recharge PayPal simulée",
    "Export de vos données",
)

PREMIUM_BENEFITS = (
    "Prévisions à 60 et 90 jours",
    "Simulateur de scénarios (achat, revenu, décalage, fournisseur)",
    "Assistant IA illimité et analyses approfondies",
    "Floussi Card : personnalisation du design (carte interne)",
    "Rapports et alertes personnalisées avancés (à venir)",
)

# Tableau de comparaison affiché dans la page Offres. Aucun prix n'y figure.
COMPARISON_ROWS = (
    ("Tableau de bord, transactions et alertes", "Inclus", "Inclus"),
    ("Budgets et objectifs d'épargne", "Inclus", "Inclus"),
    ("Prévision à 30 jours et opérations planifiées", "Inclus", "Inclus"),
    ("Prévisions à 60 et 90 jours", "—", "Inclus"),
    ("Simulateur de scénarios", "—", "Inclus"),
    ("Assistant IA", f"{FREE_AI_MONTHLY_QUOTA} questions / mois", "Illimité"),
    ("Carte interne Floussi (e-wallet)", "Création et solde", "Personnalisation du design"),
    ("Export de vos données", "Inclus", "Inclus"),
)

FREE_FORECAST_HORIZONS = (30,)
PREMIUM_FORECAST_HORIZONS = (30, 60, 90)

# Aucun prix n'est affiché tant que l'offre n'est pas commercialisée.
PREMIUM_PRICE_LABEL = "Offre en préparation"


def normalize_plan(plan: str | None) -> str:
    value = (plan or "").strip().lower()
    return value if value in PLANS else FREE


def validate_plan(plan: str | None) -> str:
    value = (plan or "").strip().lower()
    if value not in PLANS:
        raise ValueError("Offre inconnue.")
    return value


def plan_label(plan: str | None) -> str:
    return PLAN_LABELS[normalize_plan(plan)]


def effective_plan(user: User) -> str:
    """Offre réellement appliquée. Les comptes de démonstration sont Premium."""
    if user.is_demo:
        return PREMIUM
    return normalize_plan(user.plan)


def display_plan_label(user: User) -> str:
    if user.is_demo:
        return "Démo · Premium"
    return plan_label(effective_plan(user))


def is_premium(user: User) -> bool:
    return effective_plan(user) == PREMIUM


def can_access(user: User, feature: str) -> bool:
    if feature not in FEATURE_MIN_PLAN:
        raise ValueError("Fonction inconnue.")
    return is_premium(user) if FEATURE_MIN_PLAN[feature] == PREMIUM else True


def required_plan_label(feature: str) -> str:
    if feature not in FEATURE_MIN_PLAN:
        raise ValueError("Fonction inconnue.")
    return PLAN_LABELS[FEATURE_MIN_PLAN[feature]]


def ai_monthly_quota(user: User) -> int | None:
    """Quota mensuel de questions. `None` signifie illimité (Premium ou démo)."""
    return None if is_premium(user) else FREE_AI_MONTHLY_QUOTA


def ai_quota_remaining(user: User, used: int) -> int | None:
    """Questions restantes ce mois-ci. `None` signifie illimité."""
    quota = ai_monthly_quota(user)
    if quota is None:
        return None
    return max(0, quota - max(0, int(used)))


def ai_quota_label(user: User, used: int) -> str:
    remaining = ai_quota_remaining(user, used)
    if remaining is None:
        return "Questions illimitées"
    if remaining == 0:
        return "Quota mensuel atteint"
    plural = "question restante" if remaining == 1 else "questions restantes"
    return f"{remaining} {plural} sur {FREE_AI_MONTHLY_QUOTA} ce mois-ci"
