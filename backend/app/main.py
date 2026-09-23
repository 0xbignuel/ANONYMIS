from contextlib import asynccontextmanager
import json
from urllib.parse import quote

from fastapi import FastAPI, File, Request, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response
from starlette.middleware.trustedhost import TrustedHostMiddleware

from app.config import Settings
from app.detectors.ner_detector import NerDetector
from app.detectors.regex_detector import RegexDetector
from app.models.schemas import AnonymizeResponse, DetectionResponse, EntityResult, TextRequest
from app.services.anonymizer import anonymize
from app.services.entity_merger import merge_entities
from app.services.file_anonymizer import FileProcessingError, anonymize_file

ORIGIN_PATTERN = r"(?:chrome-extension://[a-p]{32}|http://(?:localhost|127\.0\.0\.1)(?::[0-9]+)?)"


class BodyLimitMiddleware:
    """Borne le corps avant le parsing JSON, y compris sans Content-Length."""
    def __init__(self, app, json_limit: int, file_limit: int):
        self.app, self.json_limit, self.file_limit = app, json_limit, file_limit

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        limit = self.file_limit if scope.get("path") == "/api/files/anonymize" else self.json_limit
        body = bytearray()
        while True:
            message = await receive()
            if message["type"] == "http.disconnect":
                return
            body.extend(message.get("body", b""))
            if len(body) > limit:
                return await JSONResponse({"detail": "Requête trop volumineuse."}, status_code=413)(scope, receive, send)
            if not message.get("more_body", False):
                break
        async def replay():
            return {"type": "http.request", "body": bytes(body), "more_body": False}
        await self.app(scope, replay, send)


def create_app(settings: Settings | None = None, ner=None) -> FastAPI:
    settings = settings or Settings()
    detector = ner if ner is not None else NerDetector(settings)
    regex = RegexDetector()

    @asynccontextmanager
    async def lifespan(app):
        try:
            detector.load()
        except Exception:
            # Aucune trace d'exception tierce susceptible de contenir des données.
            raise RuntimeError("Chargement NER impossible. Télécharger le modèle ou désactiver explicitement le NER.") from None
        yield

    app = FastAPI(title="Anonymis — moteur local", lifespan=lifespan)
    app.add_middleware(BodyLimitMiddleware, json_limit=settings.max_body_bytes,
                       file_limit=settings.max_file_bytes + 100_000)
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "[::1]"])
    app.add_middleware(CORSMiddleware, allow_origin_regex=ORIGIN_PATTERN,
                       allow_methods=["GET", "POST"], allow_headers=["Content-Type"],
                       expose_headers=["Content-Disposition", "X-Anonymis-Entity-Count",
                                       "X-Anonymis-Warnings"], allow_credentials=False)

    @app.middleware("http")
    async def local_requests(request: Request, call_next):
        import re
        origin = request.headers.get("origin")
        if origin and not re.fullmatch(ORIGIN_PATTERN, origin):
            return JSONResponse({"detail": "Origine non autorisée."}, status_code=403)
        if request.method == "POST":
            content_type = request.headers.get("content-type", "").split(";")[0].strip().lower()
            expected = "multipart/form-data" if request.url.path == "/api/files/anonymize" else "application/json"
            if content_type != expected:
                return JSONResponse({"detail": f"Content-Type {expected} requis."}, status_code=415)
        try:
            response = await call_next(request)
        except Exception:
            response = JSONResponse({"detail": "Erreur du moteur local."}, status_code=500)
        response.headers["Cache-Control"] = "no-store"
        return response

    @app.exception_handler(RequestValidationError)
    async def invalid_request(request: Request, exc: RequestValidationError):
        # Ne pas retourner exc.errors() : Pydantic y inclut les données d'entrée.
        return JSONResponse({"detail": "Texte requis, non vide, limité à 20 000 caractères ; JSON valide attendu."}, status_code=422)

    @app.get("/health")
    def health():
        return {"status": "ok", "model_loaded": detector.loaded, "ner_enabled": settings.ner_enabled}

    def detect(text):
            # Mode combiné conservé pour réactivation :
            return merge_entities(regex.detect(text) + detector.detect(text))
        #return merge_entities(detector.detect(text))

    @app.post("/api/detect", response_model=DetectionResponse, response_model_exclude_none=True)
    def detect_endpoint(payload: TextRequest):
        return DetectionResponse(ner_enabled=settings.ner_enabled, entities=[
            EntityResult(**entity.model_dump(), value=payload.text[entity.start:entity.end] if settings.demo_mode else None)
            for entity in detect(payload.text)])

    @app.post("/api/anonymize", response_model=AnonymizeResponse, response_model_exclude_none=True)
    def anonymize_endpoint(payload: TextRequest):
        output, entities = anonymize(payload.text, detect(payload.text), settings.demo_mode)
        return AnonymizeResponse(original_text=payload.text if settings.demo_mode else None,
                                 anonymized_text=output, entities=entities, ner_enabled=settings.ner_enabled)

    @app.post("/api/files/anonymize")
    async def anonymize_file_endpoint(file: UploadFile = File(...)):
        data = await file.read(settings.max_file_bytes + 1)
        await file.close()
        if len(data) > settings.max_file_bytes:
            return JSONResponse({"detail": "Fichier limité à 10 Mo."}, status_code=413)
        try:
            result = anonymize_file(file.filename or "document", data, detect)
        except FileProcessingError as error:
            return JSONResponse({"detail": str(error)}, status_code=422)
        encoded_name = quote(result.filename, safe="")
        headers = {
            "Content-Disposition": f"attachment; filename=document_anonymise{'.pdf' if result.media_type == 'application/pdf' else '.docx'}; filename*=UTF-8''{encoded_name}",
            "X-Anonymis-Entity-Count": str(result.entity_count),
            "X-Anonymis-Warnings": json.dumps(result.warnings, ensure_ascii=True, separators=(",", ":")),
        }
        return Response(result.content, media_type=result.media_type, headers=headers)

    return app


app = create_app()
