from copy import deepcopy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace

import pytest

from benchmark.build_dataset import build, compile_line
from benchmark.dataset import load_dataset, validate_sample
from benchmark.engine import BenchmarkEngine
from benchmark.metrics import evaluate, match_entities, scores
from benchmark.report import write_reports
from benchmark.run import DEFAULT_DATASET, ROOT


def sample():
    text, entities = compile_line("🙂 Chez [[PERSONNE|Éléa N'Davo]], à [[LIEU?|Lomé]].")
    return {"id": "test_001", "language": "fr", "source": "synthetic",
            "category": "test", "text": text, "entities": entities}


def prediction(entity, **changes):
    return {**entity, "source": "NER", "score": .9, **changes}


def test_jsonl_unicode_and_multiple_entities(tmp_path):
    row = sample()
    path = tmp_path / "test.jsonl"
    path.write_text(json.dumps(row, ensure_ascii=False) + "\n", encoding="utf-8")
    assert load_dataset(path) == [row]
    assert row["entities"][0]["start"] == 7
    validate_sample(row)


@pytest.mark.parametrize("change", [
    lambda s: s.pop("category"),
    lambda s: s.update(extra=True),
    lambda s: s.update(text=""),
    lambda s: s.update(source="real"),
    lambda s: s.update(entities={}),
    lambda s: s["entities"][0].update(label="INVENTED"),
    lambda s: s["entities"][0].update(label=[]),
    lambda s: s["entities"][0].update(sensitive="true"),
    lambda s: s["entities"][0].update(start=True),
    lambda s: s["entities"][0].update(start=-1),
    lambda s: s["entities"][0].update(end=1000),
    lambda s: s["entities"][0].update(text="autre"),
    lambda s: s["entities"].reverse(),
    lambda s: s["entities"].append(deepcopy(s["entities"][0])),
])
def test_schema_rejects_bad_annotations(change):
    row = sample()
    change(row)
    with pytest.raises(ValueError):
        validate_sample(row)


@pytest.mark.parametrize("content", ["", "\n", "{broken}\n", "null\n"])
def test_invalid_jsonl_fails(tmp_path, content):
    path = tmp_path / "bad.jsonl"
    path.write_text(content, encoding="utf-8")
    with pytest.raises(ValueError):
        load_dataset(path)


def test_duplicate_samples_rejected(tmp_path):
    path = tmp_path / "duplicates.jsonl"
    path.write_text((json.dumps(sample()) + "\n") * 2, encoding="utf-8")
    with pytest.raises(ValueError, match="ligne 2"):
        load_dataset(path)


def test_metrics_exact_and_wrong_label():
    row = sample()
    predictions = [prediction(row["entities"][0]), prediction(row["entities"][1], label="PERSONNE")]
    summary, errors = evaluate([row], [predictions])
    assert summary["task_a"]["global"] == scores(1, 1, 1)
    assert summary["task_a"]["by_label"]["LIEU"] == scores(0, 0, 1)
    assert summary["task_a"]["by_category"]["test"]["tp"] == 1
    assert errors[0]["overlap_diagnostics"][0]["reason"] == "wrong_label"
    assert summary["task_b"]["status"] == "not_evaluated"


def test_precision_recall_f1():
    result = scores(2, 1, 2)
    assert result["precision"] == pytest.approx(2 / 3)
    assert result["recall"] == .5
    assert result["f1"] == pytest.approx(4 / 7)


def test_empty_entities_and_false_positive():
    row = sample()
    extra = prediction(row["entities"][0])
    row["entities"] = []
    summary, errors = evaluate([row], [[]])
    assert summary["task_a"]["global"] == scores(0, 0, 0)
    assert not errors
    summary, errors = evaluate([row], [[extra]])
    assert summary["task_a"]["global"] == scores(0, 1, 0)
    assert errors[0]["false_positives"] == [extra]


def test_overlap_is_not_partial_credit_and_duplicate_is_fp():
    gold = sample()["entities"]
    matched, fps, fns = match_entities(gold, [prediction(gold[0], start=gold[0]["start"] + 1)])
    assert (len(matched), len(fps), len(fns)) == (0, 1, 2)
    matched, fps, fns = match_entities(gold, [prediction(gold[0])] * 2)
    assert (len(matched), len(fps), len(fns)) == (1, 1, 1)


def test_public_entities_are_expected_for_task_a():
    row = sample()
    summary, errors = evaluate([row], [[prediction(e) for e in row["entities"]]])
    assert summary["task_a"]["global"] == scores(2, 0, 0)
    assert not errors


def test_prediction_count_mismatch_fails():
    with pytest.raises(ValueError):
        evaluate([sample()], [])


def test_regex_with_ner_disabled_never_loads_model(monkeypatch):
    monkeypatch.setenv("ANONYMIS_NER_ENABLED", "false")
    monkeypatch.setattr("benchmark.engine.NerDetector.load", lambda _: pytest.fail("NER ne doit pas charger"))
    engine = BenchmarkEngine("regex")
    assert engine.ner is None
    assert engine.detect("Contact : exemple@example.org")[0]["label"] == "EMAIL"


@pytest.mark.parametrize("mode", ["ner", "hybrid"])
def test_ner_disabled_fails_explicitly(monkeypatch, mode):
    monkeypatch.setenv("ANONYMIS_NER_ENABLED", "false")
    with pytest.raises(ValueError, match="NER désactivé"):
        BenchmarkEngine(mode)


def test_hybrid_uses_production_merge(monkeypatch):
    from app.models.schemas import Entity
    from app.detectors.regex_detector import RegexDetector
    from app.services.entity_merger import merge_entities
    text = "Contact : exemple@example.org"
    fake = Entity(type="PERSONNE", start=10, end=17, score=.9, source="NER")
    # Adaptateur isolé : pas de chargement de torch ou du vrai modèle.
    engine = BenchmarkEngine.__new__(BenchmarkEngine)
    engine.mode = "hybrid"
    engine.regex = RegexDetector()
    class FakeNer:
        def detect(self, text):
            return [fake]
    engine.ner = FakeNer()
    expected = merge_entities(engine.regex.detect(text) + [fake])
    assert [(p["label"], p["start"], p["end"]) for p in engine.detect(text)] == [
        (e.type, e.start, e.end) for e in expected]


def test_missing_ner_model_has_no_regex_fallback(monkeypatch):
    import os
    monkeypatch.setenv("ANONYMIS_NER_ENABLED", "true")
    monkeypatch.setenv("ANONYMIS_ALLOW_DOWNLOAD", "true")
    monkeypatch.setitem(sys.modules, "torch", SimpleNamespace(
        manual_seed=lambda _: None, set_num_threads=lambda _: None,
        use_deterministic_algorithms=lambda _: None))
    def unavailable(detector):
        assert not detector.settings.allow_download
        assert os.environ["HF_HUB_OFFLINE"] == "1"
        raise OSError("Modèle absent du cache")
    monkeypatch.setattr("benchmark.engine.NerDetector.load", unavailable)
    with pytest.raises(OSError, match="absent du cache"):
        BenchmarkEngine("hybrid")


def test_ner_only_does_not_call_regex():
    from app.models.schemas import Entity
    engine = BenchmarkEngine.__new__(BenchmarkEngine)
    engine.mode = "ner"
    engine.regex = SimpleNamespace(detect=lambda _: pytest.fail("Regex appelée en mode ner"))
    entity = Entity(type="PERSONNE", start=0, end=4, source="NER", score=.9)
    engine.ner = SimpleNamespace(detect=lambda _: [entity, entity])
    assert len(engine.detect("Éléa")) == 1


def test_gold_overlap_and_offset_mismatch_rejected():
    row = sample()
    row["entities"][1].update(start=8, end=10, text=row["text"][8:10])
    with pytest.raises(ValueError, match="chevauchants"):
        validate_sample(row)
    row = sample()
    row["entities"][0]["start"] += 1
    with pytest.raises(ValueError, match="text"):
        validate_sample(row)


def test_markup_multiline_repeated_values_and_combining_accents():
    text, entities = compile_line("Note\n[[PERSONNE|E\u0301léa]] / [[PERSONNE|E\u0301léa]]")
    assert all(text[e["start"]:e["end"]] == e["text"] for e in entities)
    assert entities[0]["start"] != entities[1]["start"]


def test_reports_include_full_errors(tmp_path):
    row = sample()
    summary, errors = evaluate([row], [[]])
    summary.update(mode="regex", metadata={"dataset_sha256": "test"})
    write_reports(tmp_path, summary, errors, [])
    assert json.loads((tmp_path / "errors.json").read_text(encoding="utf-8"))[0]["text"] == row["text"]
    assert "non évaluée" in (tmp_path / "report.md").read_text(encoding="utf-8")
    assert (tmp_path / "predictions.json").exists()


def test_frozen_dataset_rebuild_and_no_old_samples():
    rows = load_dataset(DEFAULT_DATASET)
    assert len(rows) == 300
    assert build() == DEFAULT_DATASET.read_bytes()
    previous = json.loads((ROOT / "samples/test_cases.json").read_text(encoding="utf-8"))
    def normalize(text):
        return " ".join(text.casefold().split())
    assert not {normalize(s["text"]) for s in rows} & {normalize(s["text"]) for s in previous}
    manifest = json.loads((DEFAULT_DATASET.parent / "manifest_v1.json").read_text(encoding="utf-8"))
    assert hashlib.sha256(DEFAULT_DATASET.read_bytes()).hexdigest() == manifest["sha256"]
    assert all(not e["sensitive"] for s in rows if s["category"] == "hard_negative" for e in s["entities"])


def test_cli_validation_from_other_directory(tmp_path):
    result = subprocess.run([sys.executable, str(ROOT / "benchmark/run.py"), "--validate-only"],
                            cwd=tmp_path, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)["samples"] == 300
