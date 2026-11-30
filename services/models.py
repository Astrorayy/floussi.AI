"""Objets métier immuables, partagés entre la base, le moteur et l'interface."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class User:
    id: int
    email: str
    name: str
    profile: str
    is_demo: bool = False
    plan: str = "free"


@dataclass(frozen=True)
class Transaction:
    id: int
    user_id: int
    type: str
    amount_cents: int
    category: str
    occurred_on: date
    description: str = ""


@dataclass(frozen=True)
class PlannedTransaction:
    id: int
    user_id: int
    type: str
    amount_cents: int
    category: str
    planned_on: date
    description: str = ""
    status: str = "planned"


@dataclass(frozen=True)
class Budget:
    id: int
    user_id: int
    category: str
    month: str
    planned_cents: int


@dataclass(frozen=True)
class Goal:
    id: int
    user_id: int
    name: str
    target_cents: int
    saved_cents: int
    deadline: date


@dataclass(frozen=True)
class Wallet:
    """Solde interne de la carte Floussi, en centimes."""

    user_id: int
    balance_cents: int


@dataclass(frozen=True)
class WalletCard:
    """Carte interne Floussi : identifiant, titulaire et validité."""

    id: int
    user_id: int
    matricule: str
    first_name: str
    last_name: str
    issued_on: date
    expires_on: date
    status: str = "active"
    design: str = "petrol"
    monthly_fee_cents: int = 500
    last_fee_charged_on: date | None = None


@dataclass(frozen=True)
class WalletTransaction:
    """Mouvement du solde interne : recharge, achat ou frais."""

    id: int
    user_id: int
    kind: str
    amount_cents: int
    label: str
    category: str
    occurred_on: date
