from collections import defaultdict

from app.models.schemas import Entity, EntityResult
from app.utils.text_utils import pseudonym_key


def anonymize(text: str, entities: list[Entity], demo_mode: bool = True) -> tuple[str, list[EntityResult]]:
    counters = defaultdict(int)
    replacements = {}
    results = []
    previous_end = 0
    for entity in sorted(entities, key=lambda item: item.start):
        if not previous_end <= entity.start < entity.end <= len(text):
            raise ValueError("Positions invalides ou entités non fusionnées.")
        previous_end = entity.end
        value = text[entity.start:entity.end]
        key = pseudonym_key(entity.type, value)
        if key not in replacements:
            counters[entity.type] += 1
            replacements[key] = f"[{entity.type}_{counters[entity.type]}]"
        results.append(EntityResult(**entity.model_dump(), value=value if demo_mode else None,
                                    replacement=replacements[key]))
    output = text
    for entity in reversed(results):
        output = output[:entity.start] + entity.replacement + output[entity.end:]
    return output, results
