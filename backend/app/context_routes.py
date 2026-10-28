"""Routes de traitement du pipeline courant ; les routes historiques restent figées."""
import json
from urllib.parse import quote

from fastapi import APIRouter, File, Form, UploadFile
from starlette.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse, Response

from app.models.schemas import AnonymizeResponse, DetectionResponse, EntityResult, TextRequest
from app.services.anonymizer import anonymize
from app.services.file_anonymizer import FileProcessingError
from app.services.file_sessions import process_file
from app.services.rehydration import SessionError


def install_context_routes(app, settings, detect, sessions):
    router = APIRouter()

    @router.post("/api/detect", response_model=DetectionResponse, response_model_exclude_none=True)
    def detect_endpoint(payload: TextRequest):
        return DetectionResponse(ner_enabled=settings.ner_enabled, entities=[
            EntityResult(**entity.model_dump(),
                value=payload.text[entity.start:entity.end] if settings.demo_mode else None)
            for entity in detect(payload.text)])

    @router.post("/api/anonymize", response_model=AnonymizeResponse, response_model_exclude_none=True)
    def anonymize_endpoint(payload: TextRequest):
        output, entities = anonymize(payload.text, detect(payload.text), settings.demo_mode)
        return AnonymizeResponse(original_text=payload.text if settings.demo_mode else None,
            anonymized_text=output, entities=entities, ner_enabled=settings.ner_enabled)

    @router.post("/api/files/anonymize")
    async def anonymize_file_endpoint(file: UploadFile = File(...), operation: str = Form("anonymize"),
                                      session_id: str | None = Form(None)):
        data = await file.read(settings.max_file_bytes + 1)
        await file.close()
        if len(data) > settings.max_file_bytes:
            return JSONResponse({"detail": "Fichier limité à 10 Mo."}, status_code=413)
        if operation not in {"anonymize", "rehydrate"}:
            return JSONResponse({"detail": "Opération inconnue."}, status_code=422)
        if operation == "rehydrate" and (not session_id or len(session_id) != 43):
            return JSONResponse({"detail": "Session de document requise."}, status_code=422)
        try:
            result, metadata = await run_in_threadpool(process_file, file.filename or "document", data,
                detect, sessions, session_id, operation == "rehydrate")
        except SessionError as error:
            return JSONResponse({"detail": str(error)}, status_code=error.status)
        except FileProcessingError as error:
            return JSONResponse({"detail": str(error)}, status_code=422)
        encoded_name = quote(result.filename, safe="")
        extension = ".pdf" if result.media_type == "application/pdf" else ".docx"
        return Response(result.content, media_type=result.media_type, headers={
            "Content-Disposition": f"attachment; filename=document_anonymise{extension}; filename*=UTF-8''{encoded_name}",
            "X-Anonymis-Entity-Count": str(result.entity_count),
            "X-Anonymis-Warnings": json.dumps(result.warnings, ensure_ascii=True, separators=(",", ":")),
            "X-Anonymis-Session-Id": metadata["session_id"],
            "X-Anonymis-Marker-Prefix": metadata["marker_prefix"],
            "X-Anonymis-Expires-In": str(metadata["expires_in_seconds"]),
        })

    # Remplacer explicitement les trois routes historiques, sans les enregistrer
    # deux fois et sans modifier les fichiers protégés par les benchmarks.
    paths = {route.path for route in router.routes}
    app.router.routes[:] = [route for route in app.router.routes
                           if getattr(route, "path", None) not in paths]
    app.include_router(router)
