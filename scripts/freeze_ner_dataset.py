"""Figer les artefacts et leur verdict, y compris lorsqu'il est NOT_READY."""
from datetime import datetime, timezone
from importlib.metadata import version
import platform
from ner_dataset_common import HOME, ROOT, CANONICAL, HISTORICAL, SEED, SPLITS, protection, read, sha, write_new
from validate_ner_dataset import check


def freeze():
    if (HOME / 'MANIFEST.json').exists():
        check(reproduce=True)
        print('Manifeste existant vérifié ; aucun écrasement.')
        return
    check(reproduce=True)
    protected = protection()
    if protected != read(HOME / 'raw/protection_before.json'):
        raise ValueError('Empreintes historiques différentes')
    audit = read(HOME / 'processed/audit.json')
    files = [p for p in HOME.rglob('*') if p.is_file()]
    files.extend(ROOT / 'scripts' / name for name in ('ner_dataset_common.py', 'build_ner_dataset.py',
                 'split_ner_dataset.py', 'audit_ner_dataset.py', 'validate_ner_dataset.py', 'freeze_ner_dataset.py'))
    files.extend([ROOT / 'docs/experiments/NER_DATASET_V1_REPORT.md', ROOT / 'benchmark/tests/test_ner_dataset.py'])
    manifest = {'name': 'ANONYMIS_NER_DATASET_V1', 'version': 1, 'frozen_at': datetime.now(timezone.utc).isoformat(),
                'verdict': audit['verdict'], 'seed': SEED, 'seed_scope': 'split and editorial sample; generation deterministic by index',
                'python': platform.python_version(), 'dependencies': {'generation_split_audit': 'Python standard library',
                    'pydantic_for_existing_historical_verifier': version('pydantic')},
                'scenarios': audit['global']['scenarios'], 'entities': audit['global']['entities'],
                'protected_corpora_before_after': HISTORICAL,
                'main_artifacts_sha256': {p.relative_to(HOME).as_posix(): sha(p) for p in [CANONICAL, *[HOME/f'{s}.jsonl' for s in SPLITS]]},
                'files_sha256': {p.relative_to(ROOT).as_posix(): sha(p) for p in sorted(files)}}
    write_new(HOME / 'MANIFEST.json', manifest)
    print(manifest['verdict'])
    print(manifest['main_artifacts_sha256'])


if __name__ == '__main__':
    freeze()
