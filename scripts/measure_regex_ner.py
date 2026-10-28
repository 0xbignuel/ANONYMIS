"""Chronométrage local sans LLM, données fictives et aucun texte dans le rapport."""
import argparse
import json
from pathlib import Path
import statistics
import sys
from time import perf_counter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from app.context_config import ContextSettings
from app.detectors.ner_detector import NerDetector
from app.detectors.regex_detector import RegexDetector
from app.services.anonymizer import anonymize
from app.services.entity_merger import merge_entities


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeat", type=int, default=5)
    parser.add_argument("--output", type=Path, default=ROOT / ".cache/regex-ner-speed.json")
    args = parser.parse_args()
    if not 1 <= args.repeat <= 20:
        parser.error("repeat doit être compris entre 1 et 20")
    settings = ContextSettings(context_enabled=False, ner_enabled=True, allow_download=False, demo_mode=False)
    regex, ner = RegexDetector(), NerDetector(settings)
    started = perf_counter()
    ner.load()
    load_seconds = perf_counter() - started
    sentence = "Ama Dossou habite à Lomé. Son email personnel est ama.dossou@example.com. "
    cases = {"short": sentence, "medium": sentence * 14, "long": sentence * 70}
    results = []
    # Premier passage distinct : pas de préchauffage caché dans les médianes.
    for repeat in range(args.repeat + 1):
        for case, text in cases.items():
            started = perf_counter()
            regex_entities = regex.detect(text)
            after_regex = perf_counter()
            ner_entities = ner.detect(text)
            after_ner = perf_counter()
            merged = merge_entities(regex_entities + ner_entities)
            after_merge = perf_counter()
            anonymize(text, merged, False)
            finished = perf_counter()
            results.append({"case": case, "characters": len(text), "repeat": repeat,
                            "entities": len(merged), "seconds": {
                "regex": after_regex - started, "ner": after_ner - after_regex,
                "merge": after_merge - after_ner, "replacement": finished - after_merge,
                "total": finished - started}})
            print(case, "first" if repeat == 0 else repeat, round(finished - started, 4), "s", flush=True)
    summaries = {}
    for case in cases:
        values = [r["seconds"]["total"] for r in results if r["case"] == case and r["repeat"] > 0]
        summaries[case] = {"characters": len(cases[case]), "median_seconds": statistics.median(values),
                           "min_seconds": min(values), "max_seconds": max(values)}
    report = {"context_enabled": False, "ner_model": settings.model_name,
              "ner_initial_load_seconds": load_seconds, "repeats_after_first_pass": args.repeat,
              "summary": summaries, "results": results,
              "limits": "Synthetic repeated text, sequential CPU, active desktop load. Speed only; not detection quality. Initial NER load and first pass reported separately."}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summaries), flush=True)


if __name__ == "__main__":
    main()
