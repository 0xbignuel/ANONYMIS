import os
from dataclasses import dataclass, field


def env_bool(name: str, default: bool) -> bool:
    return os.getenv(name, str(default)).lower() in {"true", "1", "yes"}


@dataclass(frozen=True)
class Settings:
    model_name: str = field(default_factory=lambda: os.getenv(
        "ANONYMIS_MODEL", "cmarkea/distilcamembert-base-ner"))
    ner_enabled: bool = field(default_factory=lambda: env_bool("ANONYMIS_NER_ENABLED", True))
    allow_download: bool = field(default_factory=lambda: env_bool("ANONYMIS_ALLOW_DOWNLOAD", False))
    min_score: float = field(default_factory=lambda: float(os.getenv("ANONYMIS_MIN_SCORE", "0.70")))
    demo_mode: bool = field(default_factory=lambda: env_bool("ANONYMIS_DEMO_MODE", True))
    max_text_length: int = 20_000
    max_body_bytes: int = 256_000
    max_file_bytes: int = 10_000_000

    def __post_init__(self):
        if not 0 <= self.min_score <= 1:
            raise ValueError("ANONYMIS_MIN_SCORE doit être compris entre 0 et 1.")
