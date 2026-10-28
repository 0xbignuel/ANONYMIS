import asyncio
from io import BytesIO

from docx import Document
import pymupdf
import pytest

from app.context_config import ContextSettings
from app.context_main import create_app
from app.services.file_sessions import process_file
from app.services.rehydration import MARKER, RehydrationStore, SessionError
from test_api import FakeNer, request
from test_file_anonymizer import detect, make_docx, make_pdf


def docx_text(content):
    doc = Document(BytesIO(content))
    return ([p.text for p in doc.paragraphs], doc.tables[0].cell(0, 0).text,
            doc.sections[0].header.paragraphs[0].text)


def test_docx_roundtrip_runs_tables_header_and_response_text():
    store = RehydrationStore()
    source = make_docx()
    masked, session = process_file("test.docx", source, detect, store)
    values = docx_text(masked.content)
    assert values[0][0].split(": ")[1] == values[0][1].split(": ")[1]
    assert "test@example.com" not in str(values)
    restored, _ = process_file("answer.docx", masked.content, detect, store, session["session_id"], True)
    assert docx_text(restored.content) == docx_text(source)
    marker = MARKER.search(values[0][0])[0]
    assert store.rehydrate(session["session_id"], "Bonjour " + marker) == "Bonjour test@example.com"
    assert "test@example.com" in str(docx_text(source))
    assert Document(BytesIO(restored.content)).core_properties.author in (None, "")


def test_pdf_roundtrip_and_readable_full_markers():
    store = RehydrationStore()
    masked, session = process_file("test.pdf", make_pdf("Contact: test@example.com"), detect, store)
    with pymupdf.open(stream=masked.content, filetype="pdf") as document:
        text = "".join(page.get_text() for page in document)
        assert "test@example.com" not in text
        assert MARKER.search(text)
    restored, _ = process_file("answer.pdf", masked.content, detect, store, session["session_id"], True)
    with pymupdf.open(stream=restored.content, filetype="pdf") as document:
        assert "test@example.com" in "".join(page.get_text() for page in document)


def test_pdf_multiple_pages_keep_all_markers(monkeypatch):
    monkeypatch.setattr("app.services.rehydration.token_hex", lambda size: "ffff001122334455")
    source = pymupdf.open()
    for _ in range(3):
        page = source.new_page()
        page.insert_text((50, 50), "Contact: test@example.com\n" * 35)
    data = source.tobytes()
    source.close()
    store = RehydrationStore()
    masked, session = process_file("long.pdf", data, detect, store)
    with pymupdf.open(stream=masked.content, filetype="pdf") as document:
        text = "".join(page.get_text() for page in document)
        assert len(list(MARKER.finditer(text))) == 105
    restored, _ = process_file("reply.pdf", masked.content, detect, store, session["session_id"], True)
    with pymupdf.open(stream=restored.content, filetype="pdf") as document:
        assert "".join(page.get_text() for page in document).count("test@example.com") == 105


def test_docx_rehydration_does_not_restore_recursively():
    from app.models.schemas import Entity
    store = RehydrationStore()
    first = store.pseudonymize("secret", [Entity(type="AUTRE", source="NER", start=0, end=6, score=1)])
    token = first["session_id"]
    # Construire une correspondance dont la valeur originale ressemble elle-même
    # à un marqueur connu : elle ne doit pas être interprétée une seconde fois.
    second_marker = f'[AUTRE_{first["marker_prefix"]}_2]'
    store.sessions[token].originals[second_marker] = first["anonymized_text"]
    document = Document()
    document.add_paragraph(second_marker)
    stream = BytesIO()
    document.save(stream)
    restored, _ = process_file("reply.docx", stream.getvalue(), detect, store, token, True)
    assert Document(BytesIO(restored.content)).paragraphs[0].text == first["anonymized_text"]


def test_unknown_session_and_unknown_marker_are_not_guessed():
    store = RehydrationStore()
    masked, session = process_file("test.docx", make_docx(), detect, store)
    other = store.pseudonymize("", [])["session_id"]
    result, _ = process_file("answer.docx", masked.content, detect, store, other, True)
    assert docx_text(result.content) == docx_text(masked.content)
    assert any("inconnu" in warning for warning in result.warnings)
    store.close(session["session_id"])
    with pytest.raises(SessionError):
        process_file("answer.docx", masked.content, detect, store, session["session_id"], True)


def test_failed_document_does_not_leave_a_new_session():
    store = RehydrationStore()
    def broken(text):
        raise ValueError("test failure")
    with pytest.raises(ValueError):
        process_file("test.docx", make_docx(), broken, store)
    assert not store.sessions


def multipart(content, operation="anonymize", token=None):
    boundary = "file-session-test"
    body = bytearray()
    for name, value in {"operation": operation, **({"session_id": token} if token else {})}.items():
        body.extend(f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'.encode())
    body.extend(f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="test.docx"\r\nContent-Type: application/octet-stream\r\n\r\n'.encode())
    body.extend(content)
    body.extend(f"\r\n--{boundary}--\r\n".encode())
    return bytes(body), {"content-type": f"multipart/form-data; boundary={boundary}"}


def test_http_file_session_roundtrip():
    app = create_app(ContextSettings(context_enabled=False), ner=FakeNer())
    captured = {}
    async def wrapper(scope, receive, send):
        async def capture(message):
            if message["type"] == "http.response.start":
                captured.update({k.decode(): v.decode() for k, v in message["headers"]})
            await send(message)
        await app(scope, receive, capture)
    raw, headers = multipart(make_docx())
    status, output = asyncio.run(request(wrapper, "/api/files/anonymize", raw=raw, extra_headers=headers))
    assert status == 200
    token = captured["x-anonymis-session-id"]
    assert token.encode() not in output
    raw, headers = multipart(output, "rehydrate", token)
    status, restored = asyncio.run(request(wrapper, "/api/files/anonymize", raw=raw, extra_headers=headers))
    assert status == 200
    assert "test@example.com" in str(docx_text(restored))


def test_http_restoration_requires_session():
    app = create_app(ContextSettings(context_enabled=False), ner=FakeNer())
    raw, headers = multipart(make_docx(), "rehydrate")
    status, _ = asyncio.run(request(app, "/api/files/anonymize", raw=raw, extra_headers=headers))
    assert status == 422
