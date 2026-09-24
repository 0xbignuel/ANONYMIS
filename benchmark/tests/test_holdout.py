"""Contrôles de séparation/gel : aucune inférence sur le holdout."""
import json
from pathlib import Path

import pytest

from benchmark.holdout import manage


@pytest.fixture
def frozen(tmp_path, monkeypatch):
    monkeypatch.setattr(manage, 'HOME', tmp_path)
    monkeypatch.setattr(manage, 'DATA', tmp_path / 'holdout_v1.jsonl')
    monkeypatch.setattr(manage, 'MANIFEST', tmp_path / 'manifest_v1.json')
    manage.DATA.write_text(json.dumps(dict(id='test', language='fr', source='synthetic',
                                        category='test', text='Exercice sans identité.', entities=[])) + '\n', encoding='utf-8')
    (tmp_path / 'scenarios.txt').write_text('source', encoding='utf-8')
    (tmp_path / 'PROTOCOL_V1.md').write_text('protocole', encoding='utf-8')
    protected = tmp_path / 'protected.py'
    protected.write_text('unchanged = True', encoding='utf-8')
    manage.write_new(manage.MANIFEST, dict(sha256=manage.sha(manage.DATA),
        source_sha256=manage.sha(tmp_path / 'scenarios.txt'),
        protocol_sha256=manage.sha(tmp_path / 'PROTOCOL_V1.md'),
        runner_sha256=manage.sha(Path(manage.__file__)),
        protected_sha256={str(protected): manage.sha(protected)}))
    return tmp_path


def test_frozen_holdout_verifies(frozen):
    assert manage.verify()['sha256'] == manage.sha(manage.DATA)


@pytest.mark.parametrize('filename', ['holdout_v1.jsonl', 'scenarios.txt', 'PROTOCOL_V1.md', 'protected.py'])
def test_tampering_blocks_execution(frozen, filename):
    with (frozen / filename).open('a', encoding='utf-8') as stream:
        stream.write('changed')
    output = frozen / 'output'
    with pytest.raises(ValueError, match='Empreinte'):
        manage.run('regex', output)
    assert not output.exists()


def test_no_rebuild_or_refreeze(frozen):
    with pytest.raises(ValueError, match='gelé'):
        manage.build()
    with pytest.raises(ValueError, match='gelé'):
        manage.freeze()


def test_no_output_overwrite(frozen):
    output = frozen / 'output'
    output.mkdir()
    with pytest.raises(ValueError, match='existant'):
        manage.run('regex', output)


def test_no_execution_before_freeze(tmp_path, monkeypatch):
    monkeypatch.setattr(manage, 'MANIFEST', tmp_path / 'absent.json')
    with pytest.raises(FileNotFoundError):
        manage.run('regex', tmp_path / 'output')
    assert not (tmp_path / 'output').exists()


def test_current_holdout_schema_counts_and_public_negatives():
    samples = manage.load_dataset(manage.DATA)
    assert len(samples) == 200
    assert dict(manage.Counter(s['category'] for s in samples)) == manage.COUNTS
    assert all(not e['sensitive'] for s in samples if s['category'] == 'hard_negative' for e in s['entities'])
    assert len({manage.normalize(s['text']) for s in samples}) == 200
