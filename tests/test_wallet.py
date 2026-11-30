"""Tests de la carte interne Floussi (e-wallet) : matricule, validité, frais et isolation."""

from datetime import date

from database import repositories as repo
from database.demo_data import DEMO_EMAILS, DEMO_NAMES, ensure_demo_wallet
from services import auth
from services import floussi_card as card


def test_matricule_is_stable_and_unique_per_user():
    assert card.build_matricule(123, date(2026, 11, 30)) == "FLS-2026-000123"
    assert card.build_matricule(1, date(2027, 1, 1)) == "FLS-2027-000001"
    assert card.build_matricule(1, date(2027, 1, 1)) != card.build_matricule(2, date(2027, 1, 1))


def test_card_is_valid_five_years_and_handles_leap_day():
    assert card.CARD_VALIDITY_YEARS == 5
    assert card.add_years(date(2024, 2, 29), 5) == date(2029, 2, 28)
    assert card.add_years(date(2026, 11, 30), 5) == date(2031, 11, 30)


def test_names_are_split_and_validated():
    assert card.split_name("Amina Benali") == ("Amina", "Benali")
    assert card.split_name("Amina") == ("Amina", "Floussi")
    assert card.split_name("") == ("Titulaire", "Floussi")
    assert card.normalize_person_name("  amina   benali ") == "amina benali"
    try:
        card.validate_person_name(" ", "prénom")
    except ValueError as exc:
        assert "prénom" in str(exc)
    else:  # pragma: no cover
        raise AssertionError("Un prénom vide doit être refusé.")


def test_first_month_is_free_then_five_mad_per_month():
    issued = date(2026, 11, 30)
    assert card.MONTHLY_FEE_CENTS == 500
    assert card.ISSUANCE_FEE_CENTS == 0
    # Le mois d'émission est offert.
    assert card.fee_months_due(issued, None, date(2026, 11, 30)) == 0
    # Premier mois suivant : 1 mois dû.
    assert card.fee_months_due(issued, None, date(2026, 12, 1)) == 1
    assert card.due_fee_cents(issued, 500, None, date(2026, 12, 1)) == 500
    # Après paiement du mois de décembre, rien n'est dû en décembre.
    assert card.fee_months_due(issued, date(2026, 12, 1), date(2026, 12, 20)) == 0
    # En janvier, un nouveau mois est dû.
    assert card.fee_months_due(issued, date(2026, 12, 1), date(2027, 1, 5)) == 1
    assert card.due_fee_cents(issued, 500, date(2026, 12, 1), date(2027, 2, 5)) == 1000


def test_wallet_repository_topup_spend_and_isolation(db):
    alice = repo.create_user("wallet-alice@example.com", "Alice", "individual", None)
    bob = repo.create_user("wallet-bob@example.com", "Bob", "individual", None)
    repo.ensure_wallet(alice.id)
    assert repo.topup_wallet(alice.id, 10_000, "Recharge test", date(2026, 11, 30)) > 0
    assert repo.get_wallet(alice.id).balance_cents == 10_000
    assert repo.get_wallet(bob.id) is None

    assert repo.spend_wallet(alice.id, 2_500, "Café", "Alimentation", date(2026, 11, 30)) is True
    assert repo.get_wallet(alice.id).balance_cents == 7_500
    assert repo.spend_wallet(alice.id, 99_999, "Trop cher", "Shopping", date(2026, 11, 30)) is False
    assert repo.get_wallet(alice.id).balance_cents == 7_500

    transactions = repo.list_wallet_transactions(alice.id)
    assert [item.kind for item in transactions] == ["purchase", "topup"]
    assert repo.list_wallet_transactions(bob.id) == []


def test_wallet_card_creation_and_fee_payment(db):
    user = repo.create_user("wallet-card@example.com", "Amina Benali", "student", None)
    repo.ensure_wallet(user.id)
    created = repo.create_wallet_card(
        user.id,
        card.build_matricule(user.id, date(2026, 11, 30)),
        "Amina",
        "Benali",
        date(2026, 11, 30),
        date(2031, 11, 30),
        card.MONTHLY_FEE_CENTS,
    )
    assert created.matricule.startswith("FLS-2026-")
    assert created.expires_on == date(2031, 11, 30)
    assert repo.get_wallet_card(user.id).first_name == "Amina"

    repo.topup_wallet(user.id, 2_000, "Recharge", date(2026, 12, 1))
    assert repo.pay_wallet_fees(
        user.id, 500, "Frais de tenue", date(2026, 12, 1), date(2026, 12, 1)
    ) is True
    assert repo.get_wallet(user.id).balance_cents == 1_500
    assert repo.get_wallet_card(user.id).last_fee_charged_on == date(2026, 12, 1)
    assert repo.pay_wallet_fees(
        user.id, 99_999, "Trop cher", date(2026, 12, 1), date(2026, 12, 1)
    ) is False


def test_deleting_user_data_clears_wallet(db):
    user = repo.create_user("wallet-delete@example.com", "Test", "individual", None)
    repo.ensure_wallet(user.id)
    repo.topup_wallet(user.id, 5_000, "Recharge", date(2026, 11, 30))
    repo.create_wallet_card(
        user.id,
        card.build_matricule(user.id, date(2026, 11, 30)),
        "Test",
        "Floussi",
        date(2026, 11, 30),
        date(2031, 11, 30),
        card.MONTHLY_FEE_CENTS,
    )
    repo.delete_user_data(user.id)
    assert repo.get_wallet(user.id) is None
    assert repo.get_wallet_card(user.id) is None
    assert repo.list_wallet_transactions(user.id) == []


def test_demo_wallet_is_seeded_once_with_a_fictional_holder(db):
    user = repo.create_user("demo-wallet@example.com", "Compte démo · Particulier", "individual", None, is_demo=True)
    ensure_demo_wallet(user.id, "individual", date(2026, 11, 30))
    created = repo.get_wallet_card(user.id)
    assert created.first_name == "Amine"
    assert created.last_name == "Bennani"
    assert repo.get_wallet(user.id).balance_cents == 15_500
    assert len(repo.list_wallet_transactions(user.id)) == 2

    ensure_demo_wallet(user.id, "individual", date(2026, 12, 5))
    assert repo.get_wallet_card(user.id).matricule == created.matricule
    assert repo.get_wallet(user.id).balance_cents == 15_500
    assert len(repo.list_wallet_transactions(user.id)) == 2


def test_existing_demo_account_receives_a_wallet_when_opened(db):
    user = repo.create_user(
        DEMO_EMAILS["individual"], DEMO_NAMES["individual"], "individual", None, is_demo=True
    )
    assert repo.get_wallet_card(user.id) is None
    opened = auth.open_demo_account("individual")
    assert opened.id == user.id
    assert repo.get_wallet_card(user.id) is not None
