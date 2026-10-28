import asyncio
from pathlib import Path

from app.context_config import ContextSettings
from app.context_main import create_app
from app.services.context_filter import ContextFilter, Verdict
from scripts.evaluate_context_corpus import evaluate, load_cases
from test_api import FakeNer, request


def test_corpus_annotations_and_partitions():
    cases = load_cases(Path("datasets/context_v1/cases.jsonl"))
    assert len(cases) == 24
    assert {c["split"] for c in cases} == {"dev", "evaluation"}
    assert {e["action"] for c in cases for e in c["entities"]} == {"MASK", "KEEP"}


def test_fallback_is_not_semantic_success(monkeypatch):
    cases = load_cases(Path("datasets/context_v1/cases.jsonl"))
    service = ContextFilter(ContextSettings())
    def unavailable(*args):
        raise TimeoutError("must not appear")
    monkeypatch.setattr(service, "_request", unavailable)
    report = evaluate(cases, service)
    assert report["technical_failures"] == 24
    assert not any(row["passed"] for row in report["results"])
    assert all(count["leaks"] == 0 for count in report["by_category"].values())
    assert sum(c["unnecessary_masks"] for c in report["by_category"].values()) > 0
    assert "must not appear" not in str(report)
    assert "text" not in str(report)


def test_local_inspection_lists_keep_without_original_values(monkeypatch):
    service = ContextFilter(ContextSettings())
    monkeypatch.setattr(service, "_request", lambda *args: Verdict.model_validate(
        {"decisions": [{"id": 0, "action": "KEEP"}]}))
    app = create_app(ContextSettings(), ner=FakeNer(), context=service)
    status, body = asyncio.run(request(app, "/api/context/inspect", {"text": "a@example.com"}))
    assert status == 200 and body["status"] == "ok"
    assert body["entities"][0]["action"] == "KEEP"
    assert "a@example.com" not in str(body)
    assert "value" not in body["entities"][0]


def test_inspection_rejects_page_origin():
    app = create_app(ContextSettings(), ner=FakeNer())
    status, _ = asyncio.run(request(app, "/api/context/inspect", {"text": "a@example.com"},
                                   extra_headers={"origin": "https://chatgpt.com"}))
    assert status == 403
