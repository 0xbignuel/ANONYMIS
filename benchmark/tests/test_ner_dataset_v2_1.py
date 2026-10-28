"""Régressions de construction/d'audit v2.1, indépendantes du moteur NER."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))
from ner_dataset_v2_1 import Name, prefix, render, build, HOME, guard, verify, base_samples
from ner_dataset_common import to_bio, from_bio, validate_sample, jsonl_bytes, load, read, similarity, profile
from split_ner_dataset import group_samples, assign
from audit_ner_dataset_v2_1 import marker_counts, shortcut_flags, linguistic_suspects, select_editorial


@pytest.mark.parametrize('name,relation,expected', [
    (Name('Ibrahim Camara', 'PERSONNE'), 'de', "d'"),
    (Name("Jean-Éloi N'Diaye", 'PERSONNE'), 'de', 'de '),
    (Name("Éliette D'Aboville", 'PERSONNE'), 'de', "d'"),
    (Name('Institut Almévane', 'ORGANISATION', 'le'), 'de', "de l'"),
    (Name('Association Coravane', 'ORGANISATION', 'la'), 'a', "à l'"),
    (Name('Centre Lumavane', 'ORGANISATION', 'le'), 'de', 'du '),
    (Name('Fondation Talivane', 'ORGANISATION', 'la'), 'de', 'de la '),
    (Name('Centre Lumavane', 'ORGANISATION', 'le'), 'a', 'au '),
    (Name('Fondation Talivane', 'ORGANISATION', 'la'), 'a', 'à la '),
    (Name('Centre Lumavane', 'ORGANISATION', 'le'), 'def', 'le '),
    (Name('Fondation Talivane', 'ORGANISATION', 'la'), 'def', 'la '),
    (Name('Institut Almévane', 'ORGANISATION', 'le'), 'def', "l'"),
    (Name('Abidjan', 'LIEU'), 'de', "d'"),
    (Name('Kara', 'LIEU'), 'de', 'de '),
    (Name('Canada', 'LIEU', 'le'), 'a', 'au '),
    (Name('Guinée', 'LIEU', 'la'), 'de', 'de la '),
    (Name("L'Été des voix", 'AUTRE'), 'bare', ''),
    (Name('Hôtel Alba', 'ORGANISATION', 'le', True), 'def', "l'"),
    (Name('Hameau Nord', 'LIEU', 'le', False), 'def', 'le '),
    (Name('Ateliers Réunis', 'ORGANISATION', 'les'), 'de', 'des '),
    (Name('Ateliers Réunis', 'ORGANISATION', 'les'), 'a', 'aux '),
])
def test_declared_grammar(name, relation, expected):
    assert prefix(name, relation) == expected


def test_offsets_and_bio_after_contraction_unicode():
    names = {'P': Name("Ibrahim N'Diaye", 'PERSONNE'),
             'ORG': Name('Association Almévane', 'ORGANISATION', 'la'),
             'WORK': Name("L'Été des voix", 'AUTRE'), 'LOC': Name('Abidjan', 'LIEU')}
    text, entities = render('Les notes {P:de}, au nom {ORG:de}, citent « {WORK} » près {LOC:de}.', names)
    assert text == "Les notes d'Ibrahim N'Diaye, au nom de l'Association Almévane, citent « L'Été des voix » près d'Abidjan."
    sample = {'id': 'test', 'text': text, 'entities': entities}
    bio = to_bio(sample)
    assert from_bio(text, bio) == entities
    assert all(text[e['start']:e['end']] == e['text'] for e in entities)
    assert bio['ner_tags'][bio['tokens'].index('d')] == 'O'
    assert entities[1]['text'].startswith('Association')
    assert entities[2]['text'].startswith("L'")


def test_bad_relation_rejected():
    with pytest.raises(ValueError):
        prefix(Name('Kara', 'LIEU'), 'en')


@pytest.mark.parametrize('firstname', ['Yasmina', 'Yaovi', 'Yawa', 'Yérim'])
def test_explicit_y_consonant_never_elides(firstname):
    assert prefix(Name(firstname + ' Camara', 'PERSONNE', elide=False), 'de') == 'de '


def test_declared_h_behavior_is_not_inferred():
    assert prefix(Name('Hôtel Alba', 'ORGANISATION', 'le', True), 'de') == "de l'"
    assert prefix(Name('Hameau Nord', 'LIEU', 'le', False), 'de') == 'du '


def test_shortcut_detector_catches_code_only_negative_bias():
    rows = [{'id': f'n{i}', 'text': f'Le ticket EX-{100+i} reste ouvert.', 'entities': []} for i in range(40)]
    rows += [{'id': f'p{i}', 'text': 'Une personne répond.', 'entities': [{'label': 'PERSONNE'}]} for i in range(40)]
    assert 'codes' in shortcut_flags(rows, marker_counts(rows))['imbalanced_frequent_markers']
    balanced = rows + [{'id': f'pcode{i}', 'text': f'Le ticket EX-{100+i} arrive.', 'entities': [{'label':'PERSONNE'}]} for i in range(40)]
    assert marker_counts(balanced)['codes']['count_positive'] == 40


def test_absence_cue_and_grammar_audit():
    row = {'id': 'bad', 'text': 'Ce texte ne contient aucun nom propre. Les notes de Ibrahim sont ici.', 'entities': []}
    assert shortcut_flags([row], marker_counts([row]))['absence_cue_ids'] == ['bad']
    assert linguistic_suspects([row])[0]['pattern'] == 'de_vowel'
    assert not linguistic_suspects([{'id': 'ok', 'text': "Les notes d'Ibrahim sont ici."}])


@pytest.fixture(scope='module')
def generated():
    return build()


def test_reproduction_offsets_and_all_labels(generated):
    assert jsonl_bytes(generated) == jsonl_bytes(build())
    assert len(generated) == 2016
    for sample in generated:
        validate_sample(sample)
        assert from_bio(sample['text'], to_bio(sample)) == sample['entities']


def test_negative_variation_is_semantic_not_code(generated):
    negatives = [s for s in generated if not s['entities']]
    assert len({s['text'] for s in negatives}) == 576
    groups = group_samples(negatives, [])
    assert len(groups) == 144 and all(len(g) == 4 for g in groups)
    assert all(len({s['text'] for s in group}) == 4 for group in groups)
    # Les spans sont absents des suites ; la base varie seulement ENTRE familles.
    assert len({s['text'] for s in base_samples(negatives)}) == 144
    assert not shortcut_flags(negatives, marker_counts(negatives))['absence_cue_ids']


def test_markers_present_in_both_signs(generated):
    markers = marker_counts(generated)
    for key in ('JSON', 'HTTP', 'JWT', 'UUID', 'SQL', 'CSV', 'XML', 'API', 'codes', 'versions'):
        assert markers[key]['count_positive'] > 0
        assert markers[key]['count_negative'] > 0


def test_quoted_cross_matrix_and_non_perfect_prediction(generated):
    quoted = lambda s: '«' in s['text'] or '"' in s['text']
    autre = [s for s in generated if any(e['label'] == 'AUTRE' for e in s['entities'])]
    other = [s for s in generated if not any(e['label'] == 'AUTRE' for e in s['entities'])]
    assert sum(quoted(s) for s in autre) >= 50
    assert sum(not quoted(s) for s in autre) >= 50
    assert sum(quoted(s) for s in other) >= 50
    assert sum(not quoted(s) for s in other) >= 50
    assert sum(quoted(s) for s in autre) / len(autre) < .90
    quoted_all = [s for s in generated if quoted(s)]
    assert sum(any(e['label'] == 'AUTRE' for e in s['entities']) for s in quoted_all) / len(quoted_all) < .90


def test_y_forms_and_offsets_in_generated_dataset(generated):
    assert not any("d'Yasmina" in s['text'] or "d'Yaovi" in s['text'] or "d'Yawa" in s['text'] or "d'Yérim" in s['text'] for s in generated)
    for sample in generated:
        assert from_bio(sample['text'], to_bio(sample)) == sample['entities']


def test_transitive_grouping_prevents_near_variant_leak():
    samples = [{'id': name, 'category': 'example', 'metadata': {'template_id': template}} for name, template in [('a', 'one'), ('b','one'), ('c','two'), ('d','three')]]
    groups = group_samples(samples, [{'left':'b', 'right':'c'}])
    assert any({s['id'] for s in g} == {'a','b','c'} for g in groups)
    splits = assign(groups)
    owner = {s['id']: k for k, rows in splits.items() for s in rows}
    assert owner['a'] == owner['b'] == owner['c']


def test_historical_near_detection():
    assert similarity(profile('Le dossier est complet et peut être transmis.'), profile('Le dossier est complet et peut être transmis.'))
    assert not similarity(profile('La pluie tombe sur le toit.'), profile('Configurer un accès au répertoire temporaire.'))


def test_historical_and_v1_integrity():
    assert guard()


def test_frozen_artifacts_and_editorial_strata():
    if not (HOME / 'DATA_FREEZE.json').exists():
        pytest.skip('Gel non encore effectué : test de livraison')
    samples, splits = verify()
    selection = select_editorial(splits)
    assert len(selection) >= 180
    for split in splits:
        for category in {s['category'] for s in samples}:
            for positive in (False, True):
                assert sum(s['split'] == split and s['category'] == category and bool(s['entities']) == positive for s in selection) >= 2
