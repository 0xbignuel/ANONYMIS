"""Garde-fous du mapping et de la comparaison de périmètres."""
import pytest

from experiments.ner_model_benchmark_v1.run import check_mapping, common_metrics, negatives_by_label


def e(label, start=0, end=4):
    return {'text': 'Test', 'label': label, 'start': start, 'end': end, 'score': .9, 'source': 'NER'}


@pytest.mark.parametrize('labels', [('O', 'I-PER', 'I-ORG', 'I-LOC'), ('O', 'B-PER', 'I-PER', 'B-ORG', 'B-LOC')])
def test_bio_mapping(labels):
    check_mapping(labels, {'PER': 'PERSONNE', 'ORG': 'ORGANISATION', 'LOC': 'LIEU'})


@pytest.mark.parametrize('native', ['B-MISC', 'I-EVENT', 'LABEL_1'])
def test_unknown_label_is_not_silently_mapped(native):
    with pytest.raises(ValueError):
        check_mapping(['O', native], {'PER': 'PERSONNE'})


def test_incompatible_mapping_rejected():
    with pytest.raises(ValueError):
        check_mapping(['I-PER'], {'PER': 'AUTRE'})


def test_date_requires_explicit_exclusion():
    with pytest.raises(ValueError):
        check_mapping(['O', 'B-DATE'], {'PER': 'PERSONNE'})
    check_mapping(['O', 'B-DATE', 'I-DATE', 'B-PER'], {'PER': 'PERSONNE'}, ('DATE',))


def test_common_projection_keeps_missed_org():
    samples = [{'id': 'a', 'text': 'Test', 'category': 'positive', 'entities': [e('ORGANISATION')]},
               {'id': 'b', 'text': 'Test', 'category': 'title', 'entities': [e('AUTRE')]}]
    output = [[e('AUTRE')], [e('AUTRE')]]
    result = common_metrics(samples, output)
    assert result['samples'] == 2
    assert result['expected_entities'] == 1
    assert result['task_a']['global']['fn'] == 1
    assert result['task_a']['global']['fp'] == 0


def test_negative_denominator_does_not_include_titles():
    samples = [{'entities': [e('AUTRE')]}, {'entities': []}]
    result = negatives_by_label(samples, [[e('ORGANISATION')], [e('PERSONNE'), e('AUTRE')]])
    assert result == {'PERSONNE': 1, 'ORGANISATION': 0, 'LIEU': 0, 'AUTRE': 1}
