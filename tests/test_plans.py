"""Tests des offres Free/Premium : valeurs par défaut, droits, quota IA et migration."""

import sqlite3

import pytest

from database import repositories as repo
from database.connection import init_db
from services import auth, plans


def _free_user(email: str = "free@example.com"):
    return repo.create_user(email, "Free", "individual", "hash")


def _premium_user(email: str = "premium@example.com"):
    return repo.create_user(email, "Premium", "individual", "hash", plan=plans.PREMIUM)


def test_new_user_defaults_to_free(db):
    user = _free_user()
    assert user.plan == plans.FREE
    assert plans.effective_plan(user) == plans.FREE
    assert not plans.is_premium(user)


def test_demo_accounts_are_effectively_premium_without_changing_stored_plan(db):
    demo = auth.open_demo_account("student")
    assert demo.plan == plans.FREE
    assert plans.is_premium(demo)
    assert plans.effective_plan(demo) == plans.PREMIUM
    assert plans.display_plan_label(demo) == "Démo · Premium"
    assert plans.can_access(demo, plans.FEATURE_FLOUSSI_CARD)
    assert plans.ai_monthly_quota(demo) is None


def test_free_user_can_use_base_ai_but_not_premium_features(db):
    user = _free_user()
    assert plans.can_access(user, plans.FEATURE_BASE) is True
    assert plans.can_access(user, plans.FEATURE_AI_ASSISTANT) is True
    for feature in (
        plans.FEATURE_EXTENDED_FORECAST,
        plans.FEATURE_SIMULATOR,
        plans.FEATURE_AI_ADVANCED,
        plans.FEATURE_FLOUSSI_CARD,
    ):
        assert plans.can_access(user, feature) is False


def test_premium_user_can_access_all_premium_features(db):
    user = _premium_user()
    assert plans.is_premium(user)
    for feature in plans.FEATURE_MIN_PLAN:
        assert plans.can_access(user, feature) is True


def test_free_ai_quota_is_limited_and_premium_is_unlimited(db):
    free = _free_user("quota-free@example.com")
    premium = _premium_user("quota-premium@example.com")
    assert plans.ai_monthly_quota(free) == plans.FREE_AI_MONTHLY_QUOTA
    assert plans.ai_monthly_quota(premium) is None
    assert plans.ai_quota_remaining(free, 0) == plans.FREE_AI_MONTHLY_QUOTA
    assert plans.ai_quota_remaining(free, 4) == 1
    assert plans.ai_quota_remaining(free, 99) == 0
    assert plans.ai_quota_remaining(premium, 99) is None
    assert "quota mensuel atteint" in plans.ai_quota_label(free, 99).lower()
    assert "illimitées" in plans.ai_quota_label(premium, 99).lower()


def test_ai_usage_is_counted_per_user_and_per_month(db):
    alice = _free_user("alice-ai@example.com")
    bob = _free_user("bob-ai@example.com")
    assert repo.ai_questions_used(alice.id, "2026-11") == 0
    assert repo.increment_ai_usage(alice.id, "2026-11") == 1
    assert repo.increment_ai_usage(alice.id, "2026-11") == 2
    assert repo.increment_ai_usage(alice.id, "2026-12") == 1
    assert repo.ai_questions_used(alice.id, "2026-11") == 2
    assert repo.ai_questions_used(alice.id, "2026-12") == 1
    assert repo.ai_questions_used(bob.id, "2026-11") == 0


def test_clearing_conversation_does_not_reset_ai_quota(db):
    user = _free_user("clear-ai@example.com")
    repo.increment_ai_usage(user.id, "2026-11")
    repo.add_message(user.id, "user", "question")
    repo.clear_messages(user.id)
    assert repo.list_messages(user.id) == []
    assert repo.ai_questions_used(user.id, "2026-11") == 1


def test_deleting_user_data_clears_ai_usage(db):
    user = _free_user("delete-ai@example.com")
    repo.increment_ai_usage(user.id, "2026-11")
    repo.delete_user_data(user.id)
    assert repo.ai_questions_used(user.id, "2026-11") == 0


def test_comparison_rows_are_complete_and_have_no_price(db):
    assert len(plans.COMPARISON_ROWS) >= 6
    for row in plans.COMPARISON_ROWS:
        assert len(row) == 3
    text = " ".join(" ".join(row) for row in plans.COMPARISON_ROWS).lower()
    assert "dh" not in text and "mad" not in text
    assert plans.PREMIUM_PRICE_LABEL == "Offre en préparation"


def test_unknown_feature_is_rejected(db):
    user = _free_user()
    with pytest.raises(ValueError):
        plans.can_access(user, "unknown_feature")
    with pytest.raises(ValueError):
        plans.required_plan_label("unknown_feature")


def test_invalid_plan_is_rejected(db):
    with pytest.raises(ValueError):
        repo.create_user("invalid@example.com", "Invalid", "student", None, plan="gold")
    user = _free_user("valid@example.com")
    with pytest.raises(ValueError):
        repo.update_user_plan(user.id, "gold")


def test_updating_plan_only_changes_one_user(db):
    alice = _free_user("alice@example.com")
    bob = _free_user("bob@example.com")
    assert repo.update_user_plan(alice.id, plans.PREMIUM) is True
    assert repo.get_user(alice.id).plan == plans.PREMIUM
    assert repo.get_user(bob.id).plan == plans.FREE
    assert repo.update_user_plan(9999, plans.PREMIUM) is False


def test_legacy_database_is_migrated_with_free_plan(tmp_path, monkeypatch):
    path = tmp_path / "legacy.db"
    with sqlite3.connect(path) as conn:
        conn.executescript(
            """
            CREATE TABLE users (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                email           TEXT    NOT NULL UNIQUE COLLATE NOCASE,
                name            TEXT    NOT NULL,
                profile         TEXT    NOT NULL CHECK (profile IN ('student', 'individual', 'business')),
                password_hash   TEXT,
                is_demo         INTEGER NOT NULL DEFAULT 0 CHECK (is_demo IN (0, 1)),
                created_at      TEXT    NOT NULL DEFAULT (datetime('now'))
            );
            INSERT INTO users (email, name, profile, password_hash, is_demo)
            VALUES ('legacy@example.com', 'Legacy', 'student', 'hash', 0);
            """
        )
    monkeypatch.setenv("SMARTBUDGET_DB_PATH", str(path))
    monkeypatch.delenv("FLOUSSI_DB_PATH", raising=False)
    init_db()
    user = repo.get_user(1)
    assert user is not None
    assert user.plan == plans.FREE
    assert repo.update_user_plan(user.id, plans.PREMIUM) is True
    assert repo.get_user(user.id).plan == plans.PREMIUM
    assert repo.ai_questions_used(user.id, "2026-11") == 0
