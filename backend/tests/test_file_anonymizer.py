from io import BytesIO
from zipfile import ZipFile

import pymupdf
import pytest
from docx import Document

from app.detectors.regex_detector import RegexDetector
from app.services.entity_merger import merge_entities
from app.services.file_anonymizer import FileProcessingError, anonymize_file


def detect(text):
    return merge_entities(RegexDetector().detect(text))


def make_docx() -> bytes:
    stream = BytesIO()
    document = Document()
    document.core_properties.author = "Auteur privé"
    document.add_paragraph("Contact : test@example.com")
    document.add_paragraph("Même contact : test@example.com")
    table = document.add_table(rows=1, cols=1)
    table.cell(0, 0).text = "CNI : TG-123456789"
    document.sections[0].header.paragraphs[0].text = "Téléphone : +228 92 34 56 78"
    document.save(stream)
    return stream.getvalue()


def make_pdf(text: str | None = None) -> bytes:
    document = pymupdf.open()
    page = document.new_page()
    if text:
        page.insert_text((72, 72), text)
    document.set_metadata({"author": "Auteur privé", "title": "Dossier privé"})
    content = document.tobytes()
    document.close()
    return content


def test_docx_anonymization_preserves_structure_and_scrubs_metadata():
    source = make_docx()
    result = anonymize_file("dossier.docx", source, detect)
    assert result.filename == "dossier_anonymise.docx"
    assert result.entity_count == 4

    document = Document(BytesIO(result.content))
    paragraphs = [paragraph.text for paragraph in document.paragraphs]
    assert paragraphs == ["Contact : [EMAIL_1]", "Même contact : [EMAIL_1]"]
    assert document.tables[0].cell(0, 0).text == "CNI : [NUMERO_CNI_1]"
    assert document.sections[0].header.paragraphs[0].text == "Téléphone : [TELEPHONE_1]"
    assert document.core_properties.author in (None, "")
    with ZipFile(BytesIO(result.content)) as archive:
        assert "test@example.com" not in archive.read("word/document.xml").decode()


def test_pdf_anonymization_removes_original_text_and_metadata():
    result = anonymize_file("dossier.pdf", make_pdf("Contact: test@example.com"), detect)
    assert result.filename == "dossier_anonymise.pdf"
    assert result.entity_count == 1
    with pymupdf.open(stream=result.content, filetype="pdf") as document:
        text = "\n".join(page.get_text() for page in document)
        assert "test@example.com" not in text
        assert document.metadata.get("author", "") == ""


@pytest.mark.parametrize(("name", "content", "message"), [
    ("archive.zip", b"PK-invalid", "Seuls les fichiers DOCX et PDF"),
    ("faux.docx", b"pas un zip", "signature DOCX"),
    ("faux.pdf", b"pas un pdf", "signature PDF"),
])
def test_invalid_files_are_rejected(name, content, message):
    with pytest.raises(FileProcessingError, match=message):
        anonymize_file(name, content, detect)


def test_pdf_without_text_requires_ocr():
    with pytest.raises(FileProcessingError, match="OCR"):
        anonymize_file("scan.pdf", make_pdf(), detect)
