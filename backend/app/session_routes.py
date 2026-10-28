"""Parcours local explicite, indépendant de l'anonymisation historique."""
from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from app.models.schemas import TextRequest
from app.services.rehydration import RehydrationStore, SessionError


class SessionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)
    session_id: str = Field(min_length=43, max_length=43, pattern=r"^[A-Za-z0-9_-]+$")


class SessionTextRequest(TextRequest, SessionRequest):
    pass


def session_router(detect, store=None, ner_enabled=True):
    store = store if store is not None else RehydrationStore()
    router = APIRouter(tags=["Sessions locales"])

    def execute(operation):
        try:
            return operation()
        except SessionError as error:
            return JSONResponse({"detail": str(error)}, status_code=error.status)

    def pseudonymize(payload, token=None):
        result = store.pseudonymize(payload.text, detect(payload.text), token)
        return {**result, "ner_enabled": ner_enabled}

    @router.post("/api/sessions")
    def create_session(payload: TextRequest):
        return execute(lambda: pseudonymize(payload))

    @router.post("/api/sessions/anonymize")
    def anonymize_in_session(payload: SessionTextRequest):
        return execute(lambda: pseudonymize(payload, payload.session_id))

    @router.post("/api/rehydrate")
    def rehydrate(payload: SessionTextRequest):
        return execute(lambda: {"rehydrated_text": store.rehydrate(payload.session_id, payload.text)})

    @router.post("/api/sessions/close")
    def close_session(payload: SessionRequest):
        def close():
            store.close(payload.session_id)
            return {"closed": True}
        return execute(close)

    return router
