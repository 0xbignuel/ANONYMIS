"""Construire, figer, vérifier, puis évaluer le holdout avec le moteur v2 intact."""
import argparse
import ast
from collections import Counter
from datetime import datetime, timezone
from difflib import SequenceMatcher
import hashlib
import json
from pathlib import Path
import sys
import unicodedata

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / 'backend')]
from benchmark.build_dataset import compile_line
from benchmark.dataset import load_dataset, validate_sample

HOME = Path(__file__).resolve().parent
DATA = HOME / 'holdout_v1.jsonl'
MANIFEST = HOME / 'manifest_v1.json'
COUNTS = dict(identity=30, contact=30, african_context=30, mobile_money=25,
              technical=25, ai_prompt=20, hard_negative=40)
BENCHMARK_SHA = '1b06f9a757293e439a52b29d4f5e51a3efd2fae027c54dbf7b5e99be6e252dc1'


def now():
    return datetime.now(timezone.utc).isoformat()


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def write_new(path, value):
    # Le gel et les résultats sont des créations exclusives, jamais des écrasements.
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def normalize(text):
    return ' '.join(unicodedata.normalize('NFC', text).casefold().split())


def skeleton(sample):
    text = sample['text']
    for e in reversed(sample['entities']):
        text = text[:e['start']] + '<' + e['label'] + '>' + text[e['end']:]
    return normalize(text)


def build():
    if MANIFEST.exists():
        raise ValueError('Holdout gelé : reconstruction interdite ; créer une nouvelle version.')
    samples, counts, category = [], Counter(), None
    for line in (HOME / 'scenarios.txt').read_text(encoding='utf-8').splitlines():
        if not line.strip():
            continue
        if line.startswith('# '):
            category = line[2:]
            if category not in COUNTS:
                raise ValueError('Catégorie inconnue')
            continue
        if category is None:
            raise ValueError('Catégorie manquante')
        text, entities = compile_line(line.replace('\\n', '\n'))
        counts[category] += 1
        sample = dict(id=f'holdout_{category}_{counts[category]:03}', language='fr',
                      category=category, source='synthetic', text=text, entities=entities)
        validate_sample(sample)
        samples.append(sample)
    if dict(counts) != COUNTS:
        raise ValueError(f'Répartition incorrecte : {counts}')
    DATA.write_bytes(('\n'.join(json.dumps(s, ensure_ascii=False) for s in samples) + '\n').encode('utf-8'))
    load_dataset(DATA)


def audit(samples):
    previous = load_dataset(ROOT / 'benchmark/data/benchmark_v1.jsonl')
    legacy = read(ROOT / 'samples/test_cases.json')
    strings = set()
    for path in (ROOT / 'backend/tests').glob('*.py'):
        tree = ast.parse(path.read_text(encoding='utf-8'))
        strings.update(n.value for n in ast.walk(tree) if isinstance(n, ast.Constant)
                       and isinstance(n.value, str) and len(n.value) >= 20)
    old_texts = {normalize(s['text']) for s in previous + legacy} | {normalize(s) for s in strings}
    old_skeletons = [(s['id'], skeleton(s)) for s in previous]
    duplicates, similar = [], []
    for sample in samples:
        if normalize(sample['text']) in old_texts:
            duplicates.append(sample['id'])
        template = skeleton(sample)
        old_id, score = max(((sid, SequenceMatcher(None, template, old).ratio())
                             for sid, old in old_skeletons), key=lambda pair: pair[1])
        if score >= .85:
            similar.append(dict(id=sample['id'], previous_id=old_id, similarity=round(score, 6)))
    return dict(exact_duplicates=duplicates, similar_skeletons=similar, threshold=.85,
                prior_samples=len(previous) + len(legacy), test_literals_checked=len(strings),
                limitations='Les chaînes assemblées dynamiquement et la proximité sémantique ne sont pas garanties par cet audit lexical.')


def protected_files():
    files = []
    for folder in ['backend', 'extension', 'samples', 'benchmark/data']:
        files += [p for p in (ROOT / folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts]
    files += list((ROOT / 'benchmark').glob('*.py'))
    files += [ROOT / 'benchmark/baseline_v1.json', ROOT / 'docs/experiments/REGEX_V2_RESULTS.json']
    return sorted(set(files))


def freeze():
    if MANIFEST.exists():
        raise ValueError('Manifeste déjà gelé : aucun remplacement autorisé.')
    if sha(ROOT / 'benchmark/data/benchmark_v1.jsonl') != BENCHMARK_SHA:
        raise ValueError('Benchmark v1 modifié')
    samples = load_dataset(DATA)
    if dict(Counter(s['category'] for s in samples)) != COUNTS:
        raise ValueError('Répartition incorrecte')
    result = audit(samples)
    if result['exact_duplicates'] or result['similar_skeletons']:
        raise ValueError(f'Audit à examiner avant gel : {result}')
    reference = read(ROOT / 'docs/experiments/REGEX_V2_RESULTS.json')['modes']['hybrid']['after']['metadata']
    for name, digest in reference['source_sha256'].items():
        if name.startswith('backend/app/') and sha(ROOT / name) != digest:
            raise ValueError(f'Moteur différent de v2 : {name}')
    manifest = dict(name='Anonymis Holdout v1', status='frozen_before_inference', frozen_at_utc=now(),
                    sha256=sha(DATA), samples=len(samples), entities=sum(len(s['entities']) for s in samples),
                    categories=COUNTS, labels=dict(Counter(e['label'] for s in samples for e in s['entities'])),
                    source_sha256=sha(HOME / 'scenarios.txt'), runner_sha256=sha(Path(__file__)),
                    protocol_sha256=sha(HOME / 'PROTOCOL_V1.md'), audit=result,
                    protected_sha256={p.relative_to(ROOT).as_posix(): sha(p) for p in protected_files()},
                    model_reference={k: reference[k] for k in ['model_name', 'min_score', 'model_revision', 'model_files_sha256']},
                    planned_modes=['regex', 'hybrid'], matching='exact_label_and_span',
                    task_b='not_evaluated', provenance='Synthetic, single AI-assisted author familiar with v1; no inference before freeze.')
    write_new(MANIFEST, manifest)
    return manifest


def verify():
    manifest = read(MANIFEST)
    checks = {DATA: manifest['sha256'], HOME / 'scenarios.txt': manifest['source_sha256'],
              HOME / 'PROTOCOL_V1.md': manifest['protocol_sha256'], Path(__file__): manifest['runner_sha256']}
    checks.update({ROOT / name: value for name, value in manifest['protected_sha256'].items()})
    for path, expected in checks.items():
        if sha(path) != expected:
            raise ValueError(f'Empreinte différente : {path}')
    load_dataset(DATA)
    return manifest


def run(mode, output):
    manifest = verify()  # Toujours avant tout import/chargement du détecteur.
    if output.exists():
        raise ValueError('Dossier de résultats existant : choisir un nouveau chemin.')
    output.mkdir(parents=True)
    write_new(output / 'execution.json', dict(started_at_utc=now(), manifest_sha256=sha(MANIFEST),
                                             dataset_sha256=sha(DATA), mode=mode, status='started'))
    # Imports retardés : build/audit/freeze/verify ne chargent aucun détecteur.
    from benchmark.engine import BenchmarkEngine
    from benchmark.metrics import evaluate
    from benchmark.report import write_reports
    from benchmark.run import metadata
    engine = BenchmarkEngine(mode)
    meta = metadata(engine, DATA)
    for name, value in manifest['model_reference'].items():
        if mode == 'regex' and name in {'model_revision', 'model_files_sha256'}:
            continue
        if meta[name] != value:
            raise ValueError(f'Configuration NER différente de v2 : {name}')
    samples = load_dataset(DATA)
    predictions = []
    for index, sample in enumerate(samples, 1):
        predictions.append(engine.detect(sample['text']))
        if index % 50 == 0:
            print(f'{mode}: {index}/{len(samples)}', flush=True)
    verify()
    summary, errors = evaluate(samples, predictions)
    summary.update(benchmark='Anonymis Holdout v1', mode=mode, metadata=meta,
                   freeze_manifest_sha256=sha(MANIFEST), finished_at_utc=now())
    write_reports(output, summary, errors, [dict(id=s['id'], entities=p) for s, p in zip(samples, predictions)])
    report = output / 'report.md'
    report.write_text(report.read_text(encoding='utf-8').replace('# ANONYMIS BENCHMARK v1', '# ANONYMIS HOLDOUT v1', 1), encoding='utf-8')
    write_new(output / 'completed.json', dict(finished_at_utc=now(), status='completed', summary_sha256=sha(output / 'summary.json')))
    return summary['task_a']['global']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['build', 'audit', 'freeze', 'verify', 'run'])
    parser.add_argument('--mode', choices=['regex', 'hybrid'], default='hybrid')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    try:
        if args.action == 'build':
            build()
            result = {'status': 'built_not_frozen'}
        elif args.action == 'audit':
            result = audit(load_dataset(DATA))
        elif args.action == 'freeze':
            m = freeze()
            result = {k: m[k] for k in ['sha256', 'samples', 'entities', 'frozen_at_utc']}
        elif args.action == 'verify':
            m = verify()
            result = {'status': 'verified', 'sha256': m['sha256']}
        else:
            result = run(args.mode, args.output or ROOT / 'benchmark/results/holdout_v1' / args.mode)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (ValueError, OSError, RuntimeError, ImportError) as error:
        print(f'Holdout arrêté : {error}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
