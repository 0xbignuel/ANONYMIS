"""Lecture stricte des annotations, sans normaliser le texte ni ses offsets."""
import json
from pathlib import Path
from typing import get_args

from app.models.schemas import EntityType

LABELS = frozenset(get_args(EntityType))


def validate_sample(sample: dict) -> None:
    fields = {"id", "language", "category", "source", "text", "entities"}
    if not isinstance(sample, dict) or set(sample) != fields:
        raise ValueError("Champs du scénario invalides")
    for field in fields - {"entities"}:
        if not isinstance(sample[field], str) or not sample[field].strip():
            raise ValueError(f"Champ {field} invalide")
    if sample["source"] != "synthetic" or sample["language"] != "fr":
        raise ValueError("v1 exige source=synthetic et language=fr")
    if len(sample["text"]) > 20_000 or not isinstance(sample["entities"], list):
        raise ValueError("Texte ou liste d'entités invalide")
    previous_end = 0
    for entity in sample["entities"]:
        if not isinstance(entity, dict) or set(entity) != {"text", "label", "start", "end", "sensitive"}:
            raise ValueError("Champs d'annotation invalides")
        if not isinstance(entity["label"], str) or entity["label"] not in LABELS:
            raise ValueError("Label inconnu")
        if type(entity["sensitive"]) is not bool:
            raise ValueError("sensitive doit être un booléen")
        start, end = entity["start"], entity["end"]
        if type(start) is not int or type(end) is not int:
            raise ValueError("Offsets entiers requis")
        if not previous_end <= start < end <= len(sample["text"]):
            raise ValueError("Offsets hors limites, désordonnés ou chevauchants")
        if sample["text"][start:end] != entity["text"]:
            raise ValueError("text[start:end] != entity.text")
        previous_end = end


def load_dataset(path: Path) -> list[dict]:
    samples, ids, texts = [], set(), set()
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        try:
            sample = json.loads(line)
            validate_sample(sample)
            if sample["id"] in ids or sample["text"] in texts:
                raise ValueError("Identifiant ou texte dupliqué")
        except (ValueError, TypeError) as error:
            raise ValueError(f"{path.name}, ligne {number}: {error}") from error
        ids.add(sample["id"])
        texts.add(sample["text"])
        samples.append(sample)
    if not samples:
        raise ValueError("Dataset vide")
    return samples
