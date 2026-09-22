"""Compare regex et regex + NER local sur stdin, sans conserver le texte."""
import json
import os
from pathlib import Path
import sys

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.config import Settings
from app.detectors.ner_detector import NerDetector
from app.detectors.regex_detector import RegexDetector
from app.models.schemas import TextRequest
from app.services.anonymizer import anonymize
from app.services.entity_merger import merge_entities


def main():
    text = TextRequest(text=sys.stdin.read()).text
    ner = NerDetector(Settings(ner_enabled=True, allow_download=False))
    ner.load()
    regex_entities = merge_entities(RegexDetector().detect(text))
    ner_entities = ner.detect(text)
    combined = merge_entities(regex_entities + ner_entities)
    _, regex_entities = anonymize(text, regex_entities, demo_mode=False)
    _, combined = anonymize(text, combined, demo_mode=False)
    lines = []
    start = 0
    for number, line in enumerate(text.splitlines(keepends=True), 1):
        end = start + len(line)
        def describe(entities):
            return [{"type": e.type, "start_in_line": e.start - start,
                     "end_in_line": e.end - start, "source": e.source,
                     "score": round(e.score, 4), "replacement": e.replacement}
                    for e in entities if e.start < end and start < e.end]
        lines.append({"line": number, "regex": describe(regex_entities),
                      "regex_ner": describe(combined)})
        start = end
    # Résultats uniquement : aucune valeur originale ni copie du texte sur disque.
    print(json.dumps({"model_loaded": ner.loaded, "offline": True,
                      "min_score": ner.settings.min_score, "lines": lines}, indent=2))


if __name__ == "__main__":
    main()
