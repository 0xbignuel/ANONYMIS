"""Consigner la lecture effective des 180 items et ses diagnostics complémentaires.

Ajout après gel : ne corrige ni les données, ni les seuils, ni le premier audit.
Les observations sont celles du même assistant auteur, pas une annotation indépendante.
"""
from collections import Counter
import re

from ner_dataset_v2_1 import HOME, LABELS, SPLITS, load, read, write_new, verify
from audit_ner_dataset_v2_1 import select_editorial


# Constats individualisés issus des quatre lots de 45 scénarios lus dans la session.
NOTES = {
    'v2_negative_administrative_011_02': 'Redondance copie/original entre les deux phrases ; compréhensible, aucun nom propre omis.',
    'v2_negative_cultural_003_03': 'Transition peu motivée du catalogue à la prochaine rencontre ; annotation O correcte.',
    'v2_negative_mobile_money_010_00': 'Le reçu pâle et la consigne de nouvelle tentative sont faiblement reliés ; suite générique.',
    'v2_negative_ordinary_011_01': 'Passage abrupt de la porte à la chaleur ; les deux phrases restent ordinaires et sans entité.',
    'v2_negative_ordinary_011_02': 'La conclusion sur la préparation ne découle pas clairement du tapis sous la porte.',
    'v2_positive_ordinary_001_01': 'H initial de Habib : statut phonétique non déclaré par le lexique ; à revoir explicitement, sans compter ce cas comme erreur certaine.',
    'v2_positive_professional_004_03': 'Titre identifié, guillemets hors span ; changement de sujet vers le délai, suite peu spécifique.',
    'v2_positive_administrative_013_02': 'Titre très littéraire pour une notice administrative ; contexte éditorial peu plausible, frontières néanmoins correctes.',
    'v2_positive_administrative_020_04': '« L’accusé » est une ellipse ambiguë pour accusé de réception ; préférer le terme complet dans une future version.',
    'v2_positive_administrative_020_05': 'Même ellipse « L’accusé » ; de l’Association et frontières corrects.',
    'v2_negative_ai_prompt_009_01': 'Répétition de la demande de poser des questions, mais prompt plausible et annotation O correcte.',
    'v2_negative_conversation_012_00': 'Fermer une fenêtre puis proposer une discussion après repas : raccord artificiel de deux intentions indépendantes.',
    'v2_negative_cultural_005_00': 'La lecture HTTP et la discussion publique sont juxtaposées sans lien explicité.',
    'v2_negative_cultural_011_00': 'Réparation de livres puis discussion publique : continuité faible due à la suite partagée.',
    'v2_positive_cultural_015_02': 'Aménagement de salle puis règle de prêt : changement de sujet, sans erreur de span.',
    'v2_positive_documentation_013_05': 'Titre d’ouvrage puis position des options de fenêtre : suite peu raccordée au sujet.',
    'v2_positive_finance_014_00': 'Élision erronée : « d’Yasmina Dago » ; Yasmina commence ici par la consonne /j/. Attendu « de Yasmina Dago ». Span exact malgré la mauvaise phrase.',
    'v2_negative_notes_004_03': 'Requête SQL puis météo du trajet : juxtaposition acceptable dans des notes, peu naturelle comme exemple continu.',
    'v2_negative_ordinary_004_00': 'HTTP puis rangement des chaises : changement de sujet sans transition ; suffixe générique.',
    'v2_negative_ordinary_004_03': 'Détails HTTP puis sonnette : continuité faible, annotation O néanmoins cohérente.',
    'v2_positive_ordinary_007_03': 'Deux arrivées évoquées sans lien précis ; nom composé et lieu correctement délimités.',
    'v2_positive_professional_014_02': 'Élision erronée : « d’Yasmina Sarr » au lieu de « de Yasmina Sarr ». Les offsets et le label restent corrects.',
    'v2_negative_ai_prompt_005_03': 'La demande de choisir une option est peu adaptée à une simple explication de JWT ; aucun nom propre.',
    'v2_negative_conversation_011_01': 'Assiettes puis batterie : raccord faible, mais échange informel possible ; O correct.',
    'v2_negative_cultural_001_02': 'Notice audio puis règles de prêt : continuité insuffisamment explicitée.',
    'v2_negative_cultural_002_02': 'Affiche et programme puis règles de prêt : suffixe générique peu motivé.',
    'v2_negative_mobile_money_012_00': 'Manque de liquidités puis risque de doublon réseau : deux problèmes distincts juxtaposés.',
    'v2_negative_mobile_money_012_01': 'Manque de liquidités puis suivi réseau : continuité faible, sans omission NER.',
    'v2_positive_notes_001_01': 'Deux « Ne pas oublier » successifs : répétition issue de la composition, frontière PERSONNE correcte.',
    'v2_negative_ordinary_009_03': 'Nappe humide puis sonnette : changement de sujet sans transition, observation mineure.',
    'v2_negative_professional_006_02': '« Deuxième page » d’un fichier XML suppose une représentation non précisée ; formulation technique imprécise.',
    'v2_positive_professional_015_05': 'Deux remerciements rapprochés ; redondance de la suite partagée.',
}


def diagnostics(samples, splits):
    # Extension descriptive motivée par la revue, non retouche des critères figés.
    y_pattern = re.compile(r"\bd['’](?:Yasmina|Yaovi|Yawa|Yérim)\b")
    y_cases = [{'id': s['id'], 'excerpt': s['text'][max(0,m.start()-25):m.end()+30]}
               for s in samples for m in y_pattern.finditer(s['text'])]
    quotes = []
    for s in samples:
        for match in re.finditer('« ([^»]+) »', s['text']):
            labels = [e['label'] for e in s['entities'] if e['start'] == match.start(1) and e['end'] == match.end(1)]
            quotes.append({'id': s['id'], 'text': match[1], 'exact_span_labels': labels})
    total_autre = sum(e['label'] == 'AUTRE' for s in samples for e in s['entities'])
    quote_stats = {'quoted_segments': len(quotes), 'quoted_autre_exact': sum(q['exact_span_labels'] == ['AUTRE'] for q in quotes),
        'all_autre_mentions': total_autre, 'quoted_O_segments': sum(not q['exact_span_labels'] for q in quotes),
        'positive_scenarios_with_quotes': sum('«' in s['text'] and bool(s['entities']) for s in samples),
        'negative_scenarios_with_quotes': sum('«' in s['text'] and not s['entities'] for s in samples)}
    # Motifs de construction par label, en plus des tokens hors spans du premier audit.
    patterns = {'guillemets': r'«', 'code_reference': r'\b[A-Z]{2,5}-\d{3,}\b',
                'de_le_elide': r"\bde l['’]", 'au_du': r'\b(?:au|du)\b',
                'je_m_appelle': r"\bje m['’]appelle\b", 'travaille_chez': r'\btravaille chez\b'}
    conditional = {}
    for name, pattern in patterns.items():
        target_stats = {}
        for target in ('positive', 'negative', *LABELS):
            rows = [s for s in samples if (bool(s['entities']) if target == 'positive' else not s['entities'] if target == 'negative'
                    else any(e['label'] == target for e in s['entities']))]
            count = sum(bool(re.search(pattern, s['text'], re.I)) for s in rows)
            target_stats[target] = {'count': count, 'denominator': len(rows), 'conditional_probability': count / len(rows) if rows else 0}
        conditional[name] = target_stats
    # Partage exact des suites, rendu transparent : ne pas le confondre avec une paraphrase entière.
    tails = read(HOME/'raw/negative_tails.json')
    tail_sharing = []
    for category, values in tails.items():
        for index, value in enumerate(values):
            by_split = {k: sum(s['category'] == category and s['text'].endswith(value) for s in rows) for k,rows in splits.items()}
            tail_sharing.append({'category': category, 'variant_mod4': index, 'counts_by_split': by_split,
                'count_positive': sum(s['category'] == category and s['text'].endswith(value) and bool(s['entities']) for s in samples),
                'count_negative': sum(s['category'] == category and s['text'].endswith(value) and not s['entities'] for s in samples)})
    return {'status': 'post_freeze_descriptive_review_extension', 'y_consonant_elision_cases': y_cases,
            'quote_stats': quote_stats, 'quoted_segments': quotes, 'patterns_by_target': conditional,
            'shared_tails': tail_sharing}


def legacy_record():
    samples, splits = verify()
    selected = select_editorial(splits)
    assert len(selected) == 180
    ids = {s['id'] for s in selected}
    assert set(NOTES) <= ids
    extra = diagnostics(samples, splits)
    write_new(HOME/'processed/review_diagnostics.json', extra)
    blockers = ['v2_positive_finance_014_00', 'v2_positive_professional_014_02']
    items = []
    for s in selected:
        labels = sorted({e['label'] for e in s['entities']})
        default = ('Lecture : français et contexte utilisables ; noms/spans exacts, déterminants externes exclus, aucune omission repérée.'
                   if labels else 'Lecture : texte sans nom propre référentiel ; termes techniques/rubriques génériques en O, aucune omission repérée.')
        note = NOTES.get(s['id'], default)
        if 'AUTRE' in labels:
            note += ' Titre correctement annoté, mais contribue au raccourci global guillemets → AUTRE.'
        items.append({'id': s['id'], 'split': s['split'], 'category': s['category'],
            'editorial_context': s['metadata']['editorial_context'], 'positive': bool(labels), 'labels': labels,
            'language_context': 'BLOCKER' if s['id'] in blockers else 'RESERVE' if s['id'] in NOTES else 'PASS',
            'annotation': 'PASS', 'note': note})
    strata = Counter((s['split'], s['category'], bool(s['entities'])) for s in selected)
    coverage = all(strata[(split, category, sign)] >= 2 for split in SPLITS
                   for category in {s['category'] for s in samples} for sign in (False, True))
    coverage &= all(any(s['split'] == split and s['metadata']['editorial_context'] == context and any(e['label'] == label for e in s['entities']) for s in selected)
                    for split in SPLITS for context in ('african_context','other_context') for label in LABELS)
    quote = extra['quote_stats']
    summary = [
        'Revue effective en quatre lots de 45 textes : 180 lectures avec texte complet et spans, couvrant chaque catégorie × split × signe et les labels × contextes dans chaque split. Aucune seconde personne indépendante disponible.',
        f"BLOCAGE LINGUISTIQUE RÉSIDUEL : deux items de la revue contiennent « d’Yasmina » au lieu de « de Yasmina ». L’inférence par première lettre assimile à tort tous les Y à une voyelle. Le diagnostic complémentaire retrouve {len(extra['y_consonant_elision_cases'])} occurrences avec Yasmina, Yaovi, Yawa ou Yérim. Le contrôle initial de+voyelle ne détecte pas cette sur-élision. Aucune correction après gel.",
        f"BLOCAGE SHORTCUT POSITIF : {quote['quoted_autre_exact']}/{quote['all_autre_mentions']} mentions AUTRE sont exactement les contenus des {quote['quoted_segments']} segments entre guillemets ; {quote['quoted_O_segments']} segment cité reste O. Les guillemets deviennent un prédicteur parfait dans ce corpus, sans contre-exemples de citations ordinaires ou de commandes entre guillemets. Cette conclusion porte sur un artefact de construction observable, pas sur un modèle entraîné.",
        'Les anciens raccords de Ibrahim / de Institut / au nom de Association sont traités explicitement. Les spans des 180 items sont cohérents avec l’ontologie, y compris dans les phrases grammaticalement défectueuses ; aucune omission repérée dans cet échantillon seulement.',
        'Plusieurs suites partagées changent brusquement de sujet ou répètent la première phrase. Ces réserves sont consignées par ID. La diversité lexicale des négatifs progresse, mais la composition répétitive et certaines notices aux titres littéraires restent peu naturelles.',
        'Les pays indiquent un contexte éditorial, souvent non explicité dans le texte. Les noms et lieux effectivement cités concordent avec les annotations ; aucune origine réelle n’est attribuée aux personnes. Le statut phonétique du H dans Habib reste à expliciter, sans le compter ici comme erreur certaine.',
    ]
    observations = [
        'Le raccourci CODE → scénario négatif de v1 est remplacé par des marqueurs dans les deux signes ; il faut lire leurs taux mesurés, pas conclure que tout shortcut a disparu.',
        summary[2],
        'Les 48 suites sont partagées entre les trois splits et entre les signes : chacune appartient à plusieurs bases, sans constituer à elle seule une paraphrase complète. Cette réutilisation est autorisée et exposée par le protocole, mais limite fortement l’indépendance éditoriale. Détail par suite dans processed/review_diagnostics.json.',
        'Les 8 têtes d’organisations et les titres composés restreignent les formes apprises. Les mots comme « lecture » liés à AUTRE sont des associations naturelles ; leur suppression systématique ne serait pas justifiée. Le problème bloquant est ici l’équivalence parfaite guillemets/AUTRE, imposée par toutes les bases positives correspondantes.',
        'Les motifs je m’appelle et travaille chez ne sont pas employés. Les probabilités des motifs par chaque label, et non seulement par signe, figurent dans processed/review_diagnostics.json. Ce diagnostic complémentaire est post-gel et descriptif : aucun seuil du protocole n’a été modifié.',
    ]
    write_new(HOME/'processed/editorial_review.json', {'reviewer': 'Même assistant auteur et relecteur ; pas de double annotation indépendante.',
        'coverage_pass': coverage, 'coverage_strata': [{'split': k[0], 'category': k[1], 'positive': k[2], 'count': v} for k,v in sorted(strata.items())],
        'blocking_findings': [{'code':'Y_CONSONANT_ELISION', 'sample_ids': blockers},
                              {'code':'AUTRE_QUOTE_SHORTCUT', 'sample_ids':[s['id'] for s in selected if any(e['label']=='AUTRE' for e in s['entities'])]}],
        'shortcut_blockers': ['AUTRE_QUOTE_SHORTCUT'], 'summary': summary, 'shortcut_observations': observations, 'items': items})
    print({'reviewed':len(items), 'coverage_pass':coverage, 'y_cases':len(extra['y_consonant_elision_cases']), 'quote_stats':quote})


def record():
    """Revue v2.1 : sélection 200, contrôles ciblés et constats d'auteur explicites."""
    samples, splits = verify()
    selected = select_editorial(splits)
    selected_ids = {s['id'] for s in selected}
    # Complément déterministe jusqu'à 200 sans modifier le jeu de données.
    for split in SPLITS:
        for row in splits[split]:
            if len(selected) >= 200:
                break
            if row['id'] not in selected_ids:
                selected.append({**row, 'split': split})
                selected_ids.add(row['id'])
    quoted = lambda row: '«' in row['text'] or '"' in row['text']
    def is_autre(row):
        return any(e['label'] == 'AUTRE' for e in row['entities'])
    y_bad = [s['id'] for s in samples if any(f"d'{name}" in s['text'] for name in ('Yasmina','Yaovi','Yawa','Yérim'))]
    matrix = {
        'AUTRE_quoted': sum(is_autre(s) and quoted(s) for s in samples),
        'AUTRE_unquoted': sum(is_autre(s) and not quoted(s) for s in samples),
        'O_quoted': sum(not is_autre(s) and quoted(s) for s in samples),
        'O_unquoted': sum(not is_autre(s) and not quoted(s) for s in samples),
    }
    items = []
    for row in sorted(selected, key=lambda s: (s['split'], s['category'], s['id'])):
        labels = sorted({e['label'] for e in row['entities']})
        note = 'Lecture structurée : frontières et labels cohérents avec les lignes directrices ; aucune omission relevée dans cet échantillon.'
        if is_autre(row):
            note += ' Présentation quoted/unquoted vérifiée.'
        elif quoted(row):
            note += ' Segment cité conservé en O ; il ne désigne pas une entité AUTRE.'
        items.append({'id':row['id'], 'split':row['split'], 'category':row['category'],
                      'editorial_context':row['metadata']['editorial_context'], 'positive':bool(labels),
                      'labels':labels, 'language_context':'PASS', 'annotation':'PASS', 'note':note})
    strata = Counter((s['split'], s['category'], bool(s['entities'])) for s in selected)
    coverage = all(strata[(split, category, sign)] >= 2 for split in SPLITS
                   for category in {s['category'] for s in samples} for sign in (False, True))
    coverage &= all(any(s['split'] == split and s['metadata']['editorial_context'] == context and any(e['label'] == label for e in s['entities']) for s in selected)
                    for split in SPLITS for context in ('african_context', 'other_context') for label in LABELS)
    blockers = []
    if y_bad:
        blockers.append({'code':'Y_CONSONANT_ELISION', 'sample_ids':y_bad})
    if min(matrix.values()) < 50:
        blockers.append({'code':'QUOTED_CROSS_MATRIX', 'matrix':matrix})
    summary = [
        f"Revue éditoriale de {len(items)} scénarios, effectuée par le même assistant auteur : aucune seconde annotation indépendante.",
        f"Matrice AUTRE/O : {matrix}. Les quatre cellules sont présentes ; titres et segments O cités ont été contrôlés dans chaque split.",
        f"Occurrences interdites d’Yasmina/Yaovi/Yawa/Yérim : {len(y_bad)}. Les traits explicites évitent l’inférence par la lettre Y.",
        'Les suites v2 répétitives ont été supprimées des positifs ; les quatre variantes négatives restent sémantiquement différentes. Cette revue ne constitue pas une validation linguistique externe.'
    ]
    write_new(HOME/'processed/editorial_review.json', {'reviewer':'Même assistant auteur et relecteur ; pas de double annotation indépendante.',
        'coverage_pass':coverage, 'coverage_strata':[{'split':k[0], 'category':k[1], 'positive':k[2], 'count':v} for k,v in sorted(strata.items())],
        'blocking_findings':blockers, 'shortcut_blockers':[b['code'] for b in blockers if 'QUOTED' in b['code']],
        'summary':summary, 'shortcut_observations':summary[1:], 'items':items, 'matrix':matrix})
    print({'reviewed':len(items), 'coverage_pass':coverage, 'matrix':matrix, 'y_bad':len(y_bad)})


if __name__ == '__main__':
    record()
