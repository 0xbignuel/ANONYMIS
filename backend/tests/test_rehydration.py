import asyncio

import pytest

from app.context_config import ContextSettings
from app.context_main import create_app
from app.models.schemas import Entity
from app.services.rehydration import RehydrationStore, SessionError
from test_api import FakeNer, request


def email(text):
    return [Entity(type="EMAIL", start=0, end=len(text), source="REGEX", score=1)]


def test_round_trip_stable_markers_and_exact_originals():
    store = RehydrationStore()
    first = store.pseudonymize("Afi@example.com", email("Afi@example.com"))
    token = first["session_id"]
    marker = first["anonymized_text"]
    assert store.pseudonymize("Afi@example.com", email("Afi@example.com"), token)["anonymized_text"] == marker
    second = store.pseudonymize("afi@example.com", email("afi@example.com"), token)
    assert second["anonymized_text"] != marker
    assert store.rehydrate(token, f"Bonjour {marker}, {second['anonymized_text']}") == "Bonjour Afi@example.com, afi@example.com"


def test_sessions_cannot_restore_each_others_markers():
    store = RehydrationStore()
    first = store.pseudonymize("afi@example.com", email("afi@example.com"))
    second = store.pseudonymize("kofi@example.com", email("kofi@example.com"))
    assert store.rehydrate(second["session_id"], first["anonymized_text"]) == first["anonymized_text"]
    unknown = "[EMAIL_1234567890abcdef_999] [EMAIL_1] [email_1]"
    assert store.rehydrate(first["session_id"], unknown) == unknown


def test_expiration_is_fixed_and_clears_originals():
    now = [0]
    store = RehydrationStore(clock=lambda: now[0])
    result = store.pseudonymize("a@example.com", email("a@example.com"))
    now[0] = 1799
    store.rehydrate(result["session_id"], result["anonymized_text"])
    now[0] = 1800
    with pytest.raises(SessionError, match="expirée"):
        store.rehydrate(result["session_id"], result["anonymized_text"])
    assert store.sessions == {}


def test_close_forgets_the_mapping():
    store = RehydrationStore()
    result = store.pseudonymize("a@example.com", email("a@example.com"))
    store.close(result["session_id"])
    assert not store.sessions
    with pytest.raises(SessionError):
        store.rehydrate(result["session_id"], result["anonymized_text"])


def test_purge_removes_expired_sessions_without_rehydration():
    now = [0]
    store = RehydrationStore(clock=lambda: now[0])
    first = store.pseudonymize("a@example.com", email("a@example.com"))
    now[0] = 900
    second = store.pseudonymize("b@example.com", email("b@example.com"))
    now[0] = 1800
    store.purge()
    assert first["session_id"] not in store.sessions
    assert store.rehydrate(second["session_id"], second["anonymized_text"]) == "b@example.com"


def test_server_shutdown_clears_sessions(monkeypatch):
    store = RehydrationStore()
    monkeypatch.setattr("app.context_main.RehydrationStore", lambda: store)
    async def scenario():
        app = create_app(ContextSettings(ner_enabled=False, context_enabled=False))
        async with app.router.lifespan_context(app):
            assert (await request(app, "/api/sessions", {"text": "a@example.com"}))[0] == 200
            assert len(store.sessions) == 1
        assert store.sessions == {}
    asyncio.run(scenario())


def test_rehydration_is_single_pass():
    store = RehydrationStore()
    first = store.pseudonymize("a@example.com", email("a@example.com"))
    # Une valeur originale peut ressembler à un marqueur d'une autre session.
    text = "[EMAIL_1234567890abcdef_1]"
    other = store.pseudonymize(text, email(text), first["session_id"])
    assert store.rehydrate(first["session_id"], other["anonymized_text"]) == text
    with pytest.raises(SessionError):
        store.pseudonymize(first["anonymized_text"], [], first["session_id"])


def test_capacity_failure_keeps_previous_mapping_intact():
    store = RehydrationStore()
    store.max_entities = 1
    first = store.pseudonymize("a@example.com", email("a@example.com"))
    with pytest.raises(SessionError) as error:
        store.pseudonymize("b@example.com", email("b@example.com"), first["session_id"])
    assert error.value.status == 413
    assert store.rehydrate(first["session_id"], first["anonymized_text"]) == "a@example.com"
    store.max_sessions = 1
    with pytest.raises(SessionError) as error:
        store.pseudonymize("b@example.com", email("b@example.com"))
    assert error.value.status == 429


def test_api_full_conversation_and_close():
    async def scenario():
        app = create_app(ContextSettings(context_enabled=False, demo_mode=False), ner=FakeNer())
        original = "Écris à Emmanuel Ahiabor : afi@example.com."
        async with app.router.lifespan_context(app):
            status, first = await request(app, "/api/sessions", {"text": original})
            assert status == 200
            assert "Emmanuel Ahiabor" not in str(first) and "afi@example.com" not in str(first)
            assert set(first) == {"session_id", "anonymized_text", "expires_in_seconds",
                                  "entity_count", "marker_prefix", "ner_enabled"}
            token = first["session_id"]
            status, second = await request(app, "/api/sessions/anonymize", {
                "session_id": token, "text": "afi@example.com"})
            assert status == 200
            assert second["anonymized_text"] in first["anonymized_text"]
            # Réponse IA simulée ; aucun appel à un fournisseur externe.
            answer = "Voici votre message : " + first["anonymized_text"]
            status, restored = await request(app, "/api/rehydrate", {"session_id": token, "text": answer})
            assert (status, restored) == (200, {"rehydrated_text": "Voici votre message : " + original})
            assert (await request(app, "/api/sessions/close", {"session_id": token}))[1] == {"closed": True}
            assert (await request(app, "/api/rehydrate", {"session_id": token, "text": answer}))[0] == 404
    asyncio.run(scenario())


def test_api_invalid_token_does_not_leak_originals():
    app = create_app(ContextSettings(ner_enabled=False, context_enabled=False))
    for token, expected in [("x" * 43, 404), ("short", 422)]:
        status, body = asyncio.run(request(app, "/api/rehydrate", {"session_id": token, "text": "secret"}))
        assert status == expected
        assert "secret" not in str(body)
