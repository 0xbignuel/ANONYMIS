"""Évaluation locale reproductible, sans texte ni valeur dans le rapport."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import sys
from time import perf_counter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from app.context_config import ContextSettings
from app.models.schemas import Entity
from app.services.context_filter import ContextFilter, POLICY


def load_cases(path):
    cases = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    ids = set()
    for case in cases:
        if case["id"] in ids or case["split"] not in {"dev", "evaluation"}:
            raise ValueError("Identifiant dupliqué ou partition invalide")
        ids.add(case["id"])
        spans = []
        for item in case["entities"]:
            entity = Entity(**{k: item[k] for k in ("type", "source", "start", "end")}, score=1)
            if entity.end <= entity.start or entity.end > len(case["text"]) or item["action"] not in {"KEEP", "MASK"}:
                raise ValueError("Annotation invalide")
            if any(entity.start < end and start < entity.end for start, end in spans):
                raise ValueError("Les candidats annotés doivent être déjà fusionnés")
            spans.append((entity.start, entity.end))
    return cases


def evaluate(cases, service, progress=None):
    results = []
    counts = defaultdict(lambda: {"sensitive": 0, "public": 0, "leaks": 0, "unnecessary_masks": 0})
    for case in cases:
        entities = [Entity(**{k: item[k] for k in ("type", "source", "start", "end")}, score=1)
                    for item in case["entities"]]
        started = perf_counter()
        verdict = service.inspect(case["text"], entities)
        rows = []
        for item, action in zip(case["entities"], verdict.actions):
            sensitive = item["action"] == "MASK"
            count = counts[item["type"]]
            count["sensitive" if sensitive else "public"] += 1
            count["leaks"] += int(sensitive and action == "KEEP")
            count["unnecessary_masks"] += int(not sensitive and action == "MASK")
            rows.append({k: item[k] for k in ("type", "source", "start", "end", "action")}
                        | {"actual": action, "correct": action == item["action"]})
        results.append({"id": case["id"], "status": verdict.status,
                        "seconds": round(perf_counter() - started, 4), "entities": rows,
                        "passed": verdict.status == "ok" and all(row["correct"] for row in rows)})
        if progress:
            progress(results[-1])
    return {"by_category": dict(counts), "results": results,
            "technical_failures": sum(r["status"] != "ok" for r in results)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=["dev", "evaluation"], default="dev")
    parser.add_argument("--corpus", type=Path, default=ROOT / "datasets/context_v1/cases.jsonl")
    parser.add_argument("--output", type=Path, default=ROOT / ".cache/context-corpus-report.json")
    args = parser.parse_args()
    cases = [case for case in load_cases(args.corpus) if case["split"] == args.split]
    if not cases:
        parser.error("Partition vide")
    service = ContextFilter(ContextSettings())
    def show_progress(row):
        print(row["id"], row["status"], row["seconds"], "PASS" if row["passed"] else "FAIL", flush=True)

    report = evaluate(cases, service, show_progress)
    report.update(split=args.split, model=service.settings.context_model,
                  corpus_sha256=hashlib.sha256(args.corpus.read_bytes()).hexdigest(),
                  policy_sha256=hashlib.sha256(POLICY.encode()).hexdigest(),
                  scope="Context decision only; supplied merged candidates; sequential calls; initial model state unknown")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report["by_category"], ensure_ascii=False))
    return 0 if all(row["passed"] for row in report["results"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
