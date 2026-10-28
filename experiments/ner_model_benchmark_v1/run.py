"""Benchmark local multi-modèles ; corpus et moteur de production en lecture seule."""
import argparse
from collections import Counter
from datetime import datetime, timezone
from importlib.metadata import version
import json
import math
import os
from pathlib import Path
import platform
import statistics
import subprocess
import sys
import time

HOME = Path(__file__).resolve().parent
ROOT = HOME.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'backend')]
from app.config import Settings
from app.detectors.ner_detector import LABELS as PRODUCTION_MAPPING, NerDetector
from benchmark.metrics import evaluate, scores
from benchmark.ner_dev.manage import DATA, LABELS, load, verify as verify_dev
from experiments.ner_v2.run import predictions, summarize, write
from experiments.ner_model_benchmark_v1.prepare import sha

GRID = (0.0, 0.5, 0.6, 0.7, 0.8, 0.9)
COMMON = ('PERSONNE', 'ORGANISATION', 'LIEU')


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def now():
    return datetime.now(timezone.utc).isoformat()


def check_mapping(native_labels, mapping, excluded=()):
    for native in native_labels:
        if native == 'O':
            continue
        label = native[2:] if native.startswith(('B-', 'I-')) else native
        if label in excluded:
            continue
        if label not in mapping or PRODUCTION_MAPPING.get(label) != mapping[label]:
            raise ValueError(f'Label non pris en charge : {native}')


def verify_old_artifacts():
    verify_dev()
    old = ROOT / 'experiments/ner_v2/ARTIFACTS_SHA256.json'
    for name, digest in read(old).items():
        if sha(ROOT / name) != digest:
            raise ValueError(f'Artefact historique modifié : {name}')


def freeze():
    verify_old_artifacts()
    target = HOME / 'manifest.json'
    if target.exists():
        verify()
        return
    records = read(HOME / 'downloads.json')
    if len(records) != 4:
        raise ValueError('Quatre modèles requis')
    for record in records:
        check_mapping(record['config']['id2label'].values(), record['mapping'], record.get('excluded_native_labels', ()))
        verify_weights(record)
    files = [HOME / n for n in ('models.json', 'downloads.json', 'PROTOCOL.md', 'README.md')]
    files += sorted(HOME.glob('*.py')) + sorted((HOME / 'model_cards').rglob('*'))
    protected = read(ROOT / 'experiments/ner_v2/results/dev_v1/metadata.json')['source_sha256']
    protected.update(read(ROOT / 'experiments/ner_v2/ARTIFACTS_SHA256.json'))
    protected['experiments/ner_v2/ARTIFACTS_SHA256.json'] = sha(ROOT / 'experiments/ner_v2/ARTIFACTS_SHA256.json')
    write(target, {'name': 'NER MODEL BENCHMARK v1', 'frozen_at': now(), 'dev_sha256': sha(DATA),
                   'files': {p.relative_to(ROOT).as_posix(): sha(p) for p in files if p.is_file()},
                   'protected_files': protected})
    print('Protocole, registres, poids et scripts figés avant inférence.', flush=True)


def verify():
    verify_old_artifacts()
    manifest = read(HOME / 'manifest.json')
    if sha(DATA) != manifest['dev_sha256']:
        raise ValueError('DEV modifié')
    for name, digest in (manifest['files'] | manifest['protected_files']).items():
        if sha(ROOT / name) != digest:
            raise ValueError(f'Fichier gelé modifié : {name}')
    return manifest


def verify_weights(record):
    for name, digest in record['files_sha256'].items():
        if sha(Path(record['snapshot']) / name) != digest:
            raise ValueError(f"Modèle modifié : {record['key']}/{name}")


def common_metrics(samples, output):
    projected_samples = [{**s, 'entities': [e for e in s['entities'] if e['label'] in COMMON]} for s in samples]
    projected_output = [[e for e in row if e['label'] in COMMON] for row in output]
    result, _ = evaluate(projected_samples, projected_output)
    result['macro_f1'] = sum(result['task_a']['by_label'].get(label, scores(0, 0, 0))['f1'] for label in COMMON) / 3
    return result


def negatives_by_label(samples, output):
    counts = Counter(e['label'] for sample, row in zip(samples, output, strict=True) if not sample['entities'] for e in row)
    return {label: counts[label] for label in LABELS}


def memory():
    if sys.platform != 'win32':
        return {'available': False}
    import ctypes
    from ctypes import wintypes
    class Counters(ctypes.Structure):
        _fields_ = [('cb', wintypes.DWORD), ('PageFaultCount', wintypes.DWORD)] + [
            (name, ctypes.c_size_t) for name in ('PeakWorkingSetSize', 'WorkingSetSize',
                'QuotaPeakPagedPoolUsage', 'QuotaPagedPoolUsage', 'QuotaPeakNonPagedPoolUsage',
                'QuotaNonPagedPoolUsage', 'PagefileUsage', 'PeakPagefileUsage', 'PrivateUsage')]
    kernel = ctypes.WinDLL('kernel32', use_last_error=True)
    psapi = ctypes.WinDLL('psapi', use_last_error=True)
    kernel.GetCurrentProcess.restype = wintypes.HANDLE
    psapi.GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(Counters), wintypes.DWORD]
    counter = Counters()
    counter.cb = ctypes.sizeof(counter)
    if not psapi.GetProcessMemoryInfo(kernel.GetCurrentProcess(), ctypes.byref(counter), counter.cb):
        return {'available': False, 'error': ctypes.get_last_error()}
    return {'available': True, 'working_set_bytes': counter.WorkingSetSize,
            'peak_working_set_bytes': counter.PeakWorkingSetSize, 'private_bytes': counter.PrivateUsage}


def candidate_checks(candidate, baseline, supports_other):
    c, b = candidate['task_a'], baseline['task_a']
    return {'supports_all_four_labels': supports_other,
            'person_recall_maintained': c['by_label']['PERSONNE']['recall'] >= b['by_label']['PERSONNE']['recall'],
            'org_recall_improved': c['by_label']['ORGANISATION']['recall'] > b['by_label']['ORGANISATION']['recall'],
            'fp_reduced': c['global']['fp'] < b['global']['fp'],
            'boundaries_not_increased': candidate['diagnostics']['boundary_errors'] <= baseline['diagnostics']['boundary_errors'],
            'lieu_autre_recall_preserved': all(c['by_label'][label]['recall'] >= b['by_label'][label]['recall'] - .02 for label in ('LIEU', 'AUTRE')),
            'person_org_precision_preserved': all(c['by_label'][label]['precision'] >= b['by_label'][label]['precision'] - .02 for label in ('PERSONNE', 'ORGANISATION')),
            'f1_maintained': c['global']['f1'] >= b['global']['f1']}


def evaluate_model(key, output):
    frozen = verify()
    records = read(HOME / 'downloads.json')
    record = next(r for r in records if r['key'] == key)
    verify_weights(record)
    target = output / key
    if target.exists():
        raise ValueError(f'Résultats existants : {target}')
    samples = load()
    os.environ.update(HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1', HF_HUB_DISABLE_TELEMETRY='1',
                      HF_HUB_DISABLE_IMPLICIT_TOKEN='1')
    import torch
    torch.manual_seed(0)
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    meta = {'model': record['repo'], 'revision': record['revision'], 'started_at': now(),
            'dev_sha256': sha(DATA), 'manifest_sha256': sha(HOME / 'manifest.json'),
            'python': platform.python_version(), 'platform': platform.platform(), 'cpu': platform.processor(),
            'packages': {name: version(name) for name in ('torch', 'transformers', 'tokenizers', 'sentencepiece', 'huggingface-hub', 'safetensors')},
            'device': 'cpu', 'seed': 0, 'torch_threads': 1, 'interop_threads': 1, 'batch_size': 1,
            'aggregation': 'simple', 'stride': 64, 'primary_threshold': .7, 'grid': GRID,
            'offline': True, 'normalization': 'production NerDetector + unchanged entity_merger',
            'memory_before_load': memory(), 'weight_bytes': record['weight_bytes']}
    start = time.perf_counter()
    detector = NerDetector(Settings(model_name=record['snapshot'], ner_enabled=True, allow_download=False, min_score=0))
    detector.load()
    meta['load_seconds'] = time.perf_counter() - start
    pipe = detector.pipeline
    check_mapping(pipe.model.config.id2label.values(), record['mapping'], record.get('excluded_native_labels', ()))
    meta.update(parameters=sum(p.numel() for p in pipe.model.parameters()),
                dtype=str(next(pipe.model.parameters()).dtype),
                architecture=pipe.model.__class__.__name__, num_hidden_layers=pipe.model.config.num_hidden_layers,
                hidden_size=pipe.model.config.hidden_size, tokenizer=pipe.tokenizer.__class__.__name__,
                native_labels=pipe.model.config.id2label, memory_after_load=memory())
    if meta['dtype'] != 'torch.float32':
        raise ValueError('Dtype inattendu')
    native_rows = []

    def record_native(text, **kwargs):
        groups = pipe(text, **kwargs)
        native_rows.append([{'label': g['entity_group'], 'start': int(g['start']), 'end': int(g['end']),
                             'score': float(g['score']), 'text': text[int(g['start']):int(g['end'])]} for g in groups])
        return groups

    detector.pipeline = record_native
    for sample in samples[:5]:
        detector.detect(sample['text'])
    native_rows.clear()
    raw, timings = [], []
    for index, sample in enumerate(samples, 1):
        start = time.perf_counter()
        entities = detector.detect(sample['text'])
        timings.append(time.perf_counter() - start)
        raw.append([{'text': sample['text'][e.start:e.end], 'label': e.type, 'start': e.start,
                     'end': e.end, 'source': e.source, 'score': e.score} for e in entities])
        if index % 50 == 0:
            print(f'{key}: {index}/{len(samples)}', flush=True)
    meta['timing'] = {'warmup_samples': 5, 'measured_samples': len(samples),
                      'total_seconds': sum(timings), 'median_ms': statistics.median(timings) * 1000,
                      'p95_ms': sorted(timings)[math.ceil(.95 * len(timings)) - 1] * 1000,
                      'samples_per_second': len(samples) / sum(timings),
                      'scope': 'pipeline NER et normalisation, hors fusion/évaluation/E/S', 'seconds_by_sample': timings}
    meta['memory_after_inference'] = memory()
    meta['excluded_native_labels'] = record.get('excluded_native_labels', [])
    meta['excluded_native_groups'] = dict(Counter(e['label'] for row in native_rows for e in row if e['label'] in meta['excluded_native_labels']))
    write(target / 'metadata.json', meta)
    write(target / 'native_predictions.json', [{'id': s['id'], 'entities': p} for s, p in zip(samples, native_rows, strict=True)])
    write(target / 'raw.json', [{'id': s['id'], 'entities': p} for s, p in zip(samples, raw)])
    all_summaries = {}
    for threshold in GRID:
        predicted = predictions(samples, raw, dict.fromkeys(LABELS, threshold))
        if key == 'distilcamembert' and threshold == .7:
            previous = read(ROOT / 'experiments/ner_v2/results/dev_v1/NER_BASELINE_DEV_V1/predictions.json')
            if [r['entities'] for r in previous] != predicted or [r['id'] for r in previous] != [s['id'] for s in samples]:
                raise ValueError('La référence ne reproduit pas exactement la baseline précédente')
            meta['baseline_exact_match'] = True
        summary, errors, inventory = summarize(samples, predicted)
        summary.update(threshold=threshold, common_three_labels=common_metrics(samples, predicted),
                       hard_negative_fp_by_label=negatives_by_label(samples, predicted))
        all_summaries[f'{threshold:.2f}'] = summary
        write(target / f'{threshold:.2f}' / 'predictions.json', [{'id': s['id'], 'entities': p} for s, p in zip(samples, predicted)])
        write(target / f'{threshold:.2f}' / 'summary.json', summary)
        if threshold == .7:
            write(target / 'errors.json', errors)
            write(target / 'inventory.json', inventory)
    write(target / 'summaries.json', all_summaries)
    verify()
    write(target / 'complete.json', {'completed_at': now(), 'integrity_verified': True,
                                    'dev_sha256': frozen['dev_sha256'],
                                    'baseline_exact_match': meta.get('baseline_exact_match')})
    print(json.dumps({'model': key, **all_summaries['0.70']['task_a']['global'], 'median_ms': meta['timing']['median_ms']}), flush=True)


def run_all(output):
    verify()
    if output.exists():
        raise ValueError('Choisir un nouveau dossier de résultats')
    for record in read(HOME / 'models.json'):
        subprocess.run([sys.executable, str(Path(__file__)), 'evaluate', '--model', record['key'], '--output', str(output)], check=True, cwd=ROOT)
    verify()
    write(output / 'integrity_after.json', {'verified_at': now(), 'production_corpora_previous_experiments_unchanged': True,
                                          'dev_sha256': sha(DATA), 'manifest_sha256': sha(HOME / 'manifest.json')})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('freeze', 'verify', 'run', 'evaluate'))
    parser.add_argument('--model', choices=('distilcamembert', 'camembert', 'mbert', 'xlmr'))
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    if args.command == 'freeze':
        freeze()
    elif args.command == 'verify':
        verify()
        print('Intégrité vérifiée.')
    elif args.command == 'run' and args.output:
        run_all(args.output)
    elif args.command == 'evaluate' and args.model and args.output:
        evaluate_model(args.model, args.output)
    else:
        parser.error('--output requis ; --model requis pour evaluate')
