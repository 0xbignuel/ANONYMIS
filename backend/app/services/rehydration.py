"""Correspondances temporaires locales, accessibles par un jeton de session secret."""
import re
from dataclasses import dataclass, field
from secrets import token_hex, token_urlsafe
from threading import Lock
from time import monotonic

from app.models.schemas import Entity

MARKER = re.compile(r"\[[A-Z_]+_[0-9a-f]{16}_[0-9]+\]")


class SessionError(Exception):
    def __init__(self, status: int, message: str):
        self.status = status
        super().__init__(message)


@dataclass
class Session:
    expires_at: float
    prefix: str = field(default_factory=lambda: token_hex(8))
    originals: dict[str, str] = field(default_factory=dict)
    markers: dict[tuple[str, str], str] = field(default_factory=dict)
    counters: dict[str, int] = field(default_factory=dict)


class RehydrationStore:
    ttl_seconds = 1800
    max_sessions = 128
    max_entities = 1000
    max_original_chars = 200_000

    def __init__(self, clock=monotonic):
        self.clock = clock
        self.sessions: dict[str, Session] = {}
        self.lock = Lock()

    def _purge(self):
        now = self.clock()
        for token in list(self.sessions):
            if self.sessions[token].expires_at <= now:
                del self.sessions[token]

    def _get(self, token):
        self._purge()
        if token not in self.sessions:
            raise SessionError(404, "Session absente ou expirée.")
        return self.sessions[token]

    def purge(self):
        with self.lock:
            self._purge()

    def clear(self):
        with self.lock:
            self.sessions.clear()

    def describe(self, token):
        with self.lock:
            session = self._get(token)
            return {"session_id": token, "marker_prefix": session.prefix,
                    "expires_in_seconds": max(0, int(session.expires_at - self.clock()))}

    def pseudonymize(self, text: str, entities: list[Entity], token: str | None = None):
        entities = sorted(entities, key=lambda entity: entity.start)
        previous_end = 0
        for entity in entities:
            if not previous_end <= entity.start < entity.end <= len(text):
                raise ValueError("Positions invalides ou entités non fusionnées.")
            previous_end = entity.end
        with self.lock:
            self._purge()
            if token is None:
                if len(self.sessions) >= self.max_sessions:
                    raise SessionError(429, "Trop de sessions actives. Fermer une session.")
                token = token_urlsafe(32)
                session = Session(expires_at=self.clock() + self.ttl_seconds)
            else:
                session = self._get(token)
            # Ne pas interpréter comme une donnée un marqueur déjà utilisé.
            if any(marker in text for marker in session.originals):
                raise SessionError(422, "Le texte original contient un marqueur de cette session.")
            additions = {(e.type, text[e.start:e.end]) for e in entities} - session.markers.keys()
            if (len(session.markers) + len(additions) > self.max_entities or
                    sum(map(len, session.originals.values())) +
                    sum(len(value) for _, value in additions) > self.max_original_chars):
                raise SessionError(413, "Capacité de la session dépassée.")
            spans = []
            for entity in entities:
                value = text[entity.start:entity.end]
                key = (entity.type, value)
                if key not in session.markers:
                    count = session.counters.get(entity.type, 0) + 1
                    session.counters[entity.type] = count
                    marker = f"[{entity.type}_{session.prefix}_{count}]"
                    session.markers[key] = marker
                    session.originals[marker] = value
                spans.append((entity.start, entity.end, session.markers[key]))
            output = text
            for start, end, marker in reversed(spans):
                output = output[:start] + marker + output[end:]
            self.sessions[token] = session
            return {"session_id": token, "anonymized_text": output,
                    "entity_count": len(entities), "marker_prefix": session.prefix,
                    "expires_in_seconds": max(0, int(session.expires_at - self.clock()))}

    def rehydrate(self, token: str, text: str):
        with self.lock:
            session = self._get(token)
            # Un seul passage : aucune interprétation récursive des valeurs restaurées.
            return MARKER.sub(lambda match: session.originals.get(match[0], match[0]), text)

    def close(self, token: str):
        with self.lock:
            self._get(token)
            del self.sessions[token]
