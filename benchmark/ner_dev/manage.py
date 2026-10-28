"""Compilation et gel du DEV, sans modèle ni dépendance supplémentaire."""
from collections import Counter
from datetime import datetime, timezone
from difflib import SequenceMatcher
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / 'backend')]
from benchmark.build_dataset import compile_line
from benchmark.dataset import validate_sample
from benchmark.holdout.manage import normalize, sha, verify as verify_protected

HOME = Path(__file__).resolve().parent
DATA = HOME / 'ner_dev_v1.jsonl'
MANIFEST = HOME / 'manifest_v1.json'
LABELS = ('PERSONNE', 'ORGANISATION', 'LIEU', 'AUTRE')


def validate(samples):
    ids, texts = set(), set()
    for sample in samples:
        if set(sample) != {'id', 'text', 'category', 'entities'}:
            raise ValueError('Champs DEV invalides')
        for e in sample['entities']:
            if set(e) != {'text', 'label', 'start', 'end'} or e['label'] not in LABELS:
                raise ValueError('Annotation DEV invalide')
        # Adaptation en mémoire au validateur existant, sans annotation Task B.
        validate_sample({**sample, 'source': 'synthetic', 'language': 'fr',
                         'entities': [{**e, 'sensitive': False} for e in sample['entities']]})
        norm = normalize(sample['text'])
        if sample['id'] in ids or norm in texts:
            raise ValueError('Doublon DEV')
        ids.add(sample['id'])
        texts.add(norm)
    if not 250 <= len(samples) <= 400:
        raise ValueError('Taille DEV hors cible')


def load():
    samples = [json.loads(line) for line in DATA.read_text(encoding='utf-8').splitlines()]
    validate(samples)
    return samples


def verify():
    verify_protected()
    manifest = json.loads(MANIFEST.read_text(encoding='utf-8'))
    for name, digest in manifest['files'].items():
        if sha(HOME / name) != digest:
            raise ValueError(f'DEV gelé modifié : {name}')
    load()
    return manifest


def freeze():
    verify_protected()
    if MANIFEST.exists():
        verify()
        return
    samples, category, counts = [], None, Counter()
    for line in (HOME / 'scenarios.txt').read_text(encoding='utf-8').splitlines():
        if not line.strip():
            continue
        if line.startswith('# '):
            category = line[2:]
            continue
        if not category:
            raise ValueError('Catégorie manquante')
        text, entities = compile_line(line.replace('\\n', '\n'))
        counts[category] += 1
        samples.append({'id': f'{category}_{counts[category]:03}', 'text': text,
                        'category': category,
                        'entities': [{k: v for k, v in e.items() if k != 'sensitive'} for e in entities]})
    validate(samples)
    old = []
    protected = {}
    for name in ('benchmark/data/benchmark_v1.jsonl', 'benchmark/holdout/holdout_v1.jsonl'):
        path = ROOT / name
        protected[name] = sha(path)
        old.extend(json.loads(line) for line in path.read_text(encoding='utf-8').splitlines())
    audit = []
    for sample in samples:
        text = normalize(sample['text'])
        best = max(old, key=lambda row: SequenceMatcher(None, text, normalize(row['text'])).ratio())
        similarity = SequenceMatcher(None, text, normalize(best['text'])).ratio()
        if similarity == 1:
            raise ValueError(f'Doublon ancien corpus : {sample["id"]}')
        audit.append({'id': sample['id'], 'nearest_old_id': best['id'], 'similarity': similarity})
    content = ''.join(json.dumps(s, ensure_ascii=False) + '\n' for s in samples)
    with DATA.open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(content)
    (HOME / 'overlap_audit.json').write_text(json.dumps(audit, indent=2), encoding='utf-8')
    manifest = {'name': 'NER_DEV_V1', 'frozen_at': datetime.now(timezone.utc).isoformat(),
                'samples': len(samples), 'annotations': sum(len(s['entities']) for s in samples),
                'categories': dict(counts), 'labels': dict(Counter(e['label'] for s in samples for e in s['entities'])),
                'hard_negative_samples': sum(not s['entities'] for s in samples),
                'protected_corpora': protected,
                'files': {n: sha(HOME / n) for n in ('ner_dev_v1.jsonl', 'scenarios.txt', 'PROTOCOL_V1.md', 'manage.py', 'overlap_audit.json')}}
    with MANIFEST.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(manifest, stream, ensure_ascii=False, indent=2)
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    if sys.argv[1:] == ['freeze']:
        freeze()
    elif sys.argv[1:] == ['verify']:
        print(json.dumps(verify(), ensure_ascii=False, indent=2))
    else:
        raise SystemExit('Usage: manage.py freeze|verify')
