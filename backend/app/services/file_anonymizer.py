from collections import defaultdict
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
import re
from zipfile import BadZipFile, ZIP_DEFLATED, ZipFile

import pymupdf
from docx import Document
from lxml import etree

from app.utils.text_utils import pseudonym_key

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
CT_NS = "http://schemas.openxmlformats.org/package/2006/content-types"
CP_NS = "http://schemas.openxmlformats.org/package/2006/metadata/core-properties"
DC_NS = "http://purl.org/dc/elements/1.1/"
EP_NS = "http://schemas.openxmlformats.org/officeDocument/2006/extended-properties"
NS = {"w": W_NS}
STORY_PART = re.compile(r"word/(?:document|header\d*|footer\d*|footnotes|endnotes)\.xml$")


class FileProcessingError(ValueError):
    pass


@dataclass(frozen=True)
class FileResult:
    content: bytes
    filename: str
    media_type: str
    entity_count: int
    warnings: tuple[str, ...]


class ReplacementContext:
    def __init__(self):
        self.counters = defaultdict(int)
        self.replacements = {}
        self.entity_count = 0

    def replacement(self, kind: str, value: str) -> str:
        key = pseudonym_key(kind, value)
        if key not in self.replacements:
            self.counters[kind] += 1
            self.replacements[key] = f"[{kind}_{self.counters[kind]}]"
        self.entity_count += 1
        return self.replacements[key]


def anonymize_file(filename: str, data: bytes, detect) -> FileResult:
    safe_name = Path(filename or "document").name
    suffix = Path(safe_name).suffix.lower()
    if suffix == ".docx":
        return _anonymize_docx(safe_name, data, detect)
    if suffix == ".pdf":
        return _anonymize_pdf(safe_name, data, detect)
    raise FileProcessingError("Format refusé. Seuls les fichiers DOCX et PDF sont acceptés.")


def _anonymize_docx(filename: str, data: bytes, detect) -> FileResult:
    if not data.startswith(b"PK"):
        raise FileProcessingError("Le fichier ne possède pas une signature DOCX valide.")
    try:
        source = ZipFile(BytesIO(data))
    except (BadZipFile, ValueError):
        raise FileProcessingError("Le document Word est corrompu ou non pris en charge.") from None

    with source:
        infos = source.infolist()
        names = {info.filename for info in infos}
        if len(names) != len(infos) or any(info.flag_bits & 1 for info in infos):
            raise FileProcessingError("L'archive DOCX contient des entrées dupliquées ou chiffrées.")
        if "[Content_Types].xml" not in names or "word/document.xml" not in names:
            raise FileProcessingError("Le fichier ne possède pas une structure DOCX valide.")
        if any(name.lower().endswith("vbaproject.bin") for name in names):
            raise FileProcessingError("Les documents contenant des macros sont refusés.")
        if any(name.startswith("word/embeddings/") for name in names):
            raise FileProcessingError("Les documents contenant des objets incorporés sont refusés.")
        total_size = sum(info.file_size for info in infos)
        compressed_size = sum(max(info.compress_size, 1) for info in infos)
        if len(infos) > 2_000 or total_size > 50_000_000 or total_size / compressed_size > 150:
            raise FileProcessingError("Archive DOCX anormalement volumineuse ou compressée.")
        try:
            Document(BytesIO(data))
        except Exception:
            raise FileProcessingError("Le document Word est corrompu ou non pris en charge.") from None

        context = ReplacementContext()
        warnings = []
        if any(name.startswith("word/media/") for name in names):
            warnings.append("Les textes présents dans les images ne sont pas analysés.")
        output = BytesIO()
        with ZipFile(output, "w", ZIP_DEFLATED) as target:
            for info in infos:
                name = info.filename
                if name == "docProps/custom.xml" or name.startswith("word/comments"):
                    continue
                content = source.read(name)
                if name.endswith(".xml") or name.endswith(".rels"):
                    content = _clean_docx_xml(name, content, detect, context)
                target.writestr(name, content)

    return FileResult(
        content=output.getvalue(),
        filename=f"{Path(filename).stem}_anonymise.docx",
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        entity_count=context.entity_count,
        warnings=tuple(warnings),
    )


def _clean_docx_xml(name: str, content: bytes, detect, context: ReplacementContext) -> bytes:
    try:
        root = etree.fromstring(content)
    except etree.XMLSyntaxError:
        raise FileProcessingError("Le document Word contient un XML invalide.") from None

    if STORY_PART.fullmatch(name):
        for paragraph in root.xpath(".//w:p", namespaces=NS):
            _replace_docx_paragraph(paragraph, detect, context)

    if name.startswith("word/"):
        for element in root.iter():
            for attribute in list(element.attrib):
                if attribute.startswith(f"{{{W_NS}}}rsid"):
                    del element.attrib[attribute]
        for marker in root.xpath(
            ".//w:commentRangeStart | .//w:commentRangeEnd | .//w:commentReference",
            namespaces=NS,
        ):
            marker.getparent().remove(marker)

    if name == "docProps/core.xml":
        for tag in (f"{{{DC_NS}}}creator", f"{{{CP_NS}}}lastModifiedBy", f"{{{CP_NS}}}lastPrinted"):
            for node in root.iter(tag):
                node.text = ""
    elif name == "docProps/app.xml":
        for tag in (f"{{{EP_NS}}}Company", f"{{{EP_NS}}}Manager"):
            for node in root.iter(tag):
                node.text = ""
    elif name.endswith(".rels"):
        for relation in list(root):
            relation_type = relation.get("Type", "").lower()
            if "comments" in relation_type or relation.get("TargetMode") == "External":
                root.remove(relation)
    elif name == "[Content_Types].xml":
        for item in list(root):
            if item.get("PartName", "").startswith("/word/comments"):
                root.remove(item)

    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


def _replace_docx_paragraph(paragraph, detect, context: ReplacementContext) -> None:
    nodes = paragraph.xpath(".//w:t", namespaces=NS)
    original_values = [node.text or "" for node in nodes]
    text = "".join(original_values)
    if not text:
        return
    entities = detect(text)
    offsets = []
    position = 0
    for value in original_values:
        offsets.append((position, position + len(value)))
        position += len(value)

    for entity in reversed(entities):
        replacement = context.replacement(entity.type, text[entity.start:entity.end])
        affected = [index for index, (start, end) in enumerate(offsets)
                    if entity.start < end and start < entity.end]
        if not affected:
            continue
        first, last = affected[0], affected[-1]
        first_start = offsets[first][0]
        last_start = offsets[last][0]
        prefix = (nodes[first].text or "")[:entity.start - first_start]
        suffix = (nodes[last].text or "")[entity.end - last_start:]
        nodes[first].text = prefix + replacement + (suffix if first == last else "")
        for index in affected[1:-1]:
            nodes[index].text = ""
        if last != first:
            nodes[last].text = suffix


def _anonymize_pdf(filename: str, data: bytes, detect) -> FileResult:
    if not data.startswith(b"%PDF-"):
        raise FileProcessingError("Le fichier ne possède pas une signature PDF valide.")
    try:
        document = pymupdf.open(stream=data, filetype="pdf")
    except Exception:
        raise FileProcessingError("Le document PDF est corrompu ou non pris en charge.") from None
    with document:
        if document.needs_pass:
            raise FileProcessingError("Les PDF chiffrés ou protégés sont refusés.")
        context = ReplacementContext()
        sensitive_values = set()
        warnings = []
        pages_with_text = 0
        for page_number, page in enumerate(document):
            text = page.get_text("text")
            if text.strip():
                pages_with_text += 1
            elif page.get_images(full=True):
                warnings.append(f"Page {page_number + 1} non analysée : OCR nécessaire.")
            rectangles = set()
            for entity in detect(text):
                value = text[entity.start:entity.end]
                replacement = context.replacement(entity.type, value)
                sensitive_values.add(value)
                matches = page.search_for(value)
                if not matches:
                    raise FileProcessingError(
                        "Une donnée détectée n'a pas pu être localisée visuellement dans le PDF."
                    )
                for rectangle in matches:
                    key = tuple(round(number, 3) for number in rectangle)
                    if key in rectangles:
                        continue
                    rectangles.add(key)
                    page.add_redact_annot(
                        rectangle,
                        text=replacement,
                        fontname="helv",
                        fontsize=max(5, min(9, rectangle.height * 0.65)),
                        fill=(1, 1, 1),
                        text_color=(0, 0, 0),
                        cross_out=False,
                    )
            if rectangles:
                page.apply_redactions(images=0, graphics=0, text=0)

        if pages_with_text == 0:
            raise FileProcessingError("Ce PDF ne contient pas de couche texte. Un module OCR est nécessaire.")
        document.scrub(
            attached_files=True,
            embedded_files=True,
            hidden_text=True,
            javascript=True,
            metadata=True,
            redactions=True,
            remove_links=True,
            thumbnails=True,
            xml_metadata=True,
        )
        output = document.tobytes(garbage=4, clean=True, deflate=True)

    with pymupdf.open(stream=output, filetype="pdf") as verification:
        remaining = "\n".join(page.get_text("text") for page in verification)
        if any(value in remaining for value in sensitive_values):
            raise FileProcessingError("La vérification finale du PDF anonymisé a échoué.")

    return FileResult(
        content=output,
        filename=f"{Path(filename).stem}_anonymise.pdf",
        media_type="application/pdf",
        entity_count=context.entity_count,
        warnings=tuple(dict.fromkeys(warnings)),
    )
