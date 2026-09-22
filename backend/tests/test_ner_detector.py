from app.config import Settings
from app.detectors.ner_detector import NerDetector


def test_disabled_does_not_import_or_load_model():
    detector = NerDetector(Settings(ner_enabled=False))
    detector.load()
    assert not detector.loaded
    assert detector.detect("Kofi") == []


def test_aggregation_offsets_confidence_and_stride():
    detector = NerDetector(Settings(min_score=0.7))
    calls = []
    def pipeline(text, **options):
        calls.append(options)
        return [
            {"entity_group": "PER", "start": 0, "end": 16, "score": .95},
            {"entity_group": "LOC", "start": 19, "end": 23, "score": .3},
        ]
    detector.pipeline = pipeline
    text = "Emmanuel Ahiabor à Lomé."
    entities = detector.detect(text)
    assert len(entities) == 1
    assert text[entities[0].start:entities[0].end] == "Emmanuel Ahiabor"
    assert entities[0].type == "PERSONNE"
    assert calls == [{"stride": 64}]
