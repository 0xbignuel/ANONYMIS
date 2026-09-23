from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

EntityType = Literal["PERSONNE", "ORGANISATION", "LIEU", "AUTRE", "EMAIL",
                     "TELEPHONE", "ADRESSE_IP", "URL", "CARTE_BANCAIRE",
                     "IBAN", "BIC", "DATE_NAISSANCE", "DATE_EXPIRATION",
                     "CLE_API", "TOKEN_SECRET", "UUID", "NUMERO_PASSEPORT",
                     "NUMERO_PERMIS", "NUMERO_CNI", "NUMERO_SECURITE_SOCIALE",
                     "NUMERO_COMPTE", "IDENTIFIANT_UTILISATEUR", "ADRESSE_MAC",
                     "PLAQUE_IMMATRICULATION", "CODE_POSTAL", "IDENTIFIANT"]


class TextRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)
    text: str = Field(min_length=1, max_length=20_000, strict=True)

    @field_validator("text")
    @classmethod
    def non_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Le texte ne peut pas être vide.")
        return value


class Entity(BaseModel):
    type: EntityType
    start: int = Field(ge=0)
    end: int = Field(gt=0)
    source: Literal["REGEX", "NER"]
    score: float = Field(ge=0, le=1)


class EntityResult(Entity):
    # Démonstration uniquement : supprimer/configurer value en production.
    value: str | None = None
    replacement: str | None = None


class DetectionResponse(BaseModel):
    entities: list[EntityResult]
    ner_enabled: bool


class AnonymizeResponse(DetectionResponse):
    # Démonstration uniquement : supprimer/configurer original_text en production.
    original_text: str | None = None
    anonymized_text: str
