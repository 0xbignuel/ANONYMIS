from app.models.schemas import Entity

# Les formats englobants/explicites priment sur les séquences numériques.
PRIORITY = {
    "URL": 10, "EMAIL": 10, "CLE_API": 9, "TOKEN_SECRET": 9,
    "IBAN": 8, "BIC": 8, "UUID": 8, "NUMERO_PASSEPORT": 8,
    "NUMERO_PERMIS": 8, "NUMERO_CNI": 8, "NUMERO_SECURITE_SOCIALE": 8,
    "NUMERO_COMPTE": 8, "IDENTIFIANT_UTILISATEUR": 8,
    "DATE_NAISSANCE": 7, "DATE_EXPIRATION": 7, "ADRESSE_MAC": 7,
    "PLAQUE_IMMATRICULATION": 7, "CODE_POSTAL": 6, "IDENTIFIANT": 5,
    "ADRESSE_IP": 4, "CARTE_BANCAIRE": 3, "TELEPHONE": 2,
}


def merge_entities(entities: list[Entity]) -> list[Entity]:
    ranked = sorted(entities, key=lambda e: (
        -(e.source == "REGEX"), -PRIORITY.get(e.type, 0) if e.source == "REGEX" else 0,
        -(e.end - e.start), -e.score, e.start, e.type))
    accepted = []
    for entity in ranked:
        if not any(entity.start < other.end and other.start < entity.end for other in accepted):
            accepted.append(entity)
    return sorted(accepted, key=lambda e: e.start)
