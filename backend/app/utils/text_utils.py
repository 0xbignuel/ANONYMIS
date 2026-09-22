import re
import unicodedata


def pseudonym_key(kind: str, value: str) -> tuple[str, str]:
    normalized = unicodedata.normalize("NFC", value)
    if kind in {"TELEPHONE", "CARTE_BANCAIRE", "IBAN"}:
        normalized = re.sub(r"[\s-]", "", normalized).upper()
    return kind, normalized
