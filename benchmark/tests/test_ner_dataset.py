"""Tests des erreurs de spans/BIO et des groupes, sans modèle ni entraînement."""
from copy import deepcopy
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'scripts'))
from ner_dataset_common import from_bio, near_pairs, normalize, skeleton, to_bio, validate_sample
from split_ner_dataset import assign, group_samples


def sample(text, mentions, name='x', template='t'):
    entities = []
    cursor = 0
    for word, label in mentions:
        start = text.index(word, cursor)
        entities.append({'text': word, 'label': label, 'start': start, 'end': start+len(word)})
        cursor = start+len(word)
    return {'id': name, 'text': text, 'entities': entities, 'category': 'test', 'source': 'synthetic_template',
            'metadata': {'template_id': template, 'variant': 0, 'editorial_context': 'african_context',
                         'country_context': 'Togo', 'slot_values': {}}}


def test_unicode_apostrophe_hyphen_roundtrip():
    s = sample("🙂 Mme Zoé-Anne D'Arcy attend.", [("Zoé-Anne D'Arcy", 'PERSONNE')])
    validate_sample(s)
    bio = to_bio(s)
    assert bio['ner_tags'][bio['tokens'].index('Zoé')] == 'B-PERSONNE'
    assert bio['ner_tags'][bio['tokens'].index("'")] == 'I-PERSONNE'
    assert from_bio(s['text'], bio) == s['entities']


def test_adjacent_people_get_distinct_beginnings():
    s = sample('Ada Daro Mia Rivo', [('Ada Daro', 'PERSONNE'), ('Mia Rivo', 'PERSONNE')])
    assert to_bio(s)['ner_tags'] == ['B-PERSONNE', 'I-PERSONNE', 'B-PERSONNE', 'I-PERSONNE']


def test_nested_place_inside_org_not_second_span():
    s = sample('Institut de Kévé', [('Institut de Kévé', 'ORGANISATION')])
    s['entities'].append({'text': 'Kévé', 'label': 'LIEU', 'start': 12, 'end': 16})
    with pytest.raises(ValueError):
        validate_sample(s)


def test_entity_boundary_cannot_cut_token():
    s = sample('Abcdef', [('Abc', 'PERSONNE')])
    with pytest.raises(ValueError):
        to_bio(s)


@pytest.mark.parametrize('tag', ['I-PERSONNE', 'B-INCONNU', 'PERSONNE'])
def test_invalid_bio_start_or_label(tag):
    with pytest.raises(ValueError):
        from_bio('Ada', {'tokens': ['Ada'], 'offsets': [[0,3]], 'ner_tags': [tag]})


def test_o_breaks_i_sequence():
    with pytest.raises(ValueError):
        from_bio('Ada et Mia', {'tokens': ['Ada','et','Mia'], 'offsets': [[0,3],[4,6],[7,10]],
                                'ner_tags': ['B-PERSONNE','O','I-PERSONNE']})


@pytest.mark.parametrize('change', ['empty', 'offset', 'bool_offset', 'unknown', 'task_b'])
def test_invalid_canonical_fields(change):
    s = sample('Ada', [('Ada','PERSONNE')])
    if change == 'empty': s['text'] = ''
    elif change == 'offset': s['entities'][0]['end'] = 2
    elif change == 'bool_offset': s['entities'][0]['start'] = False
    elif change == 'unknown': s['entities'][0]['label'] = 'DATE'
    else: s['entities'][0]['sensitive'] = True
    with pytest.raises(ValueError):
        validate_sample(s)


def test_normalization_apostrophes_and_unicode():
    assert normalize("  D’ARcY\n É  ") == normalize("d'arcy E\u0301")


def test_entity_substitution_cannot_cross_splits():
    a = sample('Le mandat de Ada engage Orbe.', [('Ada','PERSONNE'),('Orbe','ORGANISATION')], 'a', 'template_a')
    b = sample('Le mandat de Mia engage Noro.', [('Mia','PERSONNE'),('Noro','ORGANISATION')], 'b', 'template_b')
    assert skeleton(a) == skeleton(b)
    pairs = near_pairs([a,b])
    assert len(pairs) == 1
    groups = group_samples([a,b], pairs)
    assert len(groups) == 1
    splits = assign(groups)
    assert sum(bool(rows) for rows in splits.values()) == 1


def test_template_variants_group_even_when_lexically_different():
    a = sample('Ada répond.', [('Ada','PERSONNE')], 'a', 'shared')
    b = sample('Un récit interminable décrit les difficultés de Mia.', [('Mia','PERSONNE')], 'b', 'shared')
    assert len(group_samples([a,b], [])) == 1


def test_connected_components_are_transitive():
    rows = [sample(f'{x} répond.', [(x,'PERSONNE')], x, x) for x in ('Ada','Mia','Éva')]
    groups = group_samples(rows, [{'left':'Ada','right':'Mia'}, {'left':'Mia','right':'Éva'}])
    assert len(groups) == 1 and len(groups[0]) == 3
