"""Téléchargement explicite du modèle, sans texte utilisateur."""
import os
from pathlib import Path
import sys

os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
os.environ["HF_HUB_OFFLINE"] = "0"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.config import Settings
from app.detectors.ner_detector import NerDetector


if __name__ == "__main__":
    detector = NerDetector(Settings(ner_enabled=True, allow_download=True))
    detector.load()
    print("Modèle disponible dans le cache local.")
