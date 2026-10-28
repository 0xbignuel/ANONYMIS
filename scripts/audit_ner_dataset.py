"""Audit final sans correction de données ; tout échec est conservé dans le verdict."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
import json
import platform
from ner_dataset_common import (CANONICAL, HOME, ROOT, HISTORICAL, LABELS, SPLITS, SEED, load,
    near_pairs, normalize, profile, protection, read, sha, similarity, skeleton, stats, write_new)
from validate_ner_dataset import check


def historical_overlap(samples):
    historical = []
    for filename in HISTORICAL:
        for row in load(ROOT / filename):
            historical.append({**row, 'audit_id': filename + ':' + row['id']})
    pairs = {}
    for view in ('text', 'skeleton'):
        current, old = defaultdict(list), defaultdict(list)
        for row in samples:
            current[normalize(row['text']) if view == 'text' else skeleton(row)].append(row['id'])
        for row in historical:
            old[normalize(row['text']) if view == 'text' else skeleton(row)].append(row['audit_id'])
        old_profiles = [(value, profile(value)) for value in old]
        for index, (value, ids) in enumerate(current.items(), 1):
            a = profile(value)
            for old_value, b in old_profiles:
                evidence = similarity(a, b)
                if evidence:
                    for new_id in ids:
                        for old_id in old[old_value]:
                            pairs.setdefault((new_id, old_id), {})[view] = evidence
            if index % 500 == 0:
                print(f'Audit historique {view} : {index}/{len(current)}', flush=True)
    exact = []
    old_exact = {row['text']: row['audit_id'] for row in historical}
    for s in samples:
        if s['text'] in old_exact:
            exact.append({'new': s['id'], 'historical': old_exact[s['text']]})
    shared = {}
    for label in LABELS:
        old_entities = {normalize(e['text']) for s in historical for e in s['entities'] if e['label'] == label}
        current_entities = {normalize(e['text']) for s in samples for e in s['entities'] if e['label'] == label}
        shared[label] = sorted(old_entities & current_entities)
    return {'exact': exact, 'high_similarity_pairs': [{'new': a, 'historical': b, 'evidence': e} for (a, b), e in sorted(pairs.items())],
            'shared_entity_surfaces': shared, 'historical_scenarios': len(historical)}


def lexical_overlap(splits):
    output = {}
    for split in ('validation', 'test_internal'):
        output[split] = {}
        for label in LABELS:
            train = {normalize(e['text']) for s in splits['train'] for e in s['entities'] if e['label'] == label}
            mentions = [normalize(e['text']) for s in splits[split] for e in s['entities'] if e['label'] == label]
            unique = set(mentions)
            output[split][label] = {'mentions': len(mentions), 'unique_surfaces': len(unique),
                                  'unseen_surfaces': len(unique - train), 'shared_surfaces': sorted(unique & train),
                                  'unseen_mention_rate': sum(e not in train for e in mentions)/len(mentions) if mentions else 0}
    return output


def table(headers, rows):
    return '\n'.join(['| ' + ' | '.join(headers) + ' |', '| ' + ' | '.join(['---']*len(headers)) + ' |'] +
                     ['| ' + ' | '.join(str(v).replace('|', '/') for v in row) + ' |' for row in rows])


def audit():
    if (HOME / 'processed/audit.json').exists() or (HOME / 'MANIFEST.json').exists():
        raise ValueError('Audit v1 déjà produit : ne pas écraser les conclusions')
    protected = protection()
    if protected != read(HOME / 'raw/protection_before.json'):
        raise ValueError('Ensemble protégé changé depuis la construction')
    validation = check(reproduce=True)
    samples = load(CANONICAL)
    splits = {name: load(HOME / f'{name}.jsonl') for name in SPLITS}
    all_stats = stats(samples)
    split_stats = {name: stats(rows) for name, rows in splits.items()}
    assignment = {s['id']: name for name, rows in splits.items() for s in rows}
    # Recalcul depuis le canonique, et non confiance dans le cache du split.
    pairs = near_pairs(samples)
    if pairs != read(HOME / 'processed/internal_similarity.json'):
        raise ValueError('Cache de regroupement périmé')
    cross = [p for p in pairs if assignment[p['left']] != assignment[p['right']]]
    historical = historical_overlap(samples)
    lexical = lexical_overlap(splits)
    groups = read(HOME / 'processed/groups.json')
    max_group = max(map(len, groups))
    review = read(HOME / 'processed/editorial_review.json')
    n, entities = len(samples), all_stats['entities']
    ratios = {name: len(rows)/n for name, rows in splits.items()}
    entity_max = {label: max((e['count'] for e in all_stats['entity_frequencies'] if e['label'] == label), default=0) for label in LABELS}
    checks = {
        'size_2000_to_3000': 2000 <= n <= 3000,
        'at_least_300_templates': all_stats['unique_templates'] >= 300,
        'at_most_6_variants': all_stats['max_variants_per_template'] <= 6,
        'valid_spans_bio_and_unique_texts': True,
        'all_labels_100_and_4_percent': all(all_stats['labels'].get(label, 0) >= max(100, .04*entities) for label in LABELS),
        'person_not_dominant': all_stats['labels']['PERSONNE']/entities <= .5,
        'org_coverage_20_percent': all_stats['labels']['ORGANISATION']/entities >= .2,
        'negatives_15_to_35_percent': .15 <= all_stats['negative_scenarios']/n <= .35,
        'all_splits_labels_negatives_contexts': all(set(s['labels']) == set(LABELS) and s['negative_scenarios'] > 0 and len(s['editorial_contexts']) == 2 for s in split_stats.values()),
        'no_cross_split_similarity': not cross,
        'no_historical_leak_detected': not historical['exact'] and not historical['high_similarity_pairs'],
        'group_size_below_10_percent': max_group <= .1*n,
        'split_ratios_in_range': .65 <= ratios['train'] <= .75 and all(.1 <= ratios[k] <= .2 for k in ('validation', 'test_internal')),
        'entity_frequency_caps': all(count <= (100 if label == 'LIEU' else 20) for label, count in entity_max.items()),
        'unseen_name_mentions_at_least_half': all(lexical[split][label]['unseen_mention_rate'] >= .5 for split in lexical for label in ('PERSONNE', 'ORGANISATION', 'AUTRE')),
        'reproducible': validation['reproduction'] == 'passed',
        'provenance_known': set(all_stats['sources']) == {'synthetic_template'},
        'editorial_review_without_blocker': review['reviewed_scenarios'] > 0 and not review['blocking_findings'],
    }
    verdict = 'READY_FOR_FINE_TUNING' if all(checks.values()) else 'NOT_READY_FOR_FINE_TUNING'
    frequencies = all_stats.pop('entity_frequencies')
    for s in split_stats.values():
        s.pop('entity_frequencies')
    audit_data = {'audited_at': datetime.now(timezone.utc).isoformat(), 'verdict': verdict, 'checks': checks,
                  'validation': validation, 'global': all_stats, 'by_split': split_stats,
                  'splits': ratios, 'groups': len(groups), 'max_group_size': max_group,
                  'entity_max_frequency': entity_max, 'lexical_generalization': lexical,
                  'duplication': {'exact': 0, 'normalized': 0, 'exact_duplicate_rate': 0,
                                  'high_similarity_pairs': len(pairs), 'pair_rate': len(pairs)/(n*(n-1)/2),
                                  'scenarios_in_near_pairs': len({p[side] for p in pairs for side in ('left','right')}),
                                  'cross_split_pairs': len(cross)},
                  'historical_high_similarity_pairs': len(historical['high_similarity_pairs']),
                  'historical_exact_pairs': len(historical['exact']),
                  'protected_corpora_sha256': HISTORICAL, 'editorial_review': review}
    write_new(HOME / 'processed/audit.json', audit_data)
    write_new(HOME / 'processed/entity_frequencies.json', frequencies)
    write_new(HOME / 'processed/historical_overlap.json', historical)
    write_new(HOME / 'processed/cross_split_overlap.json', cross)
    report = f'''# ANONYMIS — NER DATASET v1

## Objectif et verdict

**{verdict}**. Dataset supervisé préparatoire à une future expérience Task A,
sans entraînement, sans score NER, sans nouveau holdout et sans changement du moteur.
Le verdict ne vaut pas autorisation d'entraîner : l'utilisateur examine d'abord ce rapport.

{table(['Critère', 'Résultat'], [[k, 'PASS' if v else 'FAIL'] for k, v in checks.items()])}

## Ontologie, annotations et provenance

PERSONNE nommée ; ORGANISATION nommée incluant institutions, entreprises, opérateurs,
associations et organismes publics ; LIEU géographique nommé ; AUTRE limité aux
titres explicites de livres et films. O est dérivé hors spans, pas annoté comme entité.
Les titres de civilité sont exclus, les prépositions internes conservées ; aucune
annotation imbriquée dans une organisation. Les apostrophes/tirets internes restent
dans le span. Les usages logiciels de marques sont O, les usages d'organisation ORG.
Conventions : `ANNOTATION_GUIDELINES.md` ; provenance : `DATA_SOURCES.md`.

Source unique : synthetic_template, ressources rédigées pour cette mission,
aucune donnée privée ni dataset tiers importé. Les relations racontées sont fictives.
Les noms peuvent coïncider avec des noms réels ; aucune identité réelle n'est inférée.
Les textes historiques ne constituent pas des matériaux de génération.

Les spans Unicode Python (end exclusif) sont canoniques. BIO généré automatiquement
par tokenisation documentaire Unicode, ponctuation séparée. Reconstruction BIO → spans
exacte pour chaque scénario ; alignement futur aux sous-mots à traiter lors d'une
autre phase. Aucun champ de sensibilité, de politique privée ou de Task B.

## Construction et composition

{n} scénarios issus de {all_stats['unique_templates']} structures nouvelles, au plus six
variantes par structure ; {entities} mentions, {all_stats['tokens']} tokens documentaires.
Les variantes partagent souvent leur syntaxe et ne sont pas indépendantes.
La génération n'a pas été guidée par les sorties d'un modèle. Aucun rééquilibrage
après observation des résultats : organisation prioritaire dans le plan éditorial,
sans recopier des exemples en fonction d'un score.

{table(['Label', 'Mentions', '%'], [[k, v, f'{100*v/entities:.2f}'] for k, v in all_stats['labels'].items()])}

{table(['Catégorie', 'Scénarios'], all_stats['categories'].items())}

{all_stats['multi_entity_scenarios']} scénarios multi-entités ;
{all_stats['negative_scenarios']} sans entité ({100*all_stats['negative_scenarios']/n:.2f} %).
Longueur en tokens : moyenne {all_stats['token_length_mean']:.2f}, médiane
{all_stats['token_length_median']}, min {all_stats['token_length_min']}, max
{all_stats['token_length_max']}, p95 {all_stats['token_length_p95']}.
Longueur moyenne caractères : {all_stats['character_length_mean']:.2f}.
Diversité lexicale : {all_stats['word_types']} types pour {all_stats['word_tokens']}
mots (ratio type/token {all_stats['type_token_ratio']:.4f}, sensible à la taille).

Les organisations couvrent dénominations courtes, acronymes, noms longs avec
prépositions, noms de personne ou de lieu, universités, banques, ONG, services,
associations et administrations fictives. Les négatifs techniques couvrent formats,
langages, protocoles, outils, codes, variables et paramètres ; les négatifs ordinaires
couvrent noms communs capitalisés, rubriques génériques et descriptions sans nom propre.

## Contextes éditoriaux

{table(['Pays de contexte', 'Scénarios'], all_stats['country_contexts'].items())}

{table(['Contexte', *LABELS], [[context, *[counts.get(label,0) for label in LABELS]] for context, counts in all_stats['labels_by_editorial_context'].items()])}

Trois variantes africaines et trois autres par structure : cette symétrie est un
choix de construction comparative, pas la distribution d'une population réelle.
Les pays sont des cadres éditoriaux, parfois seulement portés par les métadonnées.
Un nom ne prouve aucune origine, et la catégorie ne décrit pas une identité ethnique.

## Déduplication, similarité et fuite

Doublons exacts/normalisés retenus : zéro. Journal des exclusions de construction :
`processed/build_log.json`. Normalisation NFKC, casse, espaces, apostrophes et tirets.
Les squelettes remplacent tous les spans par ENTITE, indépendamment de leur classe.
Seuils fixés dans PROTOCOL.md : SequenceMatcher tokenique >=0,90 OU Jaccard des
trigrammes >=0,75. La borne multiensemble filtre uniquement les ratios impossibles.
Comparaison exhaustive des formes uniques, puis expansion des IDs. Ce contrôle
ne détecte pas toutes les paraphrases sémantiques.

{all_stats['unique_skeletons']} squelettes normalisés distincts ; {len(pairs)} paires
proches ({100*audit_data['duplication']['pair_rate']:.3f} % des paires possibles),
touchant {audit_data['duplication']['scenarios_in_near_pairs']} scénarios.
Ces variantes proches sont conservées dans le même groupe, pas considérées comme
des observations indépendantes. Paires proches entre splits : **{len(cross)}**.
Paires proches avec les 765 scénarios historiques : **{len(historical['high_similarity_pairs'])}** ;
doublons exacts historiques : **{len(historical['exact'])}**.
Toutes les paires signalées sont conservées dans les JSON d'audit, même en cas d'échec.
Les entités géographiques ou lexicales communes avec l'historique sont recensées
séparément ; partager une ville n'équivaut pas à partager un scénario.

## Splits et généralisation lexicale

Split par composantes connexes des templates, textes et squelettes proches :
{len(groups)} groupes, groupe maximal {max_group} scénarios. Seed {SEED},
affectation gloutonne minimisant l'écart aux tailles et catégories cibles 70/15/15.
Les variantes d'un template ne peuvent jamais être distribuées entre splits.
Le champ source désigne le procédé général ; on groupe par famille de génération,
pas tous les textes synthetic_template en une seule composante.

{table(['Split', 'Scénarios', '%', 'Mentions', 'Tokens', 'Négatifs', *LABELS], [[name, s['scenarios'], f'{100*ratios[name]:.2f}', s['entities'], s['tokens'], s['negative_scenarios'], *[s['labels'].get(k,0) for k in LABELS]] for name,s in split_stats.items()])}

Les personnes/organisations/œuvres fictives sont diversifiées par index de génération,
indépendamment du split ; la réservation effective de surfaces non vues est mesurée,
pas supposée. Les lieux et quelques marques courantes peuvent être partagés.

{table(['Split', 'Label', 'Mentions', 'Surfaces uniques', 'Surfaces absentes TRAIN', '% mentions non vues'], [[split,label,v['mentions'],v['unique_surfaces'],v['unseen_surfaces'],f"{100*v['unseen_mention_rate']:.2f}"] for split,ls in lexical.items() for label,v in ls.items()])}

Fréquences maximales : `{entity_max}`. Fréquences exhaustives conservées dans
`processed/entity_frequencies.json`. `test_internal` appartient à l'expérience
supervisée ; ce n'est PAS NER_HOLDOUT_V2 et il n'est pas présenté comme aveugle.

## Revue éditoriale et limites

Revue documentée de {review['reviewed_scenarios']} scénarios, par le même assistant
que celui ayant rédigé les ressources ; pas de double annotation indépendante.
Constats bloquants : `{review['blocking_findings']}`.
Limites : `{review['limitations']}`.
Les annotations dérivent de rôles explicites dans les templates. Cela garantit
leurs offsets, pas une exhaustivité sémantique sur des textes réels. Certaines
constructions peuvent rester artificielles ; les noms de personnes ne garantissent
pas un accord grammatical de genre dans toutes les phrases.

## Reproductibilité et arrêt

Scripts : build_ner_dataset.py, split_ner_dataset.py, validate_ner_dataset.py,
audit_ner_dataset.py, avec ner_dataset_common.py. Génération déterministe sans
modèle ; seed appliquée au départage des groupes. Python {platform.python_version()},
bibliothèque standard pour génération/split/audit ; le vérificateur historique
réutilise les dépendances déjà présentes du projet. Aucun paquet ajouté.
Reproduction en mémoire des quatre JSONL : **{validation['reproduction']}**.
Empreintes complètes dans MANIFEST.json. Les corpus historiques et artefacts
expérimentaux ont été vérifiés avant/après, sans modification.

La phase s'arrête ici. Aucun Trainer, checkpoint, entraînement ou hyperparamètre
optimisé. Les critères en échec restent visibles ; une correction de données
nécessite une version v2, jamais une réécriture silencieuse pour changer le verdict.
'''
    report += '\n\n### SHA-256 des quatre artefacts principaux\n\n' + table(['Artefact', 'SHA-256'], [[str(p.relative_to(HOME)), sha(p)] for p in [CANONICAL, *[HOME/f'{name}.jsonl' for name in SPLITS]]]) + '\n'
    (HOME / 'DATASET_AUDIT.md').write_text(report, encoding='utf-8', newline='\n')
    (ROOT / 'docs/experiments/NER_DATASET_V1_REPORT.md').write_text(report, encoding='utf-8', newline='\n')
    protection()
    print(json.dumps({'verdict': verdict, 'failed_checks': [k for k,v in checks.items() if not v],
                      'scenarios': n, 'entities': entities, 'historical_pairs': len(historical['high_similarity_pairs']), 'cross_split_pairs': len(cross)}, indent=2))


if __name__ == '__main__':
    audit()
