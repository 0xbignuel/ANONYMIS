"""Contrôles des mesures expérimentales et des garde-fous, sans charger le modèle."""
import pytest

from benchmark.ner_dev.manage import load, verify
from experiments.ner_v2.run import diagnostics, incompatible, predictions, LABELS


def entity(label='PERSONNE', start=0, end=4, score=.9):
    return {'text': 'Test', 'label': label, 'start': start, 'end': end, 'source': 'NER', 'score': score}


@pytest.mark.parametrize(('predicted', 'kind', 'boundary', 'label'), [
    ([], 'absence', 0, 0),
    ([entity('ORGANISATION')], 'label', 0, 1),
    ([entity(end=3)], 'boundary', 1, 0),
    ([entity('ORGANISATION', end=3)], 'boundary_and_label', 1, 1),
])
def test_error_types(predicted, kind, boundary, label):
    result, rows = diagnostics([{'id': 'x', 'entities': [entity()]}], [predicted])
    assert rows[0]['kind'] == kind
    assert result['boundary_error_rate'] == boundary
    assert result['label_confusion_rate'] == label


def test_negative_rate_is_per_sample():
    result, _ = diagnostics([{'id': 'a', 'entities': []}, {'id': 'b', 'entities': []}],
                            [[entity(), entity(start=5, end=9)], []])
    assert result['hard_negatives'] == {'samples': 2, 'samples_with_fp': 1, 'fp': 2, 'sample_fp_rate': .5}


@pytest.mark.parametrize(('text', 'label', 'removed'), [
    ('Le format `ZYX` est documenté.', 'AUTRE', True),
    ('Le roman `ZYX` est traduit.', 'AUTRE', False),
    ('Le champ `ZYX` reprend un nom.', 'PERSONNE', False),
    ('Le type `ZYX` est une entreprise.', 'ORGANISATION', False),
    ('Le format ZYX est documenté.', 'AUTRE', False),
    ('Le champ `ZYX` reprend le titre du roman.', 'AUTRE', True),
])
def test_filter_and_documented_positive_risk(text, label, removed):
    start = text.index('ZYX')
    assert incompatible(text, entity(label, start, start + 3)) is removed


def test_threshold_before_unchanged_merge():
    raw = [[entity(end=10, score=.6), entity(start=2, end=6, score=.9)]]
    result = predictions([{'text': 'abcdefghijkl'}], raw, dict.fromkeys(LABELS, .7))
    assert [(e['start'], e['end']) for e in result[0]] == [(2, 6)]


def test_frozen_dev_and_historical_integrity():
    manifest = verify()
    samples = load()
    assert manifest['samples'] == len(samples) == 265
    assert manifest['annotations'] == sum(len(s['entities']) for s in samples) == 221
    assert sum(not s['entities'] for s in samples) == 60
