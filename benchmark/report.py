"""Rapports locaux portant uniquement sur le corpus synthétique explicite."""
from collections import Counter
import json
from pathlib import Path


def error_patterns(errors: list[dict]) -> dict:
    result = {}
    for field in ("false_positives", "false_negatives"):
        counts = Counter((e["label"], e["text"]) for row in errors for e in row[field])
        result[field] = [{"label": label, "text": text, "count": count}
                         for (label, text), count in counts.most_common(20)]
    confusions = Counter((d["expected"]["label"], d["predicted"]["label"], d["reason"])
                         for row in errors for d in row["overlap_diagnostics"])
    result["overlap_confusions"] = [
        {"expected_label": gold, "predicted_label": pred, "reason": reason, "count": count}
        for (gold, pred, reason), count in confusions.most_common(20)]
    return result


def markdown(summary: dict, errors: list[dict]) -> str:
    lines = ["# ANONYMIS BENCHMARK v1", "", f"Mode : **{summary['mode']}**",
             f"Scénarios : {summary['samples']} ; entités attendues : {summary['expected_entities']}.",
             "", "Task A : correspondance exacte du label et des offsets ; micro-moyennes.",
             "Task B : **non évaluée**, aucune décision contextuelle fournie par le moteur.",
             "", f"SHA-256 du dataset : `{summary['metadata']['dataset_sha256']}`.", ""]
    def table(title, rows):
        lines.extend([f"## {title}", "", "| Groupe | Precision | Recall | F1 | TP | FP | FN |",
                      "|---|---:|---:|---:|---:|---:|---:|"])
        for name, s in rows.items():
            lines.append(f"| {name} | {s['precision']:.4f} | {s['recall']:.4f} | {s['f1']:.4f} | {s['tp']} | {s['fp']} | {s['fn']} |")
        lines.append("")
    table("Global", {"GLOBAL": summary["task_a"]["global"]})
    table("Labels", summary["task_a"]["by_label"])
    table("Catégories", summary["task_a"]["by_category"])
    lines.extend(["## Attribution par source après fusion", "",
                  "TP/FP et précision uniquement : les FN ne peuvent pas être attribués à une source absente.",
                  "Comparer les trois modes pour leurs rappels respectifs.", "",
                  json.dumps(summary["task_a"]["by_source"], ensure_ascii=False), "",
                  "## Erreurs récurrentes", ""])
    for field, rows in summary["error_patterns"].items():
        lines.extend([f"### {field}", "", "```json", json.dumps(rows, ensure_ascii=False, indent=2), "```", ""])
    lines.extend(["## Détail des erreurs", "",
                  "Chaque scénario expose toutes les annotations et prédictions, puis ses FP/FN.", ""])
    for row in errors:
        lines.extend([f"### {row['id']} ({row['category']})", "", "```json",
                      json.dumps(row, ensure_ascii=False, indent=2), "```", ""])
    return "\n".join(lines)


def write_reports(output: Path, summary: dict, errors: list[dict], predictions: list[dict]) -> None:
    output.mkdir(parents=True, exist_ok=True)
    summary["error_patterns"] = error_patterns(errors)
    for name, content in (("summary", summary), ("errors", errors), ("predictions", predictions)):
        (output / f"{name}.json").write_text(json.dumps(content, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (output / "report.md").write_text(markdown(summary, errors), encoding="utf-8")
