"""Cas de développement indépendants des phrases du Benchmark v1 gelé."""
import pytest

from app.detectors.regex_detector import RegexDetector
from app.services.entity_merger import merge_entities


def values(text, label):
    return [text[e.start:e.end] for e in merge_entities(RegexDetector().detect(text)) if e.type == label]


@pytest.mark.parametrize("separator", ["", " ", "-", ".", "\u00a0", "\u202f"])
def test_phone_separators_keep_unicode_offsets(separator):
    phone = separator.join(["97", "08", "43", "62"])
    text = f"🙂 Étiquette : {phone}."
    assert values(text, "TELEPHONE") == [phone]
    entities = [e for e in RegexDetector().detect(text) if e.type == "TELEPHONE"]
    assert all(e.start == len("🙂 Étiquette : ") for e in entities)


@pytest.mark.parametrize("phone", [
    "+228\u202f98\u202f06\u202f31\u202f45", "+228.98.06.31.45",
    "+33 (0)7 53 28 46 19", "+44 (0)7700 900321", "+49 (0)151 76420983",
    "+33\u00a0(0)7\u00a053\u00a028\u00a046\u00a019",
])
def test_international_phone(phone):
    assert values(f"Portable : {phone}.", "TELEPHONE") == [phone]


@pytest.mark.parametrize("text", [
    "Saison 2034-2035.", "Exercice 1998-1999.", "2041-2042",
    "HTTP 403", "port 8080", "version 2038.1", "Build 12.97.08.43.62",
    "IP 97.18.43.62", "10000000000000000000000000",
    "+228 98 06 31 45 123456789", "+33 (1)7 53 28 46 19",
])
def test_not_a_phone(text):
    assert values(text, "TELEPHONE") == []


@pytest.mark.parametrize("prefix", [
    "numéro de compte : ", "compte bancaire ", "compte bancaire n° ",
    "compte n° ", "compte no ", "compte numéro ", "compte bancaire numéro ",
    "compte bancaire\n",
])
def test_explicit_account_context(prefix):
    assert values(prefix + "ZX-6381047", "NUMERO_COMPTE") == ["ZX-6381047"]


@pytest.mark.parametrize("prefix", ["compte ", "mon compte ", "le compte "])
def test_bare_account_requires_long_numeric_value(prefix):
    assert values(prefix + "108573649201", "NUMERO_COMPTE") == ["108573649201"]


@pytest.mark.parametrize("text", [
    "108573649201", "Je compte 12000 personnes.", "compte 108573649201 FCFA",
    "compte 108573649201 euros", "compte utilisateur alpha", "compte 2035",
    "compteur 108573649201", "compte ABCDEFGHIJKL", "compte 108573649201XYZ",
])
def test_account_negative(text):
    assert values(text, "NUMERO_COMPTE") == []


@pytest.mark.parametrize("text", [
    "BIC : ZZZZFR2AXXX", "swift=ZZZZFR2A", "Le BIC indiqué pour notre agence est ZZZZTG2AXXX.",
    "Le SWIFT de cette caisse vaut ZZZZBE2A.", "BIC\u202f:\u00a0ZZZZFR2AXXX",
])
def test_bic_bounded_context(text):
    expected = text.rstrip(".").split()[-1].split("=")[-1]
    assert values(text, "BIC") == [expected]


@pytest.mark.parametrize("text", [
    "ZZZZFR2AXXX", "BIC de la nouvelle agence bancaire.", "BIC : ZZZZ12ABXXX",
    "BIC : ZZZZFR2AXXXX", "BIC : ZZZZFR2", "BIC : nouvelle",
    "BIC. ZZZZFR2AXXX", "BIC\nZZZZFR2AXXX",
    "BIC un deux trois quatre cinq six sept ZZZZFR2AXXX",
])
def test_bic_negative(text):
    assert values(text, "BIC") == []


@pytest.mark.parametrize("label,prefix", [("CLE_API", "API_KEY"), ("CLE_API", "clé API"),
                                           ("TOKEN_SECRET", "token"), ("TOKEN_SECRET", "secret")])
@pytest.mark.parametrize("quote", ["", "'", '"'])
@pytest.mark.parametrize("separator", ["=", " = ", ": "])
def test_quoted_and_unquoted_secrets(label, prefix, quote, separator):
    value = "FictiveDevelopment_38746029"
    text = f"{prefix}{separator}{quote}{value}{quote}"
    assert values(text, label) == [value]


@pytest.mark.parametrize("text,label", [
    ('API_KEY="short"', "CLE_API"), ("token='short'", "TOKEN_SECRET"),
    ('API_KEY="FictiveDevelopment_38746029', "CLE_API"),
    ("token='FictiveDevelopment_38746029\"", "TOKEN_SECRET"),
    ("FictiveDevelopment_38746029", "CLE_API"),
    ("tokenizer=FictiveDevelopment_38746029", "TOKEN_SECRET"),
])
def test_secret_negative(text, label):
    assert values(text, label) == []


@pytest.mark.parametrize("month", ["janvier", "février", "mars", "avril", "mai", "juin", "juillet",
                                   "août", "septembre", "octobre", "novembre", "décembre"])
def test_french_birth_months(month):
    date = f"9 {month} 1984"
    assert values(f"Date de naissance : {date}.", "DATE_NAISSANCE") == [date]


@pytest.mark.parametrize("prefix", ["né le ", "née le ", "naissance le ", "date de naissance : "])
def test_birth_context(prefix):
    assert values(prefix + "1er\u202fmars\u202f2004", "DATE_NAISSANCE") == ["1er\u202fmars\u202f2004"]


@pytest.mark.parametrize("text", ["Réunion le 9 février 1984.", "Livraison : 1er mars 2004.",
                                 "né le 32 mars 2004", "naissance le 9 inconnubre 1984"])
def test_birth_negative(text):
    assert values(text, "DATE_NAISSANCE") == []


@pytest.mark.parametrize("prefix", ["CNI : ", "ma carte d'identité est ", "la carte d'identité porte ",
    "numéro CNI : ", "carte nationale d’identité : ", "numéro de carte d'identité : ",
    "La carte d'identité du demandeur porte ", "CNI n° ", "CNI\n"])
def test_cni_context(prefix):
    assert values(prefix + "ZX9381704", "NUMERO_CNI") == ["ZX9381704"]


@pytest.mark.parametrize("text", ["ZX9381704", "carte de fidélité : ZX9381704",
    "carte d'identité délivrée en 2035",
    "carte d'identité. Le compte est ZX9381704", "carte d'identité ABCDEFG"])
def test_cni_negative(text):
    assert values(text, "NUMERO_CNI") == []


@pytest.mark.parametrize("prefix", ["user=", "username=", "login=", "identifiant=", "user : "])
def test_user_key_only_value(prefix):
    assert values("INFO " + prefix + "dev_fictif_735", "IDENTIFIANT_UTILISATEUR") == ["dev_fictif_735"]


@pytest.mark.parametrize("text", ["superuser=dev_fictif_735", "user sans valeur", "user=ab", "user_id=dev_fictif_735"])
def test_user_negative(text):
    assert values(text, "IDENTIFIANT_UTILISATEUR") == []
