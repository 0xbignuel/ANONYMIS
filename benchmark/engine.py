"""Adaptateur des composants de production : aucune règle de détection ici."""
import os

from app.config import Settings
from app.detectors.ner_detector import NerDetector
from app.detectors.regex_detector import RegexDetector
from app.services.entity_merger import merge_entities


class BenchmarkEngine:
    def __init__(self, mode: str):
        if mode not in {"regex", "ner", "hybrid"}:
            raise ValueError("Mode inconnu")
        self.mode = mode
        os.environ["HF_HUB_OFFLINE"] = "1"
        os.environ["TRANSFORMERS_OFFLINE"] = "1"
        os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
        self.settings = Settings(allow_download=False)
        self.regex = RegexDetector()
        self.ner = None
        if mode != "regex":
            if not self.settings.ner_enabled:
                raise ValueError("NER désactivé : définir ANONYMIS_NER_ENABLED=true pour ce mode.")
            import torch
            torch.manual_seed(0)
            torch.set_num_threads(1)
            torch.use_deterministic_algorithms(True)
            self.ner = NerDetector(self.settings)
            self.ner.load()
            if not self.ner.loaded:
                raise RuntimeError("NER indisponible : benchmark annulé, aucun repli regex.")

    def detect(self, text: str) -> list[dict]:
        entities = self.regex.detect(text) if self.mode != "ner" else []
        if self.ner is not None:
            entities += self.ner.detect(text)
        return [{"text": text[e.start:e.end], "label": e.type, "start": e.start,
                 "end": e.end, "source": e.source, "score": e.score}
                for e in merge_entities(entities)]
