"""Compile les annotations éditoriales en JSONL, sans appeler le moteur."""
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "backend"))

from benchmark.dataset import load_dataset

DATA = Path(__file__).resolve().parent / "data"
MARKER = re.compile(r"\[\[([A-Z_]+)(\?)?\|([^\[\]\n]+)\]\]")


def compile_line(line: str) -> tuple[str, list[dict]]:
    parts, entities, cursor, length = [], [], 0, 0
    for match in MARKER.finditer(line):
        prefix = line[cursor:match.start()]
        value = match[3]
        parts.extend((prefix, value))
        length += len(prefix)
        entities.append({"text": value, "label": match[1], "start": length,
                         "end": length + len(value), "sensitive": match[2] is None})
        length += len(value)
        cursor = match.end()
    parts.append(line[cursor:])
    text = "".join(parts)
    if "[[" in text or "]]" in text:
        raise ValueError("Marqueur invalide")
    return text, entities


def build() -> bytes:
    samples, counts, category = [], {}, None
    for line in (DATA / "scenarios.txt").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        if line.startswith("# "):
            category = line[2:]
            counts[category] = 0
            continue
        if category is None:
            raise ValueError("Catégorie manquante")
        text, entities = compile_line(line.replace("\\n", "\n"))
        counts[category] += 1
        samples.append({"id": f"{category}_{counts[category]:03}", "language": "fr",
                        "category": category, "source": "synthetic", "text": text, "entities": entities})
    target = {"identity": 50, "contact": 40, "african_context": 50, "mobile_money": 35,
              "technical": 35, "ai_prompt": 30, "hard_negative": 60}
    if counts != target:
        raise ValueError(f"Répartition incorrecte : {counts}")
    return ("\n".join(json.dumps(s, ensure_ascii=False) for s in samples) + "\n").encode("utf-8")


if __name__ == "__main__":
    path = DATA / "benchmark_v1.jsonl"
    content = build()
    if path.exists() and path.read_bytes() != content:
        raise SystemExit("Le test set existe et diffère : créer une nouvelle version, ne pas écraser v1.")
    path.write_bytes(content)
    print(f"{len(load_dataset(path))} scénarios validés.")
