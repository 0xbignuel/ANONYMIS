"""Profilage Ollama local sur cas fictifs, sans texte ni valeur dans le rapport."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
from time import perf_counter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "backend"))
from app.context_config import ContextSettings
from app.models.schemas import Entity
from app.services.context_filter import ContextFilter, POLICY
from scripts.evaluate_context_corpus import load_cases


class MeasuredResponse:
    def __init__(self, response, metrics):
        self.response, self.metrics = response, metrics

    def __enter__(self):
        self.response.__enter__()
        return self

    def __exit__(self, *args):
        return self.response.__exit__(*args)

    def geturl(self):
        return self.response.geturl()

    def read(self, limit):
        raw = self.response.read(limit)
        # Seuls les compteurs techniques sont conservés, jamais le contenu généré.
        result = json.loads(raw)
        for key in ("total_duration", "load_duration", "prompt_eval_duration", "eval_duration"):
            if isinstance(result.get(key), (int, float)):
                self.metrics[key.replace("_duration", "_seconds")] = result[key] / 1e9
        for key in ("prompt_eval_count", "eval_count"):
            if isinstance(result.get(key), int):
                self.metrics[key] = result[key]
        return raw


class MeasuredOpener:
    def __init__(self, opener):
        self.opener, self.metrics = opener, {}

    def open(self, *args, **kwargs):
        self.metrics = {}
        return MeasuredResponse(self.opener.open(*args, **kwargs), self.metrics)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeat", type=int, default=2)
    parser.add_argument("--output", type=Path, default=ROOT / ".cache/context-profile.json")
    args = parser.parse_args()
    if not 1 <= args.repeat <= 10:
        parser.error("repeat doit être compris entre 1 et 10")
    corpus = ROOT / "datasets/context_v1/cases.jsonl"
    cases = [case for case in load_cases(corpus)
             if case["split"] == "dev" and case["id"] in {"email_public", "email_patient", "mixed"}]
    if len(cases) != 3:
        parser.error("Les trois cas de développement attendus sont requis")
    settings = ContextSettings(context_enabled=True)
    service = ContextFilter(settings)
    measured = MeasuredOpener(service.opener)
    service.opener = measured
    report = {"model": settings.context_model, "context_enabled": True,
              "policy_sha256": hashlib.sha256(POLICY.encode()).hexdigest(),
              "corpus_sha256": hashlib.sha256(corpus.read_bytes()).hexdigest(), "results": [],
              "limits": "Supplied merged candidates; sequential; initial Qwen state unknown; desktop load uncontrolled. No app cache. Ollama durations do not isolate local lock waiting."}
    for repeat in range(args.repeat):
        for case in cases:
            entities = [Entity(**{k: item[k] for k in ("type", "source", "start", "end")}, score=1)
                        for item in case["entities"]]
            measured.metrics = {}
            started = perf_counter()
            result = service.inspect(case["text"], entities)
            row = {"case": case["id"], "repeat": repeat + 1, "status": result.status,
                   "wall_seconds": perf_counter() - started, "ollama": measured.metrics,
                   "expected": [item["action"] for item in case["entities"]], "actual": result.actions}
            row["passed"] = result.status == "ok" and row["expected"] == row["actual"]
            report["results"].append(row)
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
            print(json.dumps(row), flush=True)
    return int(any(not row["passed"] for row in report["results"]))


if __name__ == "__main__":
    raise SystemExit(main())
