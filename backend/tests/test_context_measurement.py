from app.models.schemas import Entity
from app.services.context_filter import ContextResult
from scripts.measure_context_pipeline import measure


class Detector:
    def __init__(self, entities):
        self.entities = entities

    def detect(self, text):
        return self.entities


class Context:
    def inspect(self, text, entities):
        return ContextResult([], ["KEEP"] * len(entities), "ok")


def test_measure_separates_detection_merge_and_context_errors():
    text = "a@example.com Kossi Agbo absent"
    email = Entity(type="EMAIL", source="REGEX", start=0, end=13, score=1)
    # Le NER propose un nom dans l'email : supprimé à la fusion.
    overlap = Entity(type="PERSONNE", source="NER", start=0, end=1, score=1)
    case = {"id": "stages", "text": text, "entities": [
        email.model_dump() | {"action": "MASK"},
        overlap.model_dump() | {"action": "MASK"},
        {"type": "PERSONNE", "start": 14, "end": 24, "action": "MASK"}]}
    result = measure(case, Detector([email]), Detector([overlap]), Context())
    assert [error["stage"] for error in result["errors"]] == ["decision", "merge", "detection"]
    assert set(result["seconds"]) == {"regex", "ner", "merge", "context_wall", "replacement"}
    assert text not in str(result)
    assert result["unannotated_candidates"] == 0


def test_unannotated_candidate_is_not_silently_counted_as_correct():
    email = Entity(type="EMAIL", source="REGEX", start=0, end=13, score=1)
    case = {"id": "extra", "text": "a@example.com", "entities": []}
    result = measure(case, Detector([email]), Detector([]), Context())
    assert result["unannotated_candidates"] == 1
