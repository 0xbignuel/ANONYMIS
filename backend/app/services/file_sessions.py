"""Documents avec correspondances temporaires ; moteur historique inchangé."""
from html import escape
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import pymupdf

from app.models.schemas import Entity
from app.services.file_anonymizer import (
    FileResult, STORY_PART, _clean_docx_xml, anonymize_file,
)
from app.services.rehydration import MARKER


class SessionReplacements:
    def __init__(self, store, token, restore):
        self.store, self.token, self.restore = store, token, restore
        self.entity_count = 0
        self.unknown = 0

    def replacement(self, kind, value):
        if self.restore:
            result = self.store.rehydrate(self.token, value)
            self.unknown += int(result == value)
        else:
            entity = Entity(type=kind, source="REGEX", score=1, start=0, end=len(value))
            result = self.store.pseudonymize(value, [entity], self.token)["anonymized_text"]
        self.entity_count += 1
        return result


def marker_entities(text):
    return [Entity(type="AUTRE", source="REGEX", score=1, start=m.start(), end=m.end())
            for m in MARKER.finditer(text)]


def process_file(filename, data, detect, store, token=None, restore=False):
    # Validation, bornes ZIP et nettoyage des métadonnées du moteur existant.
    # Aucun remplacement historique : les marqueurs seront propres à la session.
    clean = anonymize_file(filename, data, lambda text: [])
    if restore:
        store.describe(token)  # Refus même si le document ne contient aucun marqueur.
    else:
        token = store.pseudonymize("", [])["session_id"]
    context = SessionReplacements(store, token, restore)
    detector = marker_entities if restore else detect
    try:
        if Path(filename).suffix.lower() == ".docx":
            output = BytesIO()
            with ZipFile(BytesIO(clean.content)) as source, ZipFile(output, "w", ZIP_DEFLATED) as target:
                for name in source.namelist():
                    content = source.read(name)
                    if STORY_PART.fullmatch(name):
                        content = _clean_docx_xml(name, content, detector, context)
                    target.writestr(name, content)
            content = output.getvalue()
            warnings = list(clean.warnings)
        else:
            paragraphs = []
            with pymupdf.open(stream=clean.content, filetype="pdf") as document:
                for page in document:
                    text = page.get_text()
                    # Un seul passage sur les positions originales, sans restauration récursive.
                    for entity in reversed(detector(text)):
                        replacement = context.replacement(entity.type, text[entity.start:entity.end])
                        text = text[:entity.start] + replacement + text[entity.end:]
                    paragraphs.append("<p>" + escape(text).replace("\n", "<br>") + "</p>")
            output = BytesIO()
            # Une police monospace évite les ligatures ff/fi qui modifieraient
            # les caractères des marqueurs lors de l'extraction du PDF.
            story = pymupdf.Story(html="".join(paragraphs), user_css="body { font-family: monospace; font-size: 11pt; } p { margin-bottom: 12pt; }")
            with pymupdf.DocumentWriter(output) as writer:
                story.write(writer, lambda *args: (pymupdf.Rect(0, 0, 595, 842), pymupdf.Rect(40, 40, 555, 802), None))
            content = output.getvalue()
            warnings = list(clean.warnings) + ["PDF reconstruit à partir du texte : mise en page, images et formulaires non conservés."]
        if context.unknown:
            warnings.append(f"{context.unknown} marqueur(s) inconnu(s) conservé(s) sans restauration.")
        suffix = Path(filename).suffix.lower()
        name = Path(filename).stem + ("_rehydrate" if restore else "_pseudonymise") + suffix
        metadata = store.describe(token)
        return FileResult(content, name, clean.media_type, context.entity_count, tuple(warnings)), metadata
    except Exception:
        if not restore:
            from contextlib import suppress
            with suppress(Exception):
                store.close(token)
        raise
