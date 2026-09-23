import ipaddress
import re

from app.models.schemas import Entity

# Les formats ambigus sont capturés uniquement après un libellé explicite.
RULES = [
    ("URL", r"\bhttps?://[^\s<>\"\u201c\u201d]+"),
    ("EMAIL", r"(?<![\w.+-])[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b"),
    ("CLE_API", r"\b(?:sk_(?:live|test)_[A-Za-z0-9]{12,}|sk-[A-Za-z0-9_-]{20,}|gh[opsu]_[A-Za-z0-9]{20,}|AKIA[A-Z0-9]{16})\b"),
    ("CLE_API", r"\b(?:cl[eé]\s+api|(?:x-)?api[ _-]?key)\s*[:=]\s*(?P<value>[A-Za-z0-9][A-Za-z0-9._/-]{11,})\b"),
    ("TOKEN_SECRET", r"\bBearer\s+(?P<value>[A-Za-z0-9._~-]{16,})\b"),
    ("TOKEN_SECRET", r"\b(?:token|jeton|secret)\s*[:=]\s*(?P<value>[A-Za-z0-9][A-Za-z0-9._~+/-]{15,})\b"),
    ("UUID", r"\b[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}\b"),
    ("IBAN", r"\b[A-Z]{2}\d{2}(?:[ -]?[A-Z0-9]){11,30}\b"),
    ("BIC", r"\b(?:BIC|SWIFT)\s*[:=]?\s*(?P<value>[A-Z]{6}[A-Z0-9]{2}(?:[A-Z0-9]{3})?)\b"),
    ("ADRESSE_MAC", r"(?<![0-9A-F])(?:[0-9A-F]{2}[:-]){5}[0-9A-F]{2}(?![0-9A-F])"),
    ("ADRESSE_IP", r"(?<![\w.])(?:\d{1,3}\.){3}\d{1,3}(?!\w)(?!\.\d)"),
    ("NUMERO_SECURITE_SOCIALE", r"\b(?:num[eé]ro\s+de\s+)?s[eé]curit[eé]\s+sociale\s*[:=#]?\s*(?P<value>\d(?:[ .-]?\d){12,14})\b"),
    ("NUMERO_PASSEPORT", r"\b(?:num[eé]ro\s+de\s+)?passeport\s*(?:est\s*|n[°o]\s*)?[:=#]?\s*(?P<value>(?=[A-Z0-9-]{6,20}\b)(?=[A-Z0-9-]*\d)[A-Z0-9]+(?:-[A-Z0-9]+)*)\b"),
    ("NUMERO_PERMIS", r"\b(?:num[eé]ro\s+(?:de|du)\s+)?permis(?:\s+de\s+conduire)?\s*(?:est\s*|n[°o]\s*)?[:=#]?\s*(?P<value>(?=[A-Z0-9-]{5,20}\b)(?=[A-Z0-9-]*\d)[A-Z0-9]+(?:-[A-Z0-9]+)*)\b"),
    ("NUMERO_CNI", r"\b(?:num[eé]ro\s+(?:de\s+)?(?:CNI|carte\s+d['’]identit[eé])|CNI)\s*(?:est\s*|n[°o]\s*)?[:=#]?\s*(?P<value>(?=[A-Z0-9-]{5,20}\b)(?=[A-Z0-9-]*\d)[A-Z0-9]+(?:-[A-Z0-9]+)*)\b"),
    ("NUMERO_COMPTE", r"\b(?:num[eé]ro\s+de\s+compte|compte\s+(?:bancaire|n[°o]))\s*(?:est\s*)?[:=#]?\s*(?P<value>(?=[A-Z0-9-]{5,34}\b)(?=[A-Z0-9-]*\d)[A-Z0-9]+(?:-[A-Z0-9]+)*)\b"),
    ("IDENTIFIANT_UTILISATEUR", r"\b(?:identifiant(?:\s+utilisateur)?|login|username)\s*[:=]\s*(?P<value>[A-Za-z0-9][\w.@+-]{2,63})\b"),
    ("PLAQUE_IMMATRICULATION", r"\b(?:plaque|immatriculation)\s*[:=#]?\s*(?P<value>[A-Z0-9]{1,4}(?:[ -][A-Z0-9]{1,4}){1,3})\b"),
    ("CODE_POSTAL", r"\b(?:code\s+postal|CP)\s*[:=]?\s*(?P<value>\d{4,6})\b"),
    ("DATE_EXPIRATION", r"\b(?:date\s+d['’]expiration|expire\s+le|expiration)\s*[:=]?\s*(?P<value>\d{1,2}[/.-]\d{1,2}[/.-]\d{2,4}|\d{1,2}[/.-]\d{2,4})\b"),
    ("CARTE_BANCAIRE", r"(?<![\w+])(?:\d[ -]?){12,18}\d(?!\w)"),
    ("TELEPHONE", r"(?<![\w+])\+228[ -]?[279]\d(?:[ -]?\d{2}){3}(?!\d)"),
    ("TELEPHONE", r"(?<![\w+])\+[1-9]\d{0,2}(?:[ -]?\d){6,12}(?!\d)"),
    ("TELEPHONE", r"(?<![\w+\d-])[279]\d(?:[ -]?\d{2}){3}(?![\w\d-])"),
    ("DATE_NAISSANCE", r"\b(?:né(?:e)?\s+le|date\s+de\s+naissance\s*[:=]?|naissance\s*:)\s*(?P<value>\d{1,2}[/.\-]\d{1,2}[/.\-]\d{4})\b"),
    ("IDENTIFIANT", r"\b(?:identifiant\s+(?:client|dossier|interne)|r[eé]f[eé]rence\s+client)\s*[:=#]\s*(?P<value>(?=[A-Z0-9-]{4,40}\b)(?=[A-Z0-9-]*\d)[A-Z0-9]+(?:-[A-Z0-9]+)*)\b"),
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
                if kind == "CARTE_BANCAIRE" and not self._is_valid_card(value):
                    continue
                entities.append(Entity(type=kind, start=start, end=end, source="REGEX", score=1.0))
        # Une longue séquence +indicatif reste un téléphone, pas une carte.
        phones = [e for e in entities if e.type == "TELEPHONE" and text[e.start] == "+"]
        return [e for e in entities if e.type != "CARTE_BANCAIRE" or not any(
            e.start < phone.end and phone.start < e.end for phone in phones)]

    @staticmethod
    def _is_valid_card(value: str) -> bool:
        digits = [int(char) for char in value if char.isdigit()]
        if not 13 <= len(digits) <= 19:
            return False
        total = 0
        parity = len(digits) % 2
        for index, digit in enumerate(digits):
            if index % 2 == parity:
                digit *= 2
                if digit > 9:
                    digit -= 9
            total += digit
        return total % 10 == 0
