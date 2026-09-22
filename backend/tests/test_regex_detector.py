import pytest

from app.detectors.regex_detector import RegexDetector
from app.services.entity_merger import merge_entities


@pytest.mark.parametrize("text,kind,value", [
    ("Appelez +228 92 34 56 78.", "TELEPHONE", "+228 92 34 56 78"),
    ("Appelez 90345678.", "TELEPHONE", "90345678"),
    ("Appelez 90-34-56-78.", "TELEPHONE", "90-34-56-78"),
    ("Appelez +22892345678.", "TELEPHONE", "+22892345678"),
    ("Appelez +33 6 12 34 56 78.", "TELEPHONE", "+33 6 12 34 56 78"),
    ("Appelez +123 456 789 012 345.", "TELEPHONE", "+123 456 789 012 345"),
    ("Écrire à test@example.com.", "EMAIL", "test@example.com"),
    ("Hôte 192.168.1.10.", "ADRESSE_IP", "192.168.1.10"),
    ("Site https://example.com/a?q=2.", "URL", "https://example.com/a?q=2"),
    ("Carte 4111 1111 1111 1111.", "CARTE_BANCAIRE", "4111 1111 1111 1111"),
    ("IBAN : TG53 TG00 0000 0000 0000 0000 0000.", "IBAN", "TG53 TG00 0000 0000 0000 0000 0000"),
    ("IBAN : TG53 TG00 0000 0000 0000 0000 0000 et merci.", "IBAN", "TG53 TG00 0000 0000 0000 0000 0000"),
    ("Mon numéro de passeport est A1234567", "IDENTIFIANT", "A1234567"),
    ("Ma CNI est TG-123456789", "IDENTIFIANT", "TG-123456789"),
    ("Numéro de compte : 12345678901", "IDENTIFIANT", "12345678901"),
    ("Née le 12/03/1998.", "DATE_NAISSANCE", "12/03/1998"),
    ("Date de naissance : 01-02-2000.", "DATE_NAISSANCE", "01-02-2000"),
    ("Mon compte Flooz est associé au +228 99 12 34 56", "TELEPHONE", "+228 99 12 34 56"),
    ("Mon compte TMoney utilise le 90 12 34 56", "TELEPHONE", "90 12 34 56"),
])
def test_patterns(text, kind, value):
    entities = merge_entities(RegexDetector().detect(text))
    assert [(e.type, text[e.start:e.end]) for e in entities] == [(kind, value)]


@pytest.mark.parametrize("text", [
    "Il reste 42 livres et 2026 est une année.", "Total : 15000 FCFA.",
    "Rendez-vous le 12/03/2026.", "IP invalide 999.168.1.10", "Bonjour à tous !",
    "Le code produit est 12345678.",
    "IP invalide 192.168.1.1000", "Version 1.2.3.4.5",
])
def test_non_sensitive(text):
    assert RegexDetector().detect(text) == []
