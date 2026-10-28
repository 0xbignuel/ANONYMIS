import os
from dataclasses import dataclass, field

from app.config import Settings, env_bool


@dataclass(frozen=True)
class ContextSettings(Settings):
    demo_mode: bool = field(default_factory=lambda: env_bool("ANONYMIS_DEMO_MODE", False))
    context_enabled: bool = field(default_factory=lambda: env_bool("ANONYMIS_CONTEXT_ENABLED", True))
    context_model: str = field(default_factory=lambda: os.getenv("ANONYMIS_CONTEXT_MODEL", "qwen3.5:4b"))
    context_timeout: float = 60.0
