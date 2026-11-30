"""Accès au document de mentions légales.

Le texte est conservé dans `docs/mentions_legales.md` pour pouvoir être relu et
complété par une personne non développeuse. Il est provisoire et doit être validé
par un juriste avant publication.
"""

from __future__ import annotations

from pathlib import Path

LEGAL_PATH = Path(__file__).resolve().parent.parent / "docs" / "mentions_legales.md"
LEGAL_VERSION = "2026-11-30"

REQUIRED_TERMS = (
    "CNDP",
    "loi marocaine n° 09-08",
    "Floussi Card",
    "assistant IA",
    "propriété intellectuelle",
    "droit applicable",
    "conseil financier",
    "maquette",
    "aucune donnée bancaire",
    "Free",
    "Premium",
    "affiliation",
    "AMMC",
    "loi n° 103-12",
    "Bank Al-Maghrib",
    "loi n° 31-08",
    "protection du consommateur",
    "PCI DSS",
    "portabilité",
)


def load_legal_text() -> str:
    return LEGAL_PATH.read_text(encoding="utf-8")


def is_provisional(text: str | None = None) -> bool:
    content = text if text is not None else load_legal_text()
    return "version provisoire" in content.lower()
