"""Pipeline contextuel partagé par les routes texte, fichiers et sessions."""
import asyncio
from contextlib import asynccontextmanager, suppress

from app.context_config import ContextSettings
from app.context_routes import install_context_routes
from app.detectors.ner_detector import NerDetector
from app.main import create_app as create_base_app
from app.services.context_filter import ContextFilter
from app.detectors.regex_detector import RegexDetector
from app.services.entity_merger import merge_entities
from app.session_routes import session_router
from app.services.rehydration import RehydrationStore
from app.models.schemas import TextRequest


def create_app(settings=None, ner=None, context=None):
    settings = settings or ContextSettings()
    context = context if context is not None else ContextFilter(settings)
    detector = ner if ner is not None else NerDetector(settings)
    regex = RegexDetector()

    def detect(text):
        candidates = merge_entities(regex.detect(text) + detector.detect(text))
        return context.filter(text, candidates)

    app = create_base_app(settings, ner=detector)
    sessions = RehydrationStore()
    install_context_routes(app, settings, detect, sessions)
    for middleware in app.user_middleware:
        if "expose_headers" in middleware.kwargs:
            middleware.kwargs["expose_headers"] = [*middleware.kwargs["expose_headers"],
                "X-Anonymis-Session-Id", "X-Anonymis-Marker-Prefix", "X-Anonymis-Expires-In"]
    app.include_router(session_router(detect, sessions, settings.ner_enabled))

    base_lifespan = app.router.lifespan_context

    @asynccontextmanager
    async def lifespan(app):
        async with base_lifespan(app):
            async def cleanup():
                while True:
                    await asyncio.sleep(30)
                    sessions.purge()

            task = asyncio.create_task(cleanup())
            try:
                yield
            finally:
                task.cancel()
                with suppress(asyncio.CancelledError):
                    await task
                sessions.clear()

    app.router.lifespan_context = lifespan

    @app.get("/api/context/status")
    def context_status():
        return {"enabled": settings.context_enabled, "model": settings.context_model,
                "last_result": context.status}

    @app.post("/api/context/inspect")
    def inspect_context(payload: TextRequest):
        candidates = merge_entities(regex.detect(payload.text) + detector.detect(payload.text))
        result = context.inspect(payload.text, candidates)
        return {"status": result.status, "entities": [
            {"type": entity.type, "source": entity.source, "start": entity.start,
             "end": entity.end, "action": action}
            for entity, action in zip(candidates, result.actions)]}

    return app


app = create_app()
