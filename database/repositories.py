"""Accès SQLite aux données.

Toutes les requêtes qui concernent des données utilisateur filtrent par user_id,
afin qu'un utilisateur ne puisse jamais lire ou modifier les données d'un autre.
Toutes les valeurs sont transmises par paramètres (aucune concaténation de saisie).
"""

from __future__ import annotations

import sqlite3
from datetime import date
from typing import Sequence

from database.connection import connect
from services.models import (
    Budget,
    Goal,
    PlannedTransaction,
    Transaction,
    User,
    Wallet,
    WalletCard,
    WalletTransaction,
)
from services.plans import FREE, validate_plan


class DuplicateEmailError(ValueError):
    """Une adresse e-mail est déjà utilisée."""


def _day(value: str) -> date:
    return date.fromisoformat(value)


def _user(row: sqlite3.Row) -> User:
    return User(
        id=row["id"],
        email=row["email"],
        name=row["name"],
        profile=row["profile"],
        is_demo=bool(row["is_demo"]),
        plan=row["plan"],
    )


def _transaction(row: sqlite3.Row) -> Transaction:
    return Transaction(
        id=row["id"],
        user_id=row["user_id"],
        type=row["type"],
        amount_cents=row["amount_cents"],
        category=row["category"],
        occurred_on=_day(row["occurred_on"]),
        description=row["description"],
    )


def _planned(row: sqlite3.Row) -> PlannedTransaction:
    return PlannedTransaction(
        id=row["id"],
        user_id=row["user_id"],
        type=row["type"],
        amount_cents=row["amount_cents"],
        category=row["category"],
        planned_on=_day(row["planned_on"]),
        description=row["description"],
        status=row["status"],
    )


def _budget(row: sqlite3.Row) -> Budget:
    return Budget(
        id=row["id"],
        user_id=row["user_id"],
        category=row["category"],
        month=row["month"],
        planned_cents=row["planned_cents"],
    )


def _goal(row: sqlite3.Row) -> Goal:
    return Goal(
        id=row["id"],
        user_id=row["user_id"],
        name=row["name"],
        target_cents=row["target_cents"],
        saved_cents=row["saved_cents"],
        deadline=_day(row["deadline"]),
    )


def _wallet(row: sqlite3.Row) -> Wallet:
    return Wallet(user_id=row["user_id"], balance_cents=row["balance_cents"])


def _wallet_card(row: sqlite3.Row) -> WalletCard:
    return WalletCard(
        id=row["id"],
        user_id=row["user_id"],
        matricule=row["matricule"],
        first_name=row["first_name"],
        last_name=row["last_name"],
        issued_on=_day(row["issued_on"]),
        expires_on=_day(row["expires_on"]),
        status=row["status"],
        design=row["design"],
        monthly_fee_cents=row["monthly_fee_cents"],
        last_fee_charged_on=_day(row["last_fee_charged_on"]) if row["last_fee_charged_on"] else None,
    )


def _wallet_transaction(row: sqlite3.Row) -> WalletTransaction:
    return WalletTransaction(
        id=row["id"],
        user_id=row["user_id"],
        kind=row["kind"],
        amount_cents=row["amount_cents"],
        label=row["label"],
        category=row["category"],
        occurred_on=_day(row["occurred_on"]),
    )


# --- Utilisateurs ---------------------------------------------------------

def create_user(
    email: str,
    name: str,
    profile: str,
    password_hash: str | None,
    is_demo: bool = False,
    plan: str = FREE,
) -> User:
    plan = validate_plan(plan)
    with connect() as conn:
        try:
            cursor = conn.execute(
                "INSERT INTO users (email, name, profile, password_hash, is_demo, plan) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (email, name, profile, password_hash, int(is_demo), plan),
            )
        except sqlite3.IntegrityError as exc:
            raise DuplicateEmailError("Un compte existe déjà avec cette adresse e-mail.") from exc
        row = conn.execute("SELECT * FROM users WHERE id = ?", (cursor.lastrowid,)).fetchone()
    return _user(row)


def find_user_by_email(email: str) -> tuple[User, str | None] | None:
    with connect() as conn:
        row = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    if row is None:
        return None
    return _user(row), row["password_hash"]


def get_user(user_id: int) -> User | None:
    with connect() as conn:
        row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    return _user(row) if row else None


def get_password_hash(user_id: int) -> str | None:
    with connect() as conn:
        row = conn.execute("SELECT password_hash FROM users WHERE id = ?", (user_id,)).fetchone()
    return row["password_hash"] if row else None


def update_user(user_id: int, name: str, profile: str) -> bool:
    with connect() as conn:
        cursor = conn.execute(
            "UPDATE users SET name = ?, profile = ? WHERE id = ?", (name, profile, user_id)
        )
    return cursor.rowcount > 0


def update_password_hash(user_id: int, password_hash: str) -> bool:
    with connect() as conn:
        cursor = conn.execute(
            "UPDATE users SET password_hash = ? WHERE id = ?", (password_hash, user_id)
        )
    return cursor.rowcount > 0


def update_user_plan(user_id: int, plan: str) -> bool:
    """Change l'offre d'un compte. Réservé à l'administration et aux tests."""
    plan = validate_plan(plan)
    with connect() as conn:
        cursor = conn.execute("UPDATE users SET plan = ? WHERE id = ?", (plan, user_id))
    return cursor.rowcount > 0


def delete_user_data(user_id: int) -> None:
    """Supprime toutes les données d'un utilisateur, sans supprimer son compte."""
    with connect() as conn:
        for table in (
            "transactions",
            "planned_transactions",
            "budgets",
            "financial_goals",
            "conversation_history",
            "ai_usage",
            "wallet_transactions",
            "wallet_cards",
            "wallets",
        ):
            conn.execute(f"DELETE FROM {table} WHERE user_id = ?", (user_id,))


# --- Transactions ---------------------------------------------------------

_TX_COLUMNS = "id, user_id, type, amount_cents, category, occurred_on, description"


def add_transaction(
    user_id: int, tx_type: str, amount_cents: int, category: str, occurred_on: date, description: str = ""
) -> int:
    with connect() as conn:
        cursor = conn.execute(
            "INSERT INTO transactions (user_id, type, amount_cents, category, occurred_on, description) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (user_id, tx_type, amount_cents, category, occurred_on.isoformat(), description),
        )
    return cursor.lastrowid


def update_transaction(
    user_id: int, tx_id: int, tx_type: str, amount_cents: int, category: str,
    occurred_on: date, description: str = "",
) -> bool:
    with connect() as conn:
        cursor = conn.execute(
            "UPDATE transactions SET type = ?, amount_cents = ?, category = ?, occurred_on = ?, description = ? "
            "WHERE id = ? AND user_id = ?",
            (tx_type, amount_cents, category, occurred_on.isoformat(), description, tx_id, user_id),
        )
    return cursor.rowcount > 0


def get_transaction(user_id: int, tx_id: int) -> Transaction | None:
    with connect() as conn:
        row = conn.execute(
            f"SELECT {_TX_COLUMNS} FROM transactions WHERE id = ? AND user_id = ?", (tx_id, user_id)
        ).fetchone()
    return _transaction(row) if row else None


def delete_transaction(user_id: int, tx_id: int) -> bool:
    with connect() as conn:
        cursor = conn.execute("DELETE FROM transactions WHERE id = ? AND user_id = ?", (tx_id, user_id))
    return cursor.rowcount > 0


def list_transactions(
    user_id: int,
    start: date | None = None,
    end: date | None = None,
    tx_type: str | None = None,
    category: str | None = None,
    search: str | None = None,
) -> list[Transaction]:
    clauses = ["user_id = ?"]
    params: list = [user_id]
    if start is not None:
        clauses.append("occurred_on >= ?")
        params.append(start.isoformat())
    if end is not None:
        clauses.append("occurred_on <= ?")
        params.append(end.isoformat())
    if tx_type:
        clauses.append("type = ?")
        params.append(tx_type)
    if category:
        clauses.append("category = ?")
        params.append(category)
    if search:
        clauses.append("(LOWER(description) LIKE ? OR LOWER(category) LIKE ?)")
        pattern = f"%{search.lower()}%"
        params.extend([pattern, pattern])
    sql = (
        f"SELECT {_TX_COLUMNS} FROM transactions WHERE {' AND '.join(clauses)} "
        "ORDER BY occurred_on DESC, id DESC"
    )
    with connect() as conn:
        rows = conn.execute(sql, params).fetchall()
    return [_transaction(row) for row in rows]


# --- Opérations planifiées -------------------------------------------------

_PLANNED_COLUMNS = "id, user_id, type, amount_cents, category, planned_on, description, status"


def add_planned(
    user_id: int, tx_type: str, amount_cents: int, category: str, planned_on: date, description: str = ""
) -> int:
    with connect() as conn:
        cursor = conn.execute(
            "INSERT INTO planned_transactions (user_id, type, amount_cents, category, planned_on, description) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (user_id, tx_type, amount_cents, category, planned_on.isoformat(), description),
        )
    return cursor.lastrowid


def list_planned(user_id: int, status: str | None = "planned") -> list[PlannedTransaction]:
    sql = f"SELECT {_PLANNED_COLUMNS} FROM planned_transactions WHERE user_id = ?"
    params: list = [user_id]
    if status:
        sql += " AND status = ?"
        params.append(status)
    sql += " ORDER BY planned_on ASC, id ASC"
    with connect() as conn:
        rows = conn.execute(sql, params).fetchall()
    return [_planned(row) for row in rows]


def get_planned(user_id: int, planned_id: int) -> PlannedTransaction | None:
    with connect() as conn:
        row = conn.execute(
            f"SELECT {_PLANNED_COLUMNS} FROM planned_transactions WHERE id = ? AND user_id = ?",
            (planned_id, user_id),
        ).fetchone()
    return _planned(row) if row else None


def set_planned_status(user_id: int, planned_id: int, status: str) -> bool:
    with connect() as conn:
        cursor = conn.execute(
            "UPDATE planned_transactions SET status = ? WHERE id = ? AND user_id = ?",
            (status, planned_id, user_id),
        )
    return cursor.rowcount > 0


# --- Budgets ---------------------------------------------------------------

def upsert_budget(user_id: int, category: str, month: str, planned_cents: int) -> None:
    with connect() as conn:
        conn.execute(
            "INSERT INTO budgets (user_id, category, month, planned_cents) VALUES (?, ?, ?, ?) "
            "ON CONFLICT (user_id, category, month) DO UPDATE SET planned_cents = excluded.planned_cents",
            (user_id, category, month, planned_cents),
        )


def list_budgets(user_id: int, month: str) -> list[Budget]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT id, user_id, category, month, planned_cents FROM budgets "
            "WHERE user_id = ? AND month = ? ORDER BY category",
            (user_id, month),
        ).fetchall()
    return [_budget(row) for row in rows]


def delete_budget(user_id: int, budget_id: int) -> bool:
    with connect() as conn:
        cursor = conn.execute("DELETE FROM budgets WHERE id = ? AND user_id = ?", (budget_id, user_id))
    return cursor.rowcount > 0


# --- Objectifs -------------------------------------------------------------

def add_goal(user_id: int, name: str, target_cents: int, saved_cents: int, deadline: date) -> int:
    with connect() as conn:
        cursor = conn.execute(
            "INSERT INTO financial_goals (user_id, name, target_cents, saved_cents, deadline) "
            "VALUES (?, ?, ?, ?, ?)",
            (user_id, name, target_cents, saved_cents, deadline.isoformat()),
        )
    return cursor.lastrowid


def list_goals(user_id: int) -> list[Goal]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT id, user_id, name, target_cents, saved_cents, deadline FROM financial_goals "
            "WHERE user_id = ? ORDER BY deadline ASC, id ASC",
            (user_id,),
        ).fetchall()
    return [_goal(row) for row in rows]


def update_goal_saved(user_id: int, goal_id: int, saved_cents: int) -> bool:
    with connect() as conn:
        cursor = conn.execute(
            "UPDATE financial_goals SET saved_cents = ? WHERE id = ? AND user_id = ?",
            (saved_cents, goal_id, user_id),
        )
    return cursor.rowcount > 0


def delete_goal(user_id: int, goal_id: int) -> bool:
    with connect() as conn:
        cursor = conn.execute("DELETE FROM financial_goals WHERE id = ? AND user_id = ?", (goal_id, user_id))
    return cursor.rowcount > 0


# --- Historique de l'assistant --------------------------------------------

def add_message(user_id: int, role: str, content: str) -> None:
    with connect() as conn:
        conn.execute(
            "INSERT INTO conversation_history (user_id, role, content) VALUES (?, ?, ?)",
            (user_id, role, content),
        )


def list_messages(user_id: int, limit: int = 40) -> list[dict[str, str]]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT role, content FROM conversation_history WHERE user_id = ? ORDER BY id DESC LIMIT ?",
            (user_id, limit),
        ).fetchall()
    return [{"role": row["role"], "content": row["content"]} for row in reversed(rows)]


def clear_messages(user_id: int) -> None:
    with connect() as conn:
        conn.execute("DELETE FROM conversation_history WHERE user_id = ?", (user_id,))


def ai_questions_used(user_id: int, month: str) -> int:
    """Questions posées à l'assistant pendant un mois (`AAAA-MM`)."""
    with connect() as conn:
        row = conn.execute(
            "SELECT questions FROM ai_usage WHERE user_id = ? AND month = ?",
            (user_id, month),
        ).fetchone()
    return int(row["questions"]) if row else 0


def increment_ai_usage(user_id: int, month: str) -> int:
    """Incrémente le compteur mensuel et renvoie la nouvelle valeur."""
    with connect() as conn:
        conn.execute(
            "INSERT INTO ai_usage (user_id, month, questions) VALUES (?, ?, 1) "
            "ON CONFLICT(user_id, month) DO UPDATE SET questions = questions + 1",
            (user_id, month),
        )
        row = conn.execute(
            "SELECT questions FROM ai_usage WHERE user_id = ? AND month = ?",
            (user_id, month),
        ).fetchone()
    return int(row["questions"])


# --- Carte interne Floussi (e-wallet) -------------------------------------

def ensure_wallet(user_id: int) -> Wallet:
    """Crée le solde interne s'il n'existe pas encore, puis le renvoie."""
    with connect() as conn:
        conn.execute(
            "INSERT INTO wallets (user_id, balance_cents) VALUES (?, 0) "
            "ON CONFLICT (user_id) DO NOTHING",
            (user_id,),
        )
        row = conn.execute(
            "SELECT user_id, balance_cents FROM wallets WHERE user_id = ?", (user_id,)
        ).fetchone()
    return _wallet(row)


def get_wallet(user_id: int) -> Wallet | None:
    with connect() as conn:
        row = conn.execute(
            "SELECT user_id, balance_cents FROM wallets WHERE user_id = ?", (user_id,)
        ).fetchone()
    return _wallet(row) if row else None


def get_wallet_card(user_id: int) -> WalletCard | None:
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM wallet_cards WHERE user_id = ?", (user_id,)
        ).fetchone()
    return _wallet_card(row) if row else None


def create_wallet_card(
    user_id: int,
    matricule: str,
    first_name: str,
    last_name: str,
    issued_on: date,
    expires_on: date,
    monthly_fee_cents: int,
    design: str = "petrol",
) -> WalletCard:
    """Crée la carte interne d'un utilisateur. Une seule carte par utilisateur."""
    with connect() as conn:
        conn.execute(
            "INSERT INTO wallet_cards "
            "(user_id, matricule, first_name, last_name, issued_on, expires_on, monthly_fee_cents, design) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (
                user_id,
                matricule,
                first_name,
                last_name,
                issued_on.isoformat(),
                expires_on.isoformat(),
                int(monthly_fee_cents),
                design,
            ),
        )
        row = conn.execute(
            "SELECT * FROM wallet_cards WHERE user_id = ?", (user_id,)
        ).fetchone()
    return _wallet_card(row)


def update_wallet_card_holder(user_id: int, first_name: str, last_name: str) -> bool:
    with connect() as conn:
        cursor = conn.execute(
            "UPDATE wallet_cards SET first_name = ?, last_name = ? WHERE user_id = ?",
            (first_name, last_name, user_id),
        )
    return cursor.rowcount > 0


def update_wallet_card_design(user_id: int, design: str) -> bool:
    with connect() as conn:
        cursor = conn.execute(
            "UPDATE wallet_cards SET design = ? WHERE user_id = ?", (design, user_id)
        )
    return cursor.rowcount > 0


def set_wallet_card_status(user_id: int, status: str) -> bool:
    with connect() as conn:
        cursor = conn.execute(
            "UPDATE wallet_cards SET status = ? WHERE user_id = ?", (status, user_id)
        )
    return cursor.rowcount > 0


def topup_wallet(user_id: int, amount_cents: int, label: str, occurred_on: date) -> int:
    """Ajoute un montant au solde interne et enregistre le mouvement."""
    amount_cents = int(amount_cents)
    if amount_cents <= 0:
        raise ValueError("Le montant de la recharge doit être positif.")
    with connect() as conn:
        conn.execute(
            "INSERT INTO wallets (user_id, balance_cents) VALUES (?, ?) "
            "ON CONFLICT (user_id) DO UPDATE SET "
            "balance_cents = balance_cents + excluded.balance_cents, updated_at = datetime('now')",
            (user_id, amount_cents),
        )
        cursor = conn.execute(
            "INSERT INTO wallet_transactions (user_id, kind, amount_cents, label, category, occurred_on) "
            "VALUES (?, 'topup', ?, ?, '', ?)",
            (user_id, amount_cents, label, occurred_on.isoformat()),
        )
    return cursor.lastrowid


def spend_wallet(
    user_id: int, amount_cents: int, label: str, category: str, occurred_on: date
) -> bool:
    """Débite le solde interne si suffisant. Renvoie False si le solde est insuffisant."""
    amount_cents = int(amount_cents)
    if amount_cents <= 0:
        raise ValueError("Le montant de l'achat doit être positif.")
    with connect() as conn:
        row = conn.execute(
            "SELECT balance_cents FROM wallets WHERE user_id = ?", (user_id,)
        ).fetchone()
        if row is None or int(row["balance_cents"]) < amount_cents:
            return False
        conn.execute(
            "UPDATE wallets SET balance_cents = balance_cents - ?, updated_at = datetime('now') "
            "WHERE user_id = ?",
            (amount_cents, user_id),
        )
        conn.execute(
            "INSERT INTO wallet_transactions (user_id, kind, amount_cents, label, category, occurred_on) "
            "VALUES (?, 'purchase', ?, ?, ?, ?)",
            (user_id, amount_cents, label, category, occurred_on.isoformat()),
        )
    return True


def pay_wallet_fees(
    user_id: int,
    amount_cents: int,
    label: str,
    occurred_on: date,
    last_fee_charged_on: date,
) -> bool:
    """Débite les frais de tenue simulés et met à jour la dernière échéance payée."""
    amount_cents = int(amount_cents)
    if amount_cents <= 0:
        return False
    with connect() as conn:
        row = conn.execute(
            "SELECT balance_cents FROM wallets WHERE user_id = ?", (user_id,)
        ).fetchone()
        if row is None or int(row["balance_cents"]) < amount_cents:
            return False
        conn.execute(
            "UPDATE wallets SET balance_cents = balance_cents - ?, updated_at = datetime('now') "
            "WHERE user_id = ?",
            (amount_cents, user_id),
        )
        conn.execute(
            "INSERT INTO wallet_transactions (user_id, kind, amount_cents, label, category, occurred_on) "
            "VALUES (?, 'fee', ?, ?, 'Frais', ?)",
            (user_id, amount_cents, label, occurred_on.isoformat()),
        )
        conn.execute(
            "UPDATE wallet_cards SET last_fee_charged_on = ? WHERE user_id = ?",
            (last_fee_charged_on.isoformat(), user_id),
        )
    return True


def list_wallet_transactions(user_id: int, limit: int = 60) -> list[WalletTransaction]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT id, user_id, kind, amount_cents, label, category, occurred_on "
            "FROM wallet_transactions WHERE user_id = ? ORDER BY occurred_on DESC, id DESC LIMIT ?",
            (user_id, limit),
        ).fetchall()
    return [_wallet_transaction(row) for row in rows]
