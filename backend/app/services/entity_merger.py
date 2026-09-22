from app.models.schemas import Entity

# Les formats englobants/explicites priment sur les séquences numériques.
PRIORITY = {"URL": 6, "EMAIL": 5, "IBAN": 4, "IDENTIFIANT": 4,
            "DATE_NAISSANCE": 4, "ADRESSE_IP": 3, "CARTE_BANCAIRE": 2, "TELEPHONE": 1}


def merge_entities(entities: list[Entity]) -> list[Entity]:
    ranked = sorted(entities, key=lambda e: (
        -(e.source == "REGEX"), -PRIORITY.get(e.type, 0) if e.source == "REGEX" else 0,
        -(e.end - e.start), -e.score, e.start, e.type))
    accepted = []
    for entity in ranked:
        if not any(entity.start < other.end and other.start < entity.end for other in accepted):
            accepted.append(entity)
    return sorted(accepted, key=lambda e: e.start)
