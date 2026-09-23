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
    ("Mon numéro de passeport est A1234567", "NUMERO_PASSEPORT", "A1234567"),
    ("Permis de conduire : TG-458921", "NUMERO_PERMIS", "TG-458921"),
    ("Passeport n° A7654321", "NUMERO_PASSEPORT", "A7654321"),
    ("Ma CNI est TG-123456789", "NUMERO_CNI", "TG-123456789"),
    ("Numéro de compte : 12345678901", "NUMERO_COMPTE", "12345678901"),
    ("Sécurité sociale : 1 84 12 76 451 089 46", "NUMERO_SECURITE_SOCIALE", "1 84 12 76 451 089 46"),
    ("BIC : AGRIFRPPXXX", "BIC", "AGRIFRPPXXX"),
    ("UUID 550e8400-e29b-41d4-a716-446655440000", "UUID", "550e8400-e29b-41d4-a716-446655440000"),
    ("Clé API : abcdefghijklmnop123456", "CLE_API", "abcdefghijklmnop123456"),
    ("X-API-Key: abcdefghijklmnop123456", "CLE_API", "abcdefghijklmnop123456"),
    ("Authorization: Bearer abcdefghijklmnop123456", "TOKEN_SECRET", "abcdefghijklmnop123456"),
    ("Login : kossi.amegan", "IDENTIFIANT_UTILISATEUR", "kossi.amegan"),
    ("MAC 00:1A:2B:3C:4D:5E", "ADRESSE_MAC", "00:1A:2B:3C:4D:5E"),
    ("Plaque : TG 1234 AB", "PLAQUE_IMMATRICULATION", "TG 1234 AB"),
    ("Code postal : 75001", "CODE_POSTAL", "75001"),
    ("Date d'expiration : 12/2028", "DATE_EXPIRATION", "12/2028"),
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
    "La valeur aléatoire est abcdefghijklmnop123456.",
    "Le code de suivi est TG-458921.",
    "La référence géographique est 75001.",
    "La suite 123456789012345 ne doit pas être une carte.",
    "IP invalide 192.168.1.1000", "Version 1.2.3.4.5",
])
def test_non_sensitive(text):
    assert RegexDetector().detect(text) == []
