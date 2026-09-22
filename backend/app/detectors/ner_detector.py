import os
from threading import Lock

from app.config import Settings
from app.models.schemas import Entity

LABELS = {"PER": "PERSONNE", "PERSON": "PERSONNE", "ORG": "ORGANISATION",
          "LOC": "LIEU", "LOCATION": "LIEU", "MISC": "AUTRE"}


class NerDetector:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.pipeline = None
        self.lock = Lock()

    @property
    def loaded(self) -> bool:
        return self.pipeline is not None

    def load(self) -> None:
        if not self.settings.ner_enabled or self.loaded:
            return
        os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
        from transformers import AutoModelForTokenClassification, AutoTokenizer, pipeline

        options = {"local_files_only": not self.settings.allow_download, "trust_remote_code": False}
        tokenizer = AutoTokenizer.from_pretrained(self.settings.model_name, use_fast=True, **options)
        model = AutoModelForTokenClassification.from_pretrained(
            self.settings.model_name, use_safetensors=True, **options)
        self.pipeline = pipeline("token-classification", model=model, tokenizer=tokenizer,
                                 aggregation_strategy="simple", device=-1)

    def detect(self, text: str) -> list[Entity]:
        if not self.settings.ner_enabled:
            return []
        if not self.loaded:
            raise RuntimeError("Modèle NER indisponible.")
        # Fenêtres avec recouvrement pour ne pas tronquer les textes longs.
        with self.lock:
            predictions = self.pipeline(text, stride=64)
        entities = []
        for item in predictions:
            kind = LABELS.get(item["entity_group"])
            score = float(item["score"])
            start, end = int(item["start"]), int(item["end"])
            if kind and score >= self.settings.min_score and 0 <= start < end <= len(text):
                while start < end and text[start].isspace():
                    start += 1
                while end > start and text[end - 1].isspace():
                    end -= 1
                if start < end:
                    entities.append(Entity(type=kind, start=start, end=end, source="NER", score=score))
        return entities
