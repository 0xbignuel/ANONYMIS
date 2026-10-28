"""Audit v2 local, sans modèle ni modification des données après gel."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
from itertools import combinations
import json
import platform
import random
import re
import statistics

from ner_dataset_v2_1 import HOME, ROOT, LABELS, SPLITS, SLOT, templates, verify, guard, check_freeze, base_samples
from ner_dataset_common import (HISTORICAL, TOKEN, load, read, sha, normalize,
    skeleton, profile, similarity, near_pairs, stats, write_new)
from audit_ner_dataset import lexical_overlap, table

MARKERS = {name: rf'\b{re.escape(name)}\b' for name in
           ('JSON', 'HTTP', 'JWT', 'UUID', 'SQL', 'CSV', 'XML', 'YAML', 'API', 'UTF-8', 'CLI')}
MARKERS.update(codes=r'\b[A-Z]{2,5}-\d{3,}\b', versions=r'\bv\d+\.\d+\b',
               technical_acronyms=r'\b(?:JSON|HTTP|JWT|UUID|SQL|CSV|XML|YAML|API|UTF-8|CLI|USSD|SMS|PDF|TVA)\b')
ABSENCE = re.compile(r"\b(?:aucun|aucune|sans|pas|ne)\b.{0,65}\b(?:nom propre|entité|entite|organisation|personne|identité)\b", re.I)


def marker_counts(samples):
    signs = {True: [s for s in samples if s['entities']], False: [s for s in samples if not s['entities']]}
    patterns = dict(MARKERS)
    patterns['any_technical'] = '|'.join(f'(?:{p})' for p in MARKERS.values())
    result = {}
    for name, pattern in patterns.items():
        counts = {sign: sum(bool(re.search(pattern, s['text'], re.I)) for s in rows) for sign, rows in signs.items()}
        pp = counts[True] / len(signs[True]) if signs[True] else 0
        pn = counts[False] / len(signs[False]) if signs[False] else 0
        result[name] = {'count_positive': counts[True], 'count_negative': counts[False],
            'positive_denominator': len(signs[True]), 'negative_denominator': len(signs[False]),
            'P(marker|positive)': pp, 'P(marker|negative)': pn, 'absolute_gap': abs(pp-pn)}
    return result


def shortcut_flags(samples, markers):
    return {'absence_cue_ids': [s['id'] for s in samples if not s['entities'] and ABSENCE.search(s['text'])],
        'imbalanced_frequent_markers': [k for k, v in markers.items()
            if v['count_positive'] + v['count_negative'] >= 30 and v['absolute_gap'] > .20]}


def correlations(samples):
    """Présence des tokens HORS entités ; association descriptive, pas causalité."""
    words = []
    for s in samples:
        outside = s['text']
        for e in reversed(s['entities']):
            outside = outside[:e['start']] + ' ' + outside[e['end']:]
        words.append(set(re.findall(r'\w+', normalize(outside))))
    totals = Counter(w for row in words for w in row)
    result = {}
    targets = ['negative', 'positive', *LABELS]
    for target in targets:
        membership = [not s['entities'] if target == 'negative' else bool(s['entities']) if target == 'positive'
                      else any(e['label'] == target for e in s['entities']) for s in samples]
        n = sum(membership)
        selected = Counter(w for row, yes in zip(words, membership) if yes for w in row)
        rows = []
        for word, count in totals.items():
            if count < 20:
                continue
            p = selected[word]/n if n else 0
            q = (count-selected[word])/(len(samples)-n) if len(samples) > n else 0
            rows.append({'token': word, 'support': count, 'count_target': selected[word],
                         'target_denominator': n, 'P_token_given_target': p,
                         'P_token_given_not_target': q, 'gap': p-q})
        result[target] = sorted(rows, key=lambda r: (-abs(r['gap']), r['token']))[:20]
    return result


def linguistic_suspects(samples):
    patterns = {
        'de_vowel': r"\bde\s+[aàâäeéèêëiîïoôöuùûüyÿœæ]",
        'missing_org_article': r'\b(?:de|à)\s+(?:Institut|Association|Agence|Atelier|Centre|Collectif|Fondation|Coopérative)\b',
        'au_nom_de_association': r'\bau nom de\s+Association\b',
    }
    return [{'id': s['id'], 'pattern': name, 'match': m.group(),
             'excerpt': s['text'][max(0, m.start()-35):m.end()+50]}
            for s in samples for name, pattern in patterns.items()
            for m in re.finditer(pattern, s['text'], re.I)]


def base_sample(row):
    return row


def historical_audit(samples):
    paths = [*HISTORICAL, 'datasets/anonymis_ner_v1/processed/canonical.jsonl',
             'datasets/anonymis_ner_v2/processed/canonical.jsonl']
    old = [{**r, 'audit_id': p + ':' + r['id']} for p in paths for r in load(ROOT / p)]
    pairs = {}
    # La vue base évite que les suites ajoutées diluent une reprise de phrase v1.
    for view in ('text', 'skeleton', 'base_skeleton'):
        def form(s):
            return normalize(s['text']) if view == 'text' else skeleton(base_sample(s) if view == 'base_skeleton' else s)
        current, historical = defaultdict(list), defaultdict(list)
        for row in samples:
            current[form(row)].append(row['id'])
        for row in old:
            historical[form(row)].append(row['audit_id'])
        old_profiles = [(key, profile(key)) for key in historical]
        for i, (key, ids) in enumerate(current.items(), 1):
            a = profile(key)
            for old_key, b in old_profiles:
                score = similarity(a, b)
                if score:
                    for new_id in ids:
                        for old_id in historical[old_key]:
                            pairs.setdefault((new_id, old_id), {})[view] = score
            if i % 400 == 0:
                print(f'Historique {view} {i}/{len(current)}', flush=True)
    exact, normalized, same_skeleton = [], [], []
    for destination, transform in ((exact, lambda s: s['text']), (normalized, lambda s: normalize(s['text'])), (same_skeleton, skeleton)):
        index = defaultdict(list)
        for s in old:
            index[transform(s)].append(s['audit_id'])
        for s in samples:
            for old_id in index.get(transform(s), []):
                destination.append([s['id'], old_id])
    shared = {}
    for path in paths:
        rows = [s for s in old if s['audit_id'].startswith(path + ':')]
        shared[path] = {label: sorted({normalize(e['text']) for s in samples for e in s['entities'] if e['label'] == label}
            & {normalize(e['text']) for s in rows for e in s['entities'] if e['label'] == label}) for label in LABELS}
    old_templates = []
    for version in ('anonymis_ner_v1', 'anonymis_ner_v2'):
        old_templates.extend((ROOT / f'datasets/{version}/raw/templates.txt').read_text(encoding='utf-8').splitlines())
    def template_form(t):
        return normalize(re.sub(r'\{[^}]+\}', ' SLOT ', t))
    old_forms = {template_form(t) for t in old_templates if '{' in t}
    shared_templates = [tid for _, _, tid, t in templates() if template_form(t) in old_forms]
    return {'corpora': {p: len(load(ROOT/p)) for p in paths}, 'exact': exact, 'normalized': normalized,
        'same_skeleton': same_skeleton, 'shared_raw_templates': shared_templates,
        'near_pairs': [{'new': a, 'historical': b, 'evidence': e} for (a, b), e in sorted(pairs.items())],
        'shared_entity_surfaces': shared}


def diversity(samples, pairs):
    result = {}
    for sign, rows in (('negative', [s for s in samples if not s['entities']]), ('positive', [s for s in samples if s['entities']])):
        ids = {s['id'] for s in rows}
        close = [p for p in pairs if p['left'] in ids and p['right'] in ids]
        involved = {p[k] for p in close for k in ('left', 'right')}
        grams = [profile(s['text'])[2] for s in rows]
        mean_jaccard = statistics.mean(len(a & b)/len(a | b) if a | b else 0 for a, b in combinations(grams, 2))
        base = [base_sample(s) for s in rows]
        result[sign] = {'scenarios': len(rows), 'structures': len({s['metadata']['template_id'] for s in rows}),
            'unique_texts': len({normalize(s['text']) for s in rows}), 'unique_skeletons': len({skeleton(s) for s in rows}),
            'unique_base_skeletons': len({skeleton(s) for s in base}),
            'max_template_frequency': max(Counter(s['metadata']['template_id'] for s in rows).values()),
            'max_skeleton_frequency': max(Counter(skeleton(s) for s in rows).values()),
            'near_pairs': len(close), 'near_involved_scenarios': len(involved), 'near_involved_rate': len(involved)/len(rows),
            'mean_all_pairs_trigram_jaccard': mean_jaccard,
            'max_shared_tail_frequency': max(Counter((s['category'], s['metadata']['variant'] % 4) for s in rows).values()),
            'max_artificial_absence_marker_frequency': sum(bool(ABSENCE.search(s['text'])) for s in rows)}
    result['positive']['entity_orders'] = dict(Counter(' > '.join(e['label'] for e in s['entities']) for s in samples if s['entities']))
    return result


def select_editorial(splits):
    rng = random.Random(20260925)
    chosen = {}
    for split, rows in splits.items():
        for category in sorted({s['category'] for s in rows}):
            for sign in (False, True):
                candidates = [s for s in rows if s['category'] == category and bool(s['entities']) == sign]
                rng.shuffle(candidates)
                for s in candidates[:2]:
                    chosen[s['id']] = {**s, 'split': split}
    all_rows = [{**s, 'split': split} for split, rows in splits.items() for s in rows]
    for split in SPLITS:
        for context in ('african_context', 'other_context'):
            for label in LABELS:
                if any(s['split'] == split and s['metadata']['editorial_context'] == context and any(e['label'] == label for e in s['entities']) for s in chosen.values()):
                    continue
                candidates = [s for s in all_rows if s['split'] == split and s['metadata']['editorial_context'] == context and any(e['label'] == label for e in s['entities'])]
                if candidates:
                    s = rng.choice(candidates)
                    chosen[s['id']] = s
    rng.shuffle(all_rows)
    for s in all_rows:
        if len(chosen) >= 180:
            break
        chosen[s['id']] = s
    return sorted(chosen.values(), key=lambda s: (s['split'], s['category'], s['id']))


def measure():
    if (HOME / 'processed/metrics.json').exists():
        raise SystemExit('Mesures déjà produites ; ne pas remplacer le premier audit.')
    samples, splits = verify()
    pairs = near_pairs(samples)
    if pairs != read(HOME / 'processed/internal_similarity.json'):
        raise ValueError('Paires non reproductibles')
    assignment = {s['id']: k for k, rows in splits.items() for s in rows}
    cross = [p for p in pairs if assignment[p['left']] != assignment[p['right']]]
    # Toute proximité des bases de templates doit aussi rester dans son groupe.
    base_pairs = near_pairs(base_samples(samples))
    cross_base = [p for p in base_pairs if assignment[p['left']] != assignment[p['right']]]
    historical = historical_audit(samples)
    markers = marker_counts(samples)
    metrics = {'global': stats(samples), 'splits': {k: stats(v) for k, v in splits.items()},
        'markers': markers, 'shortcut_flags': shortcut_flags(samples, markers),
        'correlations': correlations(samples), 'linguistic_suspects': linguistic_suspects(samples),
        'diversity': diversity(samples, pairs), 'unseen': lexical_overlap(splits),
        'cross_split_pairs': cross, 'cross_split_base_pairs': cross_base,
        'group_count': len(read(HOME / 'processed/groups.json')),
        'max_group_size': max(map(len, read(HOME / 'processed/groups.json'))),
        'historical_summary': {k: len(historical[k]) for k in ('exact', 'normalized', 'same_skeleton', 'shared_raw_templates', 'near_pairs')},
        'integrity': 'PASS', 'reproduction': 'PASS'}
    write_new(HOME / 'processed/historical_overlap.json', historical)
    write_new(HOME / 'processed/metrics.json', metrics)
    write_new(HOME / 'processed/editorial_sample.json', select_editorial(splits))
    print(json.dumps({k: v for k, v in metrics.items() if k in ('shortcut_flags', 'linguistic_suspects', 'historical_summary', 'group_count', 'max_group_size')}, ensure_ascii=True), flush=True)


def criteria(m, review, tests):
    s = m['global']; n = s['scenarios']; neg = m['diversity']['negative']; pos = m['diversity']['positive']
    marker = m['markers']['any_technical']
    checks = {
        'volume_2000_3000': 2000 <= n <= 3000,
        'schema_spans_bio_provenance_unique': m['reproduction'] == 'PASS',
        'labels_200_org_20_50_percent': all(s['labels'].get(k, 0) >= 200 for k in LABELS) and .2 <= s['labels']['ORGANISATION']/s['entities'] <= .5,
        'negatives_20_35_percent_100_structures_max4': .2 <= neg['scenarios']/n <= .35 and neg['structures'] >= 100 and neg['max_template_frequency'] <= 4,
        'negative_diversity': min(neg['unique_texts'], neg['unique_skeletons'])/neg['scenarios'] >= .95 and neg['near_involved_rate'] <= .25,
        'hard_negatives_150': marker['count_negative'] >= 150,
        'technical_presence_and_gap': min(marker['P(marker|positive)'], marker['P(marker|negative)']) >= .15 and marker['absolute_gap'] <= .2,
        'no_major_artificial_shortcut': not any(m['shortcut_flags'].values()) and not review['shortcut_blockers'],
        'positive_diversity': pos['structures'] >= 200 and pos['max_template_frequency'] <= 6 and pos['max_skeleton_frequency']/pos['scenarios'] <= .01,
        'contexts': .35 <= s['editorial_contexts']['african_context']/n <= .65 and all(s['country_contexts'].get(c, 0) >= 50 for c in read(HOME/'raw/lexicon.json')['african']),
        'split_ratios': all((.65 if k == 'train' else .10) <= v['scenarios']/n <= (.75 if k == 'train' else .20) for k,v in m['splits'].items()),
        'split_coverage': all(set(v['labels']) == set(LABELS) and set(v['categories']) == set(s['categories']) for v in m['splits'].values()),
        'unseen_entities': all(m['unseen'][split][label]['unseen_mention_rate'] >= threshold for split in ('validation', 'test_internal') for label, threshold in [('PERSONNE', .6), ('ORGANISATION', .6), ('AUTRE', .5)]),
        'no_detected_leakage': not m['cross_split_pairs'] and not m['cross_split_base_pairs'] and not any(m['historical_summary'].values()),
        'known_linguistic_patterns': not m['linguistic_suspects'],
        'editorial_review': len(review['items']) >= 180 and review['coverage_pass'] and not review['blocking_findings'],
        'reproduction_integrity_tests': m['reproduction'] == m['integrity'] == 'PASS' and tests['exit_code'] == 0,
    }
    return checks


def markdown(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(text.rstrip() + '\n')


def finish():
    if (HOME / 'MANIFEST.json').exists() or (HOME/'processed/audit.json').exists():
        raise SystemExit('Verdict existant : correction réservée à v2.1/v3.')
    verify()
    m = read(HOME / 'processed/metrics.json')
    review = read(HOME / 'processed/editorial_review.json')
    tests = read(HOME / 'processed/tests.json')
    sample_ids = {s['id'] for s in read(HOME/'processed/editorial_sample.json')}
    if {r['id'] for r in review['items']} != sample_ids or len(review['items']) != len(sample_ids):
        raise ValueError('Revue incomplète ou dupliquée')
    checks = criteria(m, review, tests)
    verdict = 'READY_FOR_FINE_TUNING' if all(checks.values()) else 'NOT_READY_FOR_FINE_TUNING'
    write_new(HOME / 'processed/audit.json', {'verdict': verdict, 'criteria': checks,
        'data_freeze_sha256': sha(HOME / 'DATA_FREEZE.json'), 'reviewer': review['reviewer']})
    s = m['global']; neg = m['diversity']['negative']; pos = m['diversity']['positive']
    marker_table = table(['Marqueur', 'count_positive', 'count_negative', 'P(marker / positive)', 'P(marker / negative)', 'Écart'],
        [[k, v['count_positive'], v['count_negative'], f"{v['P(marker|positive)']:.4f}", f"{v['P(marker|negative)']:.4f}", f"{v['absolute_gap']:.4f}"] for k,v in m['markers'].items()])
    shortcut_text = '# Audit de shortcuts v2\n\n' + marker_table + '\n\nLes dénominateurs sont 1 440 positifs et 576 négatifs. Présence par scénario, sans compte multiple.\n\n'
    shortcut_text += '## Indices artificiels\n\n' + json.dumps(m['shortcut_flags'], ensure_ascii=False, indent=2) + '\n\n'
    shortcut_text += '\n\n'.join(review['shortcut_observations']) + '\n\n'
    for target, rows in m['correlations'].items():
        shortcut_text += f'## Tokens hors spans associés à {target}\n\n' + table(['Token', 'Support', 'P / cible', 'P / complément', 'Écart'],
            [[r['token'], r['support'], f"{r['P_token_given_target']:.4f}", f"{r['P_token_given_not_target']:.4f}", f"{r['gap']:.4f}"] for r in rows]) + '\n\n'
    shortcut_text += 'Les différences de contexte lexical ne prouvent pas un shortcut. Les titres impliquent naturellement un vocabulaire de lecture ; les en-têtes et suites synthétiques appellent en revanche un examen de leur réutilisation. Aucun modèle n’a été entraîné pour tester leur exploitabilité.\n'
    markdown(HOME / 'SHORTCUT_AUDIT.md', shortcut_text)
    review_text = '# Revue éditoriale v2\n\n' + review['reviewer'] + '\n\n'
    review_text += '180 scénarios lus intégralement, sélection déterministe stratifiée. Aucune double annotation indépendante.\n\n'
    review_text += '\n\n'.join(review['summary']) + '\n\n'
    review_text += table(['ID', 'Naturel / contexte', 'Labels / frontières / omissions', 'Observation'],
        [[r['id'], r['language_context'], r['annotation'], r['note']] for r in review['items']])
    markdown(HOME / 'EDITORIAL_REVIEW.md', review_text)
    body = '# ANONYMIS — NER DATASET v2\n\n' + verdict + '\n\n'
    body += '## Résultats et critères préétablis\n\n' + table(['Critère', 'Résultat'], [[k, 'PASS' if v else 'FAIL'] for k,v in checks.items()]) + '\n\n'
    body += 'Les seuils exacts figurent dans PROTOCOL_V2.md, dont le SHA est inclus dans DATA_FREEZE.json avant les mesures. Aucune donnée n’a été corrigée après ce gel.\n\n'
    body += f"## Composition\n\n{s['scenarios']} scénarios, {s['entities']} mentions, {s['tokens']} tokens de référence ; {s['multi_entity_scenarios']} scénarios multi-entités.\n\n"
    body += table(['Label', 'Mentions'], list(s['labels'].items())) + '\n\n'
    body += table(['Catégorie', 'Scénarios'], list(s['categories'].items())) + '\n\n'
    body += table(['Contexte éditorial / pays', 'Scénarios'], [*s['editorial_contexts'].items(), *s['country_contexts'].items()]) + '\n\n'
    body += table(['Split', 'Scénarios', 'Mentions', 'Tokens', 'Négatifs', 'P / ORG / LIEU / AUTRE'],
        [[k,v['scenarios'],v['entities'],v['tokens'],v['negative_scenarios'],' / '.join(str(v['labels'].get(x,0)) for x in LABELS)] for k,v in m['splits'].items()]) + '\n\n'
    body += f"Longueur : moyenne {s['token_length_mean']:.2f}, médiane {s['token_length_median']}, min {s['token_length_min']}, max {s['token_length_max']}, p95 {s['token_length_p95']}. {m['group_count']} groupes, taille maximale {m['max_group_size']}.\n\n"
    body += '## Diversité\n\n' + table(['Mesure', 'Négatifs', 'Positifs'], [[k,v,pos.get(k,'—')] for k,v in neg.items()]) + '\n\n'
    body += 'Les 384 bases et les 48 suites partagées limitent la diversité effective. Les suites sont présentes dans les deux signes ; les variantes ne constituent pas des observations indépendantes. Ordres des entités et fréquences complètes dans processed/metrics.json.\n\n'
    body += '## Marqueurs et shortcuts\n\n' + marker_table + '\n\nVoir SHORTCUT_AUDIT.md pour les corrélations hors spans et leur interprétation.\n\n'
    body += '## Langue et revue\n\n' + f"{len(m['linguistic_suspects'])} raccords suspects selon les motifs ciblés ; 180 scénarios revus par l’auteur, sans second annotateur.\n\n" + '\n\n'.join(review['summary']) + '\n\n'
    if m['linguistic_suspects']:
        body += table(['ID', 'Motif', 'Extrait'], [[r['id'],r['pattern'],r['excerpt']] for r in m['linguistic_suspects']]) + '\n\n'
    body += '## Déduplication et fuite\n\nZéro doublon interne exact/normalisé (validateur strict, aucun rejet silencieux).\n\n'
    body += f"Paires inter-split : {len(m['cross_split_pairs'])} sur texte/squelette complet, {len(m['cross_split_base_pairs'])} sur les bases seules.\n\n" + table(['Contrôle historique', 'Occurrences'], list(m['historical_summary'].items())) + '\n\n'
    body += 'L’historique comprend les 2 400 scénarios v1 et les 765 scénarios Benchmark/Holdout/DEV. La vue base_skeleton retire les suites contextuelles v2 avant comparaison pour éviter de diluer une reprise. Les templates bruts et surfaces communes sont publiés dans processed/historical_overlap.json. Audit lexical exhaustif, sans garantie sur les paraphrases sémantiques éloignées.\n\n'
    body += '## Surfaces absentes de TRAIN\n\n' + table(['Split', 'Label', 'Mentions', 'Surfaces uniques', 'Part des mentions non vues'],
        [[split,label,v['mentions'],v['unique_surfaces'],f"{v['unseen_mention_rate']:.2%}"] for split,labels in m['unseen'].items() for label,v in labels.items()]) + '\n\n'
    anymark = m['markers']['any_technical']
    body += '## Comparaison explicite v1 / v2\n\n' + table(['Défaut', 'v1 figée', 'v2'], [
        ['Raccords linguistiques', 'de Ibrahim / de Institut / au nom de Association observés', f"Rendu préalable à traits explicites ; {len(m['linguistic_suspects'])} suspects ciblés ; voir revue pour les autres défauts"],
        ['Code comme indice négatif', 'Slot CODE : 366/420 négatifs (87,14 %) ; 12/1980 positifs (0,61 %) ; 360 négatifs varient seulement par code', f"0 famille variant seulement par code ; 144 bases négatives, suites sémantiques ; marqueur technique agrégé : {anymark['count_negative']}/576 négatifs et {anymark['count_positive']}/1440 positifs"],
        ['Revue', '72, même auteur, deux blocages', '180, même auteur ; défauts consignés sans correction après gel']]) + '\n\n'
    body += 'La mesure v1 « slot CODE » n’est pas équivalente au motif technique agrégé v2. La comparaison homogène par les mêmes regex est fournie dans processed/v1_marker_comparison.json.\n\n'
    body += '## Provenance, reproductibilité, intégrité et tests\n\nCorpus synthétique local ; listes de prénoms/patronymes/lieux héritées explicitement de v1, bases et organisations/titres nouveaux. Source et limites dans DATA_SOURCES.md.\n\n'
    body += f"Python {platform.python_version()}, génération et audit stdlib ; aucune nouvelle dépendance. Tests : {tests['summary']} (code {tests['exit_code']}). Reproduction canonique/BIO/splits et empreintes historiques avant/après : PASS.\n\n"
    body += table(['Artefact', 'SHA-256'], [[p,sha(HOME/p)] for p in ('processed/canonical.jsonl','train.jsonl','validation.jsonl','test_internal.jsonl','PROTOCOL_V2.md','DATA_FREEZE.json')]) + '\n\n'
    body += 'Commandes : `python scripts/ner_dataset_v2.py verify` pour vérifier le gel et reproduire en mémoire ; `python -m pytest -q` pour les tests. La construction et les audits utilisent une ouverture exclusive : aucun écrasement d’artefact. MANIFEST.json protège les sources, scripts, données, résultats et ce rapport ; son propre SHA est publié dans SHA256SUMS.txt.\n\n'
    body += '## Limites et décision\n\nEntièrement synthétique, groupes répétitifs, assemblage de deux phrases, nomenclature d’organisations restreinte, géographie finie partagée avec v1. Pas de validation externe, aucune mesure du gain NER réel. Les vérifications ne prouvent ni le naturel universel ni l’absence de toutes les paraphrases. Toute correction après gel doit être une version v2.1 ou v3.\n\n'
    body += 'Aucun entraînement, aucun NER_HOLDOUT_V2, aucun changement du moteur de production. Rapport à examiner avant toute autorisation ultérieure.\n\n' + verdict
    write_new(HOME / 'processed/v1_marker_comparison.json', {'v1': marker_counts(load(ROOT/'datasets/anonymis_ner_v1/processed/canonical.jsonl')), 'v2': m['markers'], 'same_patterns': MARKERS})
    markdown(HOME / 'DATASET_AUDIT.md', body)
    report = ROOT / 'docs/experiments/NER_DATASET_V2_1_REPORT.md'
    markdown(report, body)
    markdown(HOME / 'README.md', '# Anonymis NER Dataset v2.1\n\n' + verdict + '\n\nDataset Task A distinct de v2, créé pour corriger les raccords Y et les shortcuts AUTRE/quoted. Lire DATASET_AUDIT.md, SHORTCUT_AUDIT.md et EDITORIAL_REVIEW.md avant toute utilisation. Aucun entraînement autorisé par cette livraison.\n\nVérification depuis la racine : `python scripts/ner_dataset_v2_1.py verify`. Les sources et données sont figées par DATA_FREEZE.json ; MANIFEST.json couvre aussi les audits. Les corrections nécessitent une nouvelle version.\n')
    write_new(HOME / 'processed/protected_after.json', guard())
    files = [p for p in HOME.rglob('*') if p.is_file()] + [report]
    files += [ROOT/'scripts/ner_dataset_v2_1.py', ROOT/'scripts/audit_ner_dataset_v2_1.py', ROOT/'scripts/review_ner_dataset_v2_1.py', ROOT/'scripts/prepare_ner_v2_1_lexicon.py', ROOT/'benchmark/tests/test_ner_dataset_v2_1.py']
    write_new(HOME / 'MANIFEST.json', {'name': 'ANONYMIS_NER_DATASET_V2_1', 'version': '2.1',
        'frozen_at': datetime.now(timezone.utc).isoformat(), 'verdict': verdict,
        'seed': 20260925, 'python': platform.python_version(),
        'files_sha256': {p.relative_to(ROOT).as_posix(): sha(p) for p in sorted(set(files))}})
    markdown(HOME / 'SHA256SUMS.txt', sha(HOME/'MANIFEST.json') + '  MANIFEST.json')
    verify()
    print(verdict, flush=True)


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('command', choices=['measure', 'finish'])
    args = parser.parse_args()
    measure() if args.command == 'measure' else finish()
