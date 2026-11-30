"""Tests de la maquette Floussi Card : designs, plafonds et absence de données bancaires."""

import re
from datetime import date

from services import floussi_card as card


def test_mock_card_is_explicitly_marked_as_mock():
    assert card.MOCK_CARD["is_mock"] is True
    assert "maquette" in card.CARD_DISCLAIMER.lower()


def test_mock_card_contains_only_a_masked_number():
    number = card.masked_number()
    assert "4242" in number
    assert len(re.findall(r"\d", number)) <= 4
    assert "•" in number


def test_mock_card_has_no_sensitive_banking_fields():
    keys = {key.lower() for key in card.MOCK_CARD}
    assert not keys & {"cvv", "cvc", "pin", "iban", "pan", "full_number"}


def test_disclaimer_forbids_real_card_and_data_collection():
    text = card.CARD_DISCLAIMER.lower()
    assert "aucune carte réelle" in text
    assert "aucun paiement" in text
    assert "aucune donnée bancaire" in text


def test_partner_and_legal_requirements_are_listed():
    text = " ".join(card.CARD_REQUIREMENTS).lower()
    assert "partenariat" in text
    assert "juriste" in text
    assert "consentement" in text
    assert "pci dss" in text


def test_five_original_designs_are_available():
    assert len(card.CARD_DESIGNS) == 5
    assert len(set(card.DESIGN_KEYS)) == 5
    assert card.DEFAULT_DESIGN in card.DESIGN_KEYS
    for design in card.CARD_DESIGNS:
        assert design["label"]
        assert design["css_class"].startswith("design-")
        assert design["description"]


def test_unknown_design_falls_back_to_default():
    assert card.card_design("inconnu")["key"] == card.DEFAULT_DESIGN
    assert card.card_design(None)["key"] == card.DEFAULT_DESIGN


def test_limits_and_statuses_are_controlled():
    assert card.DEFAULT_LIMIT_CENTS in card.CARD_LIMITS_CENTS
    assert card.normalize_limit(123) == card.DEFAULT_LIMIT_CENTS
    assert card.normalize_status("inconnu") == card.CARD_STATUS_ACTIVE
    assert "gelée" in card.status_label(card.CARD_STATUS_FROZEN).lower()


def test_holder_is_normalized_without_breaking_escaped_output():
    assert card.normalize_holder("  amina   benali  ") == "AMINA BENALI"
    assert card.normalize_holder("") == card.MOCK_CARD["holder"]
    assert len(card.normalize_holder("x" * 80)) == 24


def test_mock_transactions_are_positive_and_dated():
    reference = date(2026, 11, 29)
    transactions = card.mock_transactions(reference)
    assert len(transactions) >= 3
    for item in transactions:
        assert isinstance(item["amount_cents"], int) and item["amount_cents"] > 0
        assert item["on"] <= reference
        assert item["label"] and item["category"]
