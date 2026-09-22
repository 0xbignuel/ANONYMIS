import ipaddress
import re

from app.models.schemas import Entity

# Les identifiants sont capturés uniquement après un libellé explicite.
RULES = [
    ("URL", r"\bhttps?://[^\s<>\"\u201c\u201d]+"),
    ("EMAIL", r"(?<![\w.+-])[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b"),
    ("IBAN", r"\b[A-Z]{2}\d{2}(?:[ -]?[A-Z0-9]){11,30}\b"),
    ("ADRESSE_IP", r"(?<![\w.])(?:\d{1,3}\.){3}\d{1,3}(?!\w)(?!\.\d)"),
    ("CARTE_BANCAIRE", r"(?<![\w+])(?:\d[ -]?){12,18}\d(?!\w)"),
    ("TELEPHONE", r"(?<![\w+])\+228[ -]?[279]\d(?:[ -]?\d{2}){3}(?!\d)"),
    ("TELEPHONE", r"(?<![\w+])\+[1-9]\d{0,2}(?:[ -]?\d){6,12}(?!\d)"),
    ("TELEPHONE", r"(?<![\w+\d-])[279]\d(?:[ -]?\d{2}){3}(?![\w\d-])"),
    ("DATE_NAISSANCE", r"\b(?:né(?:e)?\s+le|date\s+de\s+naissance\s*[:=]?|naissance\s*:)\s*(?P<value>\d{1,2}[/.\-]\d{1,2}[/.\-]\d{4})\b"),
    ("IDENTIFIANT", r"\b(?:CNI|(?:numéro\s+de\s+)?passeport|numéro\s+de\s+compte|compte\s+(?:bancaire|n[°o]))\s*(?:est\s*)?[:=#]?\s*(?P<value>(?=[A-Z0-9-]*\d)[A-Z0-9]+(?:-[A-Z0-9]+)*)\b"),
]
COMPILED_RULES = [(kind, re.compile(pattern, re.IGNORECASE)) for kind, pattern in RULES]


class RegexDetector:
    def detect(self, text: str) -> list[Entity]:
        entities = []
        for kind, pattern in COMPILED_RULES:
            for match in pattern.finditer(text):
                start, end = match.span("value") if "value" in match.groupdict() else match.span()
                if kind == "URL":
                    while end > start and text[end - 1] in ".,;:!?)]}":
                        end -= 1
                value = text[start:end]
                if kind == "ADRESSE_IP":
                    try:
                        ipaddress.IPv4Address(value)
                    except ValueError:
                        continue
                if kind == "IBAN":
                    # Longueurs usuelles : évite d'absorber les mots après l'IBAN.
                    lengths = {"TG": 28, "CI": 28, "SN": 28, "BJ": 28, "BF": 28,
                               "ML": 28, "NE": 28, "FR": 27, "DE": 22, "GB": 22,
                               "BE": 16, "ES": 24, "IT": 27}
                    expected = lengths.get(value[:2].upper())
                    if expected:
                        positions = [i for i, char in enumerate(value) if char not in " -"]
                        if len(positions) < expected:
                            continue
                        end = start + positions[expected - 1] + 1
                        value = text[start:end]
                    compact = re.sub(r"[ -]", "", value)
                    # Formats candidats : pas de validation bancaire/checksum dans le MVP.
                    if not 15 <= len(compact) <= 34 or not compact[4:6].isalnum():
                        continue
                if kind == "TELEPHONE" and value.startswith("+"):
                    count = sum(char.isdigit() for char in value)
                    if not 8 <= count <= 15:
                        continue
                entities.append(Entity(type=kind, start=start, end=end, source="REGEX", score=1.0))
        # Une longue séquence +indicatif reste un téléphone, pas une carte.
        phones = [e for e in entities if e.type == "TELEPHONE" and text[e.start] == "+"]
        return [e for e in entities if e.type != "CARTE_BANCAIRE" or not any(
            e.start < phone.end and phone.start < e.end for phone in phones)]
