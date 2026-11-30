"""Tests du document de mentions légales : sujets obligatoires et versions."""

from services.legal import LEGAL_PATH, LEGAL_VERSION, REQUIRED_TERMS, is_provisional, load_legal_text


def test_legal_document_exists():
    assert LEGAL_PATH.is_file()
    assert LEGAL_VERSION in load_legal_text()
    assert LEGAL_VERSION == "2026-11-29"


def test_legal_document_covers_required_topics():
    text = load_legal_text().lower()
    for term in REQUIRED_TERMS:
        assert term.lower() in text, f"Sujet manquant : {term}"


def test_legal_document_covers_offers_shop_invest_and_roles():
    text = load_legal_text()
    for heading in (
        "## 4. Offres Free et Premium",
        "## 6. Floussi Shop et liens d'affiliation",
        "## 7. Floussi Invest",
        "## 8. Rôles respectifs de Floussi et des partenaires",
        "## 14. Protection du consommateur",
        "## 17. Cadre réglementaire à valider",
    ):
        assert heading in text, f"Section manquante : {heading}"


def test_legal_document_marks_placeholders_for_validation():
    text = load_legal_text()
    assert "[À COMPLÉTER" in text
    assert is_provisional(text) is True


def test_legal_document_disclaims_financial_advice_and_real_card():
    text = load_legal_text().lower()
    assert "ne fournit pas de conseil financier personnalisé" in text
    assert "aucune carte réelle" in text
    assert "aucune donnée bancaire" in text


def test_legal_document_forbids_selling_personal_data():
    text = load_legal_text().lower()
    assert "ne sont ni vendues ni monétisées" in text
    assert "aucun prix, aucun paiement" in text
