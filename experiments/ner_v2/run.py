"""Expériences NER isolées ; aucune écriture dans le moteur ou les corpus historiques."""
import argparse
from collections import Counter
from dataclasses import replace
from datetime import datetime, timezone
from functools import partial
from itertools import combinations
import json
from pathlib import Path
import re
import sys
import warnings

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / 'backend')]
from app.config import Settings
from app.detectors.ner_detector import NerDetector
from app.models.schemas import Entity
from app.services.entity_merger import merge_entities
from benchmark.engine import BenchmarkEngine
from benchmark.metrics import evaluate, match_entities
from benchmark.run import metadata, sha256
from benchmark.ner_dev.manage import DATA, LABELS, load, verify

REVISION = 'e539d952f70088b450c300c28ba455da87f2dc4b'
MODEL = 'cmarkea/distilcamembert-base-ner'
GRID = (0.5, 0.6, 0.7, 0.8, 0.9)
CONTEXT = re.compile(r'\b(?:variable|champ|paramètre|option|format|protocole|type|commande)\s+$', re.I)


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def incompatible(text, entity):
    if entity['label'] != 'AUTRE':
        return False
    for match in re.finditer(r'`([^`\n]+)`', text):
        if match.start(1) <= entity['start'] < entity['end'] <= match.end(1):
            return bool(CONTEXT.search(text[:match.start()]))
    return False


def predictions(samples, raw, thresholds, contextual=False):
    output = []
    for sample, candidates in zip(samples, raw, strict=True):
        kept = [e for e in candidates if e['score'] >= thresholds[e['label']]
                and not (contextual and incompatible(sample['text'], e))]
        merged = merge_entities([Entity(type=e['label'], start=e['start'], end=e['end'],
                                        source='NER', score=e['score']) for e in kept])
        output.append([{'text': sample['text'][e.start:e.end], 'label': e.type,
                        'start': e.start, 'end': e.end, 'source': e.source, 'score': e.score} for e in merged])
    return output


def overlaps(a, b):
    return max(0, min(a['end'], b['end']) - max(a['start'], b['start']))


def diagnostics(samples, output):
    counts = Counter({k: 0 for k in ('absence', 'label', 'boundary', 'boundary_and_label', 'unannotated_prediction')})
    inventory = []
    negative_samples = negative_hits = negative_fp = 0
    for sample, predicted in zip(samples, output, strict=True):
        _, fps, fns = match_entities(sample['entities'], predicted)
        if not sample['entities']:
            negative_samples += 1
            negative_hits += bool(fps)
            negative_fp += len(fps)
        for gold in fns:
            candidates = [e for e in fps if overlaps(gold, e)]
            pred = min(candidates, key=lambda e: (-overlaps(gold, e),
                       abs(gold['start'] - e['start']) + abs(gold['end'] - e['end']),
                       e['start'], e['end'], e['label'])) if candidates else None
            if pred is None:
                kind = 'absence'
            else:
                boundary = (gold['start'], gold['end']) != (pred['start'], pred['end'])
                label = gold['label'] != pred['label']
                kind = 'boundary_and_label' if boundary and label else 'boundary' if boundary else 'label'
            counts[kind] += 1
            inventory.append({'id': sample['id'], 'kind': kind, 'expected': gold, 'predicted': pred})
        for pred in fps:
            if not any(overlaps(e, pred) for e in sample['entities']):
                counts['unannotated_prediction'] += 1
                inventory.append({'id': sample['id'], 'kind': 'unannotated_prediction', 'predicted': pred})
    support = sum(len(s['entities']) for s in samples)
    boundary = counts['boundary'] + counts['boundary_and_label']
    label = counts['label'] + counts['boundary_and_label']
    return {'counts': dict(counts), 'boundary_errors': boundary, 'label_errors': label,
            'boundary_error_rate': boundary / support if support else 0,
            'label_confusion_rate': label / support if support else 0,
            'hard_negatives': {'samples': negative_samples, 'samples_with_fp': negative_hits,
                               'fp': negative_fp, 'sample_fp_rate': negative_hits / negative_samples if negative_samples else 0}}, inventory


def summarize(samples, output):
    summary, errors = evaluate(samples, output)
    detail, inventory = diagnostics(samples, output)
    summary['diagnostics'] = detail
    summary['macro_f1'] = sum(summary['task_a']['by_label'].get(label, {}).get('f1', 0) for label in LABELS) / len(LABELS)
    return summary, errors, inventory


def gains(candidate, baseline):
    c, b = candidate['task_a'], baseline['task_a']
    return (c['global']['f1'] > b['global']['f1']
            and all(c['by_label'][label]['recall'] >= b['by_label'][label]['recall'] for label in LABELS[:2])
            and all(c['by_label'][label]['recall'] >= b['by_label'][label]['recall'] - .02 for label in LABELS[2:]))


def selection_checks(candidate, baseline):
    c, b = candidate['task_a'], baseline['task_a']
    return {'person_recall_maintained': c['by_label']['PERSONNE']['recall'] >= b['by_label']['PERSONNE']['recall'],
            'org_recall_improved': c['by_label']['ORGANISATION']['recall'] > b['by_label']['ORGANISATION']['recall'],
            'fp_reduced': c['global']['fp'] < b['global']['fp'],
            'boundaries_reduced': candidate['diagnostics']['boundary_errors'] < baseline['diagnostics']['boundary_errors'],
            'other_recalls_preserved': all(c['by_label'][label]['recall'] >= b['by_label'][label]['recall'] - .02 for label in LABELS[2:]),
            'person_org_precision_preserved': all(c['by_label'][label]['precision'] >= b['by_label'][label]['precision'] - .02 for label in LABELS[:2]),
            'micro_f1_preserved': c['global']['f1'] >= b['global']['f1']}


def run(output):
    manifest = verify()
    if output.exists():
        raise ValueError('Dossier de résultats existant : choisir un nouveau chemin')
    samples = load()
    settings = Settings(model_name=MODEL, ner_enabled=True, allow_download=False, min_score=.7)
    # Réutilise intégralement les méthodes de production, avec paramètres explicites.
    import os
    os.environ.update(HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1', HF_HUB_DISABLE_TELEMETRY='1')
    import torch
    torch.manual_seed(0)
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    engine = BenchmarkEngine.__new__(BenchmarkEngine)
    engine.mode, engine.settings, engine.regex = 'ner', settings, None
    engine.ner = NerDetector(settings)
    engine.ner.load()
    meta = metadata(engine, DATA)
    if meta['model_revision'] != REVISION:
        raise ValueError('Révision locale différente du protocole')
    meta.update(started_at=datetime.now(timezone.utc).isoformat(), protocol_sha256=manifest['files']['PROTOCOL_V1.md'],
                experiment_source_sha256={p.relative_to(ROOT).as_posix(): sha256(p) for p in Path(__file__).parent.glob('*.py')},
                id2label=engine.ner.pipeline.model.config.id2label)
    write(output / 'metadata.json', meta)
    all_results, raw = {}, {}

    def save(name, params, predicted):
        summary, errors, inventory = summarize(samples, predicted)
        summary.update(name=name, parameters=params)
        all_results[name] = summary
        write(output / name / 'summary.json', summary)
        write(output / name / 'predictions.json', [{'id': s['id'], 'entities': p} for s, p in zip(samples, predicted)])
        write(output / name / 'errors.json', errors)
        write(output / name / 'inventory.json', inventory)
        print(json.dumps({'variant': name, **summary['task_a']['global'], **summary['diagnostics']}), flush=True)
        return summary

    def params(aggregation='simple', thresholds=None, contextual=False):
        return {'aggregation': aggregation, 'thresholds': thresholds or dict.fromkeys(LABELS, .7), 'contextual_filter': contextual, 'stride': 64}

    baseline_output = []
    for i, sample in enumerate(samples, 1):
        baseline_output.append(engine.detect(sample['text']))
        if i % 50 == 0:
            print(f'baseline {i}/{len(samples)}', flush=True)
    baseline = save('NER_BASELINE_DEV_V1', params(), baseline_output)

    # Inspecter les erreurs baseline avant les variantes ; conserver tous les tokens
    # des scénarios en erreur, y compris O et sous-mots.
    error_ids = {s['id'] for s, p in zip(samples, baseline_output) if match_entities(s['entities'], p)[1:] != ([], [])}
    token_rows = []
    pipe = engine.ner.pipeline
    for sample in samples:
        if sample['id'] not in error_ids:
            continue
        if len(pipe.tokenizer(sample['text'])['input_ids']) > pipe.tokenizer.model_max_length:
            raise ValueError('Diagnostic tokens trop long')
        tokens = pipe(sample['text'], aggregation_strategy='none', ignore_labels=[])
        token_rows.append({'id': sample['id'], 'text': sample['text'], 'tokens': [
            {k: float(v) if k == 'score' else v for k, v in token.items()} for token in tokens]})
    write(output / 'baseline_tokens.json', token_rows)

    for strategy in ('simple', 'first', 'average', 'max'):
        detector = NerDetector(replace(settings, min_score=0))
        detector.pipeline = partial(pipe, aggregation_strategy=strategy)
        rows = []
        with warnings.catch_warnings(record=True) as captured:
            warnings.simplefilter('always')
            for i, sample in enumerate(samples, 1):
                rows.append([{'text': sample['text'][e.start:e.end], 'label': e.type, 'start': e.start,
                              'end': e.end, 'source': e.source, 'score': e.score} for e in detector.detect(sample['text'])])
                if i % 100 == 0:
                    print(f'{strategy} {i}/{len(samples)}', flush=True)
        raw[strategy] = rows
        write(output / 'raw' / f'{strategy}.json', rows)
        write(output / 'raw' / f'{strategy}_warnings.json', sorted({str(w.message) for w in captured}))
        p = params(strategy)
        predicted = predictions(samples, rows, p['thresholds'])
        if strategy == 'simple':
            if predicted != baseline_output:
                raise ValueError('Cache seuil != détecteur baseline exact')
        else:
            save(f'A_{strategy}', p, predicted)

    for threshold in GRID:
        p = params(thresholds=dict.fromkeys(LABELS, threshold))
        save(f'B_global_{threshold:.2f}', p, predictions(samples, raw['simple'], p['thresholds']))
    chosen = {}
    for label in LABELS:
        eligible = [t for t in GRID if all_results[f'B_global_{t:.2f}']['task_a']['by_label'][label]['recall'] >= baseline['task_a']['by_label'][label]['recall']]
        chosen[label] = max(eligible, key=lambda t: (all_results[f'B_global_{t:.2f}']['task_a']['by_label'][label]['f1'],
                             all_results[f'B_global_{t:.2f}']['task_a']['by_label'][label]['precision'], -abs(t - .7)))
    if len(set(chosen.values())) > 1:
        p = params(thresholds=chosen)
        save('B_per_label', p, predictions(samples, raw['simple'], chosen))
    p = params(contextual=True)
    save('C_context', p, predictions(samples, raw['simple'], p['thresholds'], True))

    factors = {}
    for factor in ('A', 'B', 'C'):
        candidates = [r for name, r in all_results.items() if name.startswith(factor + '_') and gains(r, baseline)]
        if candidates:
            factors[factor] = max(candidates, key=lambda r: (r['task_a']['global']['f1'], -r['task_a']['global']['fp']))
    for size in (2, 3):
        for combo in combinations(factors, size):
            p = params(factors['A']['parameters']['aggregation'] if 'A' in combo else 'simple',
                       factors['B']['parameters']['thresholds'] if 'B' in combo else None, 'C' in combo)
            save('+'.join(combo), p, predictions(samples, raw[p['aggregation']], p['thresholds'], p['contextual_filter']))
    checks = {name: selection_checks(r, baseline) for name, r in all_results.items() if name != 'NER_BASELINE_DEV_V1'}
    eligible = [name for name, values in checks.items() if all(values.values())]
    selected = max(eligible, key=lambda name: all_results[name]['task_a']['global']['f1']) if eligible else None
    write(output / 'selection.json', {'selected': selected, 'checks': checks,
                                     'combination_factors': {k: v['name'] for k, v in factors.items()},
                                     'per_label_thresholds': chosen})
    write(output / 'results.json', all_results)
    verify()
    for name, digest in meta['source_sha256'].items():
        if sha256(ROOT / name) != digest:
            raise ValueError(f'Source protégée modifiée pendant le run : {name}')
    write(output / 'integrity_after.json', {'verified_at': datetime.now(timezone.utc).isoformat(),
                                          'dev_sha256': sha256(DATA), 'protected_corpora': manifest['protected_corpora'],
                                          'production_and_benchmark_sources_unchanged': True})
    print(f'Terminé. Candidate : {selected}', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    run(parser.parse_args().output)
