"""Appariement exact (label, start, end), un-à-un, micro-moyennes."""
from collections import Counter, defaultdict


def scores(tp: int, fp: int, fn: int) -> dict:
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    return {"tp": tp, "fp": fp, "fn": fn, "support": tp + fn,
            "precision": precision, "recall": recall,
            "f1": 2 * precision * recall / (precision + recall) if precision + recall else 0.0}


def key(entity: dict) -> tuple:
    return entity["label"], entity["start"], entity["end"]


def match_entities(expected: list[dict], predicted: list[dict]) -> tuple:
    remaining = list(expected)
    matched, false_positives = [], []
    for entity in predicted:
        index = next((i for i, gold in enumerate(remaining) if key(gold) == key(entity)), None)
        if index is None:
            false_positives.append(entity)
        else:
            matched.append(entity)
            remaining.pop(index)
    return matched, false_positives, remaining


def evaluate(samples: list[dict], predictions: list[list[dict]]) -> tuple[dict, list[dict]]:
    if len(samples) != len(predictions):
        raise ValueError("Une liste de prédictions est requise par scénario")
    global_counts = Counter()
    labels, categories, sources = defaultdict(Counter), defaultdict(Counter), defaultdict(Counter)
    errors = []
    for sample, predicted in zip(samples, predictions):
        expected = sample["entities"]  # Inclut sensitive=false pour la Task A.
        matched, fps, fns = match_entities(expected, predicted)
        category = categories[sample["category"]]
        category["samples"] += 1
        for name, entities in (("tp", matched), ("fp", fps), ("fn", fns)):
            global_counts[name] += len(entities)
            category[name] += len(entities)
            for entity in entities:
                labels[entity["label"]][name] += 1
                if name != "fn":
                    sources[entity["source"]][name] += 1
        if fps or fns:
            errors.append({"id": sample["id"], "category": sample["category"],
                           "text": sample["text"], "expected": expected, "predicted": predicted,
                           "false_positives": fps, "false_negatives": fns,
                           "overlap_diagnostics": [
                               {"expected": gold, "predicted": pred,
                                "reason": "wrong_label" if gold["start"] == pred["start"] and gold["end"] == pred["end"] else "boundary_or_label"}
                               for gold in fns for pred in fps
                               if gold["start"] < pred["end"] and pred["start"] < gold["end"]]})
    def summarize(counts):
        return scores(counts["tp"], counts["fp"], counts["fn"])
    return {"samples": len(samples), "expected_entities": sum(len(s["entities"]) for s in samples),
            "task_a": {"matching": "exact_label_and_span", "global": summarize(global_counts),
                       "by_label": {k: summarize(v) for k, v in sorted(labels.items())},
                       "by_category": {k: {**summarize(v), "samples": v["samples"]} for k, v in sorted(categories.items())},
                       "by_source": {k: {"tp": v["tp"], "fp": v["fp"],
                                         "precision": scores(v["tp"], v["fp"], 0)["precision"]}
                                     for k, v in sorted(sources.items())}},
            "task_b": {"status": "not_evaluated", "reason": "Le moteur ne fournit aucune décision contextuelle de sensibilité."}}, errors
