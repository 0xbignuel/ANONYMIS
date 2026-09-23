"""Génère des fichiers synthétiques pour la vérification visuelle Word/PDF."""

import argparse
from io import BytesIO
from pathlib import Path
import sys

import pymupdf
from docx import Document

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))

from app.detectors.regex_detector import RegexDetector  # noqa: E402
from app.services.entity_merger import merge_entities  # noqa: E402
from app.services.file_anonymizer import anonymize_file  # noqa: E402


def detect(text):
    return merge_entities(RegexDetector().detect(text))


def build_docx() -> bytes:
    stream = BytesIO()
    document = Document()
    document.add_heading("Dossier client confidentiel", level=1)
    document.add_paragraph("Contact : test@example.com")
    document.add_paragraph("Téléphone : +228 92 34 56 78")
    table = document.add_table(rows=2, cols=2)
    table.style = "Table Grid"
    table.cell(0, 0).text = "Document"
    table.cell(0, 1).text = "Valeur"
    table.cell(1, 0).text = "CNI"
    table.cell(1, 1).text = "CNI : TG-123456789"
    document.save(stream)
    return stream.getvalue()


def build_pdf() -> bytes:
    document = pymupdf.open()
    page = document.new_page()
    page.insert_text((72, 72), "Dossier client confidentiel", fontsize=16)
    page.insert_text((72, 110), "Contact: test@example.com", fontsize=11)
    page.insert_text((72, 135), "Telephone: +228 92 34 56 78", fontsize=11)
    content = document.tobytes()
    document.close()
    return content


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for name, content in (("source.docx", build_docx()), ("source.pdf", build_pdf())):
        result = anonymize_file(name, content, detect)
        output_path = args.output_dir / result.filename
        output_path.write_bytes(result.content)
        if output_path.suffix == ".pdf":
            with pymupdf.open(output_path) as document:
                for index, page in enumerate(document):
                    page.get_pixmap(matrix=pymupdf.Matrix(2, 2), alpha=False).save(
                        args.output_dir / f"pdf-page-{index + 1}.png"
                    )
        print(f"{result.filename}: {result.entity_count} entités")


if __name__ == "__main__":
    main()
