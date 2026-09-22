import json
from pathlib import Path

from app.detectors.regex_detector import RegexDetector
from app.services.entity_merger import merge_entities


def test_synthetic_samples():
    samples = json.loads((Path(__file__).resolve().parents[2] / "samples/test_cases.json").read_text(encoding="utf-8"))
    assert len(samples) >= 15
    for sample in samples:
        entities = merge_entities(RegexDetector().detect(sample["text"]))
        assert [e.type for e in entities] == sample["expected_regex_types"], sample["id"]
