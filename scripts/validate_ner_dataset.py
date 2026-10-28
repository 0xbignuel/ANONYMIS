"""Validation complète span/BIO/splits et reproduction en mémoire, sans modèle."""
import argparse
from ner_dataset_common import CANONICAL, HOME, ROOT, SPLITS, jsonl_bytes, load, protection, read, sha, to_bio, validate


def check(reproduce=False):
    protection()
    canonical = load(CANONICAL)
    validate(canonical)
    lookup = {s['id']: s for s in canonical}
    if load(HOME / 'processed/canonical.bio.jsonl') != [to_bio(s) for s in canonical]:
        raise ValueError('BIO canonique différent des spans')
    seen = set()
    for split in SPLITS:
        rows = load(HOME / f'{split}.jsonl')
        validate(rows)
        for row in rows:
            if row['id'] in seen or lookup.get(row['id']) != row:
                raise ValueError('Split dupliqué ou différent du canonique')
            seen.add(row['id'])
        if load(HOME / 'processed' / f'{split}.bio.jsonl') != [to_bio(s) for s in rows]:
            raise ValueError('BIO du split différent des spans')
    if seen != set(lookup):
        raise ValueError('Partition incomplète')
    if (HOME / 'MANIFEST.json').exists():
        for name, digest in read(HOME / 'MANIFEST.json')['files_sha256'].items():
            if sha(ROOT / name) != digest:
                raise ValueError(f'Fichier gelé modifié : {name}')
    if reproduce:
        from build_ner_dataset import build
        from split_ner_dataset import assign
        generated, log = build()
        if jsonl_bytes(generated) != CANONICAL.read_bytes() or log != read(HOME / 'processed/build_log.json'):
            raise ValueError('Génération non reproductible')
        groups = [[lookup[i] for i in group] for group in read(HOME / 'processed/groups.json')]
        regenerated = assign(groups)
        for split in SPLITS:
            if jsonl_bytes(regenerated[split]) != (HOME / f'{split}.jsonl').read_bytes():
                raise ValueError('Split non reproductible')
    return {'canonical_scenarios': len(canonical), 'span_validation': 'passed', 'bio_roundtrip': 'passed',
            'split_partition': 'passed', 'reproduction': 'passed' if reproduce else 'not_requested'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reproduce', action='store_true')
    print(check(parser.parse_args().reproduce))
