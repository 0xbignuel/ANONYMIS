import asyncio
from typing import get_args

import pytest

from app.context_config import ContextSettings as Settings
from app.context_main import create_app
from app.models.schemas import Entity, EntityType
from app.services.context_filter import ContextFilter, Verdict
from test_api import FakeNer, request


def person(text, name="Emmanuel Macron", offset=0):
    start = text.index(name, offset)
    return Entity(type="PERSONNE", start=start, end=start + len(name), source="NER", score=.99)


def configured(monkeypatch, decisions):
    service = ContextFilter(Settings())
    monkeypatch.setattr(service, "_request", lambda *args: Verdict.model_validate({"decisions": decisions}))
    return service


@pytest.mark.parametrize("action,masked", [("KEEP", False), ("MASK", True)])
def test_decisions(monkeypatch, action, masked):
    text = "Emmanuel Macron a le SIDA."
    entity = person(text)
    service = configured(monkeypatch, [{"id": 0, "action": action}])
    assert service.filter(text, [entity]) == ([entity] if masked else [])


@pytest.mark.parametrize("decisions", [[], [{"id": 99, "action": "KEEP"}],
    [{"id": 0, "action": "KEEP"}] * 2])
def test_invalid_ids_keep_protection(monkeypatch, decisions):
    text = "Emmanuel Macron est président."
    entities = [person(text)]
    service = configured(monkeypatch, decisions)
    assert service.filter(text, entities) == entities
    assert service.status == "fallback"


def test_unavailable_keeps_everything(monkeypatch):
    service = ContextFilter(Settings())
    def unavailable(*args):
        raise TimeoutError("private text")
    monkeypatch.setattr(service, "_request", unavailable)
    text = "Emmanuel Macron est président."
    entities = [person(text)]
    assert service.filter(text, entities) == entities
    assert service.status == "fallback"


def test_each_merged_entity_follows_its_llm_decision(monkeypatch):
    text = "Emmanuel Macron est président. Emmanuel Macron est malade. test@example.com"
    entities = [person(text), person(text, offset=20),
                Entity(type="EMAIL", start=text.index("test@"), end=len(text), source="REGEX", score=1)]
    service = configured(monkeypatch, [
        {"id": 0, "action": "KEEP"},
        {"id": 1, "action": "MASK"}, {"id": 2, "action": "KEEP"}])
    assert service.filter(text, entities) == [entities[1]]


def test_api_context_flow(monkeypatch):
    service = configured(monkeypatch, [{"id": 0, "action": "KEEP"}, {"id": 1, "action": "MASK"}])
    app = create_app(Settings(), ner=FakeNer(), context=service)
    text = "Emmanuel Ahiabor exerce une fonction publique. test@example.com"
    status, body = asyncio.run(request(app, "/api/anonymize", {"text": text}))
    assert status == 200
    assert body["anonymized_text"] == text.replace("test@example.com", "[EMAIL_1]")


@pytest.mark.parametrize("reasons,expected_status", [
    (["KEEP"], "ok"), ([], "fallback"),
    (["KEEP", "KEEP"], "fallback"), (["INVALID"], "fallback"),
    ([True], "fallback"), (["UNCERTAIN"], "fallback")])
@pytest.mark.parametrize("padding,context_size", [(0, 4096), (5000, 8192), (10000, 16384)])
def test_transport_is_local_bounded_and_structured(monkeypatch, reasons, expected_status,
                                                  padding, context_size):
    import json
    service = ContextFilter(Settings())
    class Response:
        def __enter__(self): return self
        def __exit__(self, *args): pass
        def geturl(self): return "http://127.0.0.1:11434/api/chat"
        def read(self, limit):
            assert limit == 262145
            return json.dumps({"done": True, "done_reason": "stop", "message": {
                "content": json.dumps(reasons)}}).encode()
    def open_request(request, timeout):
        assert request.full_url == "http://127.0.0.1:11434/api/chat"
        payload = json.loads(request.data)
        assert payload["stream"] is False and payload["think"] is False
        assert payload["format"]["type"] == "array"
        assert payload["format"]["minItems"] == payload["format"]["maxItems"] == 1
        assert payload["options"]["num_ctx"] == context_size
        assert payload["options"]["num_predict"] == 80
        assert json.loads(payload["messages"][1]["content"])["text"] == text
        candidate = json.loads(payload["messages"][1]["content"])["candidates"][0]
        assert candidate["source"] == "NER" and candidate["type"] == "PERSONNE"
        assert timeout == 60
        return Response()
    monkeypatch.setattr(service.opener, "open", open_request)
    text = "Emmanuel Macron est président." + "x" * padding
    entities = [person(text)]
    assert service.filter(text, entities) == ([] if expected_status == "ok" else entities)
    assert service.status == expected_status


def test_large_context_does_not_send_partial_text(monkeypatch):
    service = ContextFilter(Settings())
    def unexpected(*args):
        pytest.fail("Le texte ne doit pas être transmis")
    monkeypatch.setattr(service, "_request", unexpected)
    text = "Emmanuel Macron " + "x" * 12000
    entities = [person(text)]
    assert service.filter(text, entities) == entities
    assert service.status == "fallback"


@pytest.mark.parametrize("kind", get_args(EntityType))
@pytest.mark.parametrize("action", ["KEEP", "MASK"])
def test_every_entity_type_can_be_kept_or_masked(monkeypatch, kind, action):
    entity = Entity(type=kind, start=0, end=7, source="REGEX", score=1)
    service = configured(monkeypatch, [{"id": 0, "action": action}])
    assert service.filter("example", [entity]) == ([] if action == "KEEP" else [entity])
    assert service.status == "ok"


@pytest.mark.parametrize("route", ["/api/detect", "/api/anonymize", "/api/sessions"])
def test_llm_receives_fused_regex_candidates_without_resurrecting_overlap(monkeypatch, route):
    text = "Contact public : support@example.com"
    class OverlappingNer(FakeNer):
        def detect(self, text):
            start = text.index("example")
            return [Entity(type="ORGANISATION", start=start, end=start + 7, source="NER", score=.99)]
    service = ContextFilter(Settings())
    calls = []
    def decide(original, candidates):
        calls.append(candidates)
        assert original == text
        assert len(candidates) == 1
        identifier, entity = candidates[0]
        assert entity.source == "REGEX" and entity.type == "EMAIL"
        assert text[entity.start:entity.end] == "support@example.com"
        return Verdict.model_validate({"decisions": [{"id": identifier, "action": "KEEP"}]})
    monkeypatch.setattr(service, "_request", decide)
    app = create_app(Settings(), ner=OverlappingNer(), context=service)
    status, body = asyncio.run(request(app, route, {"text": text}))
    assert status == 200 and len(calls) == 1
    if route == "/api/detect":
        assert body["entities"] == []
    else:
        assert body["anonymized_text"] == text


def test_disabled_and_empty_inputs_do_not_call_llm(monkeypatch):
    service = ContextFilter(Settings(context_enabled=False))
    monkeypatch.setattr(service, "_request", lambda *args: pytest.fail("Unexpected LLM call"))
    entities = [person("Emmanuel Macron")]
    assert service.filter("Emmanuel Macron", entities) == entities
    assert service.status == "disabled"
    service = ContextFilter(Settings())
    monkeypatch.setattr(service, "_request", lambda *args: pytest.fail("Unexpected LLM call"))
    assert service.filter("Bonjour", []) == []
    assert service.status == "not_used"


def test_too_many_fused_candidates_keep_everything(monkeypatch):
    service = ContextFilter(Settings())
    monkeypatch.setattr(service, "_request", lambda *args: pytest.fail("Unexpected LLM call"))
    entities = [Entity(type="EMAIL", start=i * 2, end=i * 2 + 1, source="REGEX", score=1)
                for i in range(33)]
    assert service.filter("x " * 33, entities) == entities
    assert service.status == "fallback"


@pytest.mark.parametrize("action", ["KEEP", "MASK"])
def test_file_route_uses_the_same_final_decision(monkeypatch, action):
    from io import BytesIO
    from docx import Document
    service = configured(monkeypatch, [{"id": 0, "action": action}])
    app = create_app(Settings(ner_enabled=False), ner=FakeNer(), context=service)
    document = Document()
    document.add_paragraph("Contact : test@example.com")
    stream = BytesIO()
    document.save(stream)
    boundary = "context-file-boundary"
    body = (f"--{boundary}\r\n"
        'Content-Disposition: form-data; name="file"; filename="test.docx"\r\n'
        "Content-Type: application/vnd.openxmlformats-officedocument.wordprocessingml.document\r\n\r\n"
        ).encode() + stream.getvalue() + f"\r\n--{boundary}--\r\n".encode()
    status, output = asyncio.run(request(app, "/api/files/anonymize", raw=body,
        extra_headers={"content-type": f"multipart/form-data; boundary={boundary}"}))
    assert status == 200
    actual = Document(BytesIO(output)).paragraphs[0].text
    if action == "KEEP":
        assert actual == "Contact : test@example.com"
    else:
        import re
        assert re.fullmatch(r"Contact : \[EMAIL_[0-9a-f]{16}_1\]", actual)


def test_session_rehydrates_only_masked_candidates(monkeypatch):
    service = configured(monkeypatch, [{"id": 0, "action": "KEEP"}, {"id": 1, "action": "MASK"}])
    app = create_app(Settings(ner_enabled=False), ner=FakeNer(), context=service)
    text = "Public : support@example.com. Privé : patient@example.com."
    status, session = asyncio.run(request(app, "/api/sessions", {"text": text}))
    assert status == 200 and session["entity_count"] == 1
    assert "support@example.com" in session["anonymized_text"]
    assert "patient@example.com" not in session["anonymized_text"]
    status, restored = asyncio.run(request(app, "/api/rehydrate", {
        "session_id": session["session_id"], "text": session["anonymized_text"]}))
    assert status == 200 and restored["rehydrated_text"] == text
