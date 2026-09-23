import asyncio
import json

import pytest

from app.config import Settings
from app.main import create_app
from app.models.schemas import Entity


class FakeNer:
    loaded = False
    loads = 0

    def load(self):
        self.loads += 1
        self.loaded = True

    def detect(self, text):
        name = "Emmanuel Ahiabor"
        start = text.find(name)
        return [] if start < 0 else [Entity(type="PERSONNE", start=start, end=start + len(name), source="NER", score=.95)]


# Client ASGI minimal : aucune dépendance de test HTTP supplémentaire.
async def request(app, path, payload=None, method=None, extra_headers=None, raw=None):
    body = raw if raw is not None else (json.dumps(payload).encode() if payload is not None else b"")
    headers = {"host": "127.0.0.1", "content-type": "application/json", **(extra_headers or {})}
    scope = {"type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1",
             "method": method or ("POST" if payload is not None or raw is not None else "GET"),
             "scheme": "http", "path": path, "raw_path": path.encode(), "query_string": b"",
             "root_path": "", "headers": [(k.encode(), v.encode()) for k, v in headers.items()],
             "client": ("127.0.0.1", 12345), "server": ("127.0.0.1", 8000)}
    sent = []
    delivered = False
    async def receive():
        nonlocal delivered
        if not delivered:
            delivered = True
            return {"type": "http.request", "body": body, "more_body": False}
        await asyncio.Event().wait()
    async def send(message):
        sent.append(message)
    await app(scope, receive, send)
    response = b"".join(item.get("body", b"") for item in sent)
    status = next(item["status"] for item in sent if item["type"] == "http.response.start")
    return status, json.loads(response) if response.startswith(b"{") else response


def call(path, payload=None, **options):
    return asyncio.run(request(create_app(Settings(ner_enabled=False)), path, payload, **options))


def test_health():
    assert call("/health") == (200, {"status": "ok", "model_loaded": False, "ner_enabled": False})


@pytest.mark.parametrize("text", ["", " \n\t", "a" * 20001, None, 123],
                         ids=["empty", "blank", "too-long", "null", "number"])
def test_invalid_text(text):
    status, result = call("/api/anonymize", {"text": text})
    assert status == 422
    assert set(result) == {"detail"}


def test_anonymize_and_detect():
    text = "Écris à test@example.com, au +228 92 34 56 78."
    status, result = call("/api/anonymize", {"text": text})
    assert status == 200
    assert result["anonymized_text"] == "Écris à [EMAIL_1], au [TELEPHONE_1]."
    assert result["original_text"] == text
    assert call("/api/detect", {"text": text})[1]["entities"][0]["value"] == "test@example.com"


def test_complete_flow_with_fake_ner_loaded_once():
    async def scenario():
        detector = FakeNer()
        app = create_app(Settings(), ner=detector)
        async with app.router.lifespan_context(app):
            assert (await request(app, "/health"))[1]["model_loaded"]
            for _ in range(2):
                status, result = await request(app, "/api/anonymize", {"text": "Je suis Emmanuel Ahiabor, test@example.com, +228 92 34 56 78."})
                assert status == 200
                assert result["anonymized_text"] == "Je suis [PERSONNE_1], [EMAIL_1], [TELEPHONE_1]."
        assert detector.loads == 1
    asyncio.run(scenario())


def test_no_demo_values():
    app = create_app(Settings(ner_enabled=False, demo_mode=False))
    status, result = asyncio.run(request(app, "/api/anonymize", {"text": "test@example.com"}))
    assert status == 200
    assert "original_text" not in result
    assert "value" not in result["entities"][0]


def test_security_and_bad_json():
    assert call("/api/anonymize", {"text": "test@example.com"}, extra_headers={"origin": "https://evil.example"})[0] == 403
    assert call("/api/anonymize", {"text": "hello"}, extra_headers={"content-type": "text/plain"})[0] == 415
    assert call("/health", extra_headers={"host": "evil.example"})[0] == 400
    assert call("/api/anonymize", raw=b'{"text":')[0] == 422
    assert call("/api/anonymize", raw=b"x" * 256001)[0] == 413


def test_allowed_extension_preflight():
    status, _ = call("/api/anonymize", method="OPTIONS", extra_headers={
        "origin": "chrome-extension://" + "a" * 32,
        "access-control-request-method": "POST", "access-control-request-headers": "content-type"})
    assert status == 200


def test_internal_error_does_not_echo_text(caplog):
    class FailingNer(FakeNer):
        def detect(self, text):
            raise RuntimeError(text)
    app = create_app(Settings(), ner=FailingNer())
    assert asyncio.run(request(app, "/api/anonymize", {"text": "secret"})) == (500, {"detail": "Erreur du moteur local."})
    assert "secret" not in caplog.text


def test_exact_limit_and_unicode():
    # json.dumps produit des échappements Unicode ; le corps reste dans la limite.
    text = "🙂" * 20000
    status, result = call("/api/anonymize", {"text": text})
    assert status == 200
    assert result["anonymized_text"] == text
    assert result["entities"] == []


def test_startup_failure_is_not_silently_ignored():
    class BrokenNer(FakeNer):
        def load(self):
            raise RuntimeError("Erreur tierce détaillée")
    async def scenario():
        app = create_app(Settings(), ner=BrokenNer())
        with pytest.raises(RuntimeError, match="Chargement NER impossible"):
            async with app.router.lifespan_context(app):
                pytest.fail("Le démarrage aurait dû échouer")
    asyncio.run(scenario())


def test_docx_upload_returns_anonymized_file():
    from io import BytesIO
    from docx import Document

    document = Document()
    document.add_paragraph("Contact : test@example.com")
    stream = BytesIO()
    document.save(stream)
    boundary = "anonymis-boundary"
    body = (
        f"--{boundary}\r\n"
        'Content-Disposition: form-data; name="file"; filename="dossier.docx"\r\n'
        "Content-Type: application/vnd.openxmlformats-officedocument.wordprocessingml.document\r\n\r\n"
    ).encode() + stream.getvalue() + f"\r\n--{boundary}--\r\n".encode()
    status, output = call("/api/files/anonymize", raw=body, extra_headers={
        "content-type": f"multipart/form-data; boundary={boundary}",
    })
    assert status == 200
    anonymized = Document(BytesIO(output))
    assert anonymized.paragraphs[0].text == "Contact : [EMAIL_1]"
