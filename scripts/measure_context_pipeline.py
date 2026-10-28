"""Mesure séquentielle locale sur le corpus de développement synthétique."""
import argparse
import hashlib
import json
from pathlib import Path
import statistics
import sys
from time import perf_counter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "backend"))
from app.context_config import ContextSettings
from app.detectors.ner_detector import NerDetector
from app.detectors.regex_detector import RegexDetector
from app.services.anonymizer import anonymize
from app.services.context_filter import ContextFilter, POLICY
from app.services.entity_merger import merge_entities
from scripts.evaluate_context_corpus import load_cases


def measure(case, regex, ner, context):
    timings = {}
    def timed(stage, operation):
        start = perf_counter()
        result = operation()
        timings[stage] = round(perf_counter() - start, 6)
        return result

    text = case["text"]
    regex_entities = timed("regex", lambda: regex.detect(text))
    ner_entities = timed("ner", lambda: ner.detect(text))
    raw = regex_entities + ner_entities
    merged = timed("merge", lambda: merge_entities(raw))
    verdict = timed("context_wall", lambda: context.inspect(text, merged))
    timed("replacement", lambda: anonymize(text, verdict.entities, False))
    key = lambda entity: (entity.start, entity.end, entity.type)
    raw_keys = {key(entity) for entity in raw}
    merged_keys = {key(entity) for entity in merged}
    actual = {key(entity): action for entity, action in zip(merged, verdict.actions)}
    errors = []
    for expected in case["entities"]:
        identity = (expected["start"], expected["end"], expected["type"])
        stage = ("detection" if identity not in raw_keys else
                 "merge" if identity not in merged_keys else
                 "technical" if verdict.status != "ok" else
                 "decision" if actual[identity] != expected["action"] else None)
        if stage:
            errors.append({"start": identity[0], "end": identity[1], "type": identity[2],
                           "stage": stage, "expected": expected["action"], "actual": actual.get(identity)})
    expected_keys = {(e["start"], e["end"], e["type"]) for e in case["entities"]}
    return {"id": case["id"], "characters": len(text), "candidates": len(merged),
            "status": verdict.status, "seconds": timings, "errors": errors,
            "unannotated_candidates": len(merged_keys - expected_keys)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", action="append", dest="ids")
    parser.add_argument("--repeat", type=int, default=1)
    parser.add_argument("--output", type=Path, default=ROOT / ".cache/context-pipeline-timing.json")
    args = parser.parse_args()
    if not 1 <= args.repeat <= 10:
        parser.error("repeat doit être compris entre 1 et 10")
    corpus = ROOT / "datasets/context_v1/cases.jsonl"
    cases = [c for c in load_cases(corpus) if c["split"] == "dev" and (not args.ids or c["id"] in args.ids)]
    if not cases or (args.ids and set(args.ids) - {c["id"] for c in cases}):
        parser.error("Cas de développement inconnu")
    settings = ContextSettings()
    ner, regex, context = NerDetector(settings), RegexDetector(), ContextFilter(settings)
    started = perf_counter()
    ner.load()
    load_seconds = perf_counter() - started
    results = []
    for repeat in range(args.repeat):
        for case in cases:
            row = measure(case, regex, ner, context) | {"repeat": repeat + 1}
            results.append(row)
            print(json.dumps(row), flush=True)
    report = {"model": settings.context_model, "ner_model": settings.model_name,
              "ner_initial_load_seconds": round(load_seconds, 4), "results": results,
              "policy_sha256": hashlib.sha256(POLICY.encode()).hexdigest(),
              "corpus_sha256": hashlib.sha256(corpus.read_bytes()).hexdigest(),
              "median_seconds": {stage: statistics.median(r["seconds"][stage] for r in results)
                                 for stage in results[0]["seconds"]},
              "limits": "Sequential synthetic dev cases. Exact spans/types only. Extra candidates unannotated. Context wall includes lock, transport and inference; Qwen initial state unknown."}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return int(any(r["errors"] or r["unannotated_candidates"] or r["status"] != "ok" for r in results))


if __name__ == "__main__":
    raise SystemExit(main())
