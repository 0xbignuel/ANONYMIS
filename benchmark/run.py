"""Exécuter depuis n'importe quel répertoire, sans télécharger de modèle."""
import argparse
from collections import Counter
import hashlib
from importlib.metadata import PackageNotFoundError, version
import json
from pathlib import Path
import platform
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "backend"))

from benchmark.dataset import load_dataset
from benchmark.engine import BenchmarkEngine
from benchmark.metrics import evaluate
from benchmark.report import write_reports

DEFAULT_DATASET = ROOT / "benchmark/data/benchmark_v1.jsonl"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def metadata(engine: BenchmarkEngine, dataset: Path) -> dict:
    packages = {}
    for name in ("pydantic", "transformers", "torch", "tokenizers", "sentencepiece", "huggingface-hub", "safetensors"):
        try:
            packages[name] = version(name)
        except PackageNotFoundError:
            packages[name] = None
    files = sorted((ROOT / "backend/app").rglob("*.py")) + sorted((ROOT / "benchmark").glob("*.py"))
    result = {"dataset_sha256": sha256(dataset), "python": platform.python_version(),
              "platform": platform.platform(), "packages": packages, "offline": True,
              "device": "cpu", "seed": 0, "torch_threads": 1 if engine.ner else None,
              "model_name": engine.settings.model_name, "min_score": engine.settings.min_score,
              "ner_used": engine.ner is not None,
              "source_sha256": {p.relative_to(ROOT).as_posix(): sha256(p) for p in files}}
    try:
        result["git_commit"] = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True, stderr=subprocess.DEVNULL).strip()
        result["git_dirty"] = bool(subprocess.check_output(
            ["git", "status", "--porcelain"], cwd=ROOT, text=True, stderr=subprocess.DEVNULL).strip())
    except (OSError, subprocess.CalledProcessError):
        result["git_commit"] = None
    if engine.ner:
        pipeline = engine.ner.pipeline
        result["model_revision"] = getattr(pipeline.model.config, "_commit_hash", None)
        # Empreintes des fichiers réellement disponibles dans la révision locale.
        from transformers.utils.hub import cached_file
        config = cached_file(engine.settings.model_name, "config.json", local_files_only=True)
        snapshot = Path(config).parent
        result["model_files_sha256"] = {
            p.name: sha256(p) for p in sorted(snapshot.iterdir()) if p.is_file()}
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("regex", "ner", "hybrid"), default="hybrid")
    parser.add_argument("--dataset", type=Path, default=DEFAULT_DATASET)
    parser.add_argument("--output", type=Path, help="Dossier de sortie ; défaut results/<mode>")
    parser.add_argument("--validate-only", action="store_true")
    args = parser.parse_args()
    try:
        samples = load_dataset(args.dataset)
        if args.dataset.resolve() == DEFAULT_DATASET.resolve():
            manifest = json.loads((DEFAULT_DATASET.parent / "manifest_v1.json").read_text(encoding="utf-8"))
            if sha256(args.dataset) != manifest["sha256"]:
                raise ValueError("Le test set v1 diffère de son empreinte gelée")
        if args.validate_only:
            print(json.dumps({"samples": len(samples), "entities": sum(len(s["entities"]) for s in samples),
                              "categories": dict(Counter(s["category"] for s in samples)),
                              "sha256": sha256(args.dataset)}, ensure_ascii=False, indent=2))
            return 0
        engine = BenchmarkEngine(args.mode)
        predictions = []
        for index, sample in enumerate(samples, 1):
            predictions.append(engine.detect(sample["text"]))
            if index % 50 == 0:
                print(f"{args.mode}: {index}/{len(samples)}", file=sys.stderr, flush=True)
        summary, errors = evaluate(samples, predictions)
        summary.update({"benchmark": "Anonymis Benchmark v1", "mode": args.mode,
                        "metadata": metadata(engine, args.dataset)})
        output = args.output or ROOT / "benchmark/results" / args.mode
        write_reports(output, summary, errors,
                      [{"id": s["id"], "entities": p} for s, p in zip(samples, predictions)])
        print(json.dumps({"mode": args.mode, **summary["task_a"]["global"], "output": str(output)}, indent=2))
        return 0
    except (OSError, ValueError, RuntimeError, ImportError) as error:
        print(f"Benchmark annulé : {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
