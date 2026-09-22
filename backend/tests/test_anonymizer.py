import pytest

from app.models.schemas import Entity
from app.services.anonymizer import anonymize
from app.services.entity_merger import merge_entities


def entity(kind, start, end, source="NER", score=0.95):
    return Entity(type=kind, start=start, end=end, source=source, score=score)


def test_right_to_left_unicode_and_reuse():
    text = "👋 Élodie à Lomé ; Élodie !"
    entities = [entity("PERSONNE", 2, 8), entity("LIEU", 11, 15), entity("PERSONNE", 18, 24)]
    output, mapping = anonymize(text, list(reversed(entities)))
    assert output == "👋 [PERSONNE_1] à [LIEU_1] ; [PERSONNE_1] !"
    assert [e.value for e in mapping] == ["Élodie", "Lomé", "Élodie"]
    assert anonymize("Kofi", [entity("PERSONNE", 0, 4)])[0] == "[PERSONNE_1]"


def test_no_sensitive_data():
    assert anonymize("42 mangues !", []) == ("42 mangues !", [])


def test_demo_disabled():
    assert anonymize("Kofi", [entity("PERSONNE", 0, 4)], False)[1][0].value is None


def test_regex_priority_and_duplicates():
    email = entity("EMAIL", 0, 16, "REGEX", 1)
    assert merge_entities([entity("PERSONNE", 0, 4), email, email,
                           entity("ORGANISATION", 5, 12)]) == [email]


def test_longest_and_adjacent():
    longest = entity("PERSONNE", 0, 10)
    adjacent = entity("LIEU", 10, 14)
    assert merge_entities([entity("PERSONNE", 0, 4), adjacent, longest]) == [longest, adjacent]


def test_phone_format_reuses_pseudonym():
    text = "90 12 34 56 et 90123456"
    output, _ = anonymize(text, [entity("TELEPHONE", 0, 11), entity("TELEPHONE", 15, 23)])
    assert output == "[TELEPHONE_1] et [TELEPHONE_1]"


def test_invalid_overlap_rejected():
    with pytest.raises(ValueError):
        anonymize("abcdefgh", [entity("PERSONNE", 0, 5), entity("LIEU", 4, 8)])
