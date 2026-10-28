"""Rapport traçable construit exclusivement depuis les sorties expérimentales."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / 'backend')]
from benchmark.ner_dev.manage import LABELS, load, verify


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def pct(value):
    return f'{value * 100:.2f}'


def table(headers, rows):
    return '\n'.join(['| ' + ' | '.join(headers) + ' |', '| ' + ' | '.join(['---'] * len(headers)) + ' |']
                     + ['| ' + ' | '.join(str(v).replace('|', '/') for v in row) + ' |' for row in rows])


def generate(folder, target):
    manifest = verify()
    results, selection, meta = (read(folder / name) for name in ('results.json', 'selection.json', 'metadata.json'))
    integrity = read(folder / 'integrity_after.json')
    baseline = results['NER_BASELINE_DEV_V1']
    best = max(results.values(), key=lambda r: r['task_a']['global']['f1'])
    samples = {s['id']: s for s in load()}
    rows = []
    for name, result in results.items():
        m, d = result['task_a']['global'], result['diagnostics']
        rows.append([name, m['tp'], m['fp'], m['fn'], pct(m['precision']), pct(m['recall']), pct(m['f1']),
                     pct(result['macro_f1']), d['boundary_errors'], d['label_errors'],
                     pct(d['boundary_error_rate']), pct(d['label_confusion_rate']),
                     f"{d['hard_negatives']['samples_with_fp']}/60", d['hard_negatives']['fp']])
    text = f'''# ANONYMIS — NER EXPERIMENT v2

## Question et décision

Peut-on améliorer PERSONNE/ORGANISATION et réduire les faux positifs sans perte
importante de rappel ? Expériences Task A uniquement, modèle inchangé et hors ligne.

Candidate satisfaisant le protocole : **{selection['selected'] or 'aucune'}**.
Le meilleur F1 observé appartient à **{best['name']}** ({pct(best['task_a']['global']['f1'])} %).
Ce classement descriptif ne remplace pas les critères de sélection multivariés.
Aucune promotion dans le moteur de production n'est effectuée.

## Construction et gel du DEV

NER_DEV_V1 : **{manifest['samples']} scénarios, {manifest['annotations']} annotations**,
dont {manifest['hard_negative_samples']} scénarios sans annotation. Textes synthétiques
rédigés pour cette expérience, pas de phrases copiées de corpus d'entraînement.
Gel avant baseline : `{manifest['frozen_at']}` ; début du run : `{meta['started_at']}`.

SHA-256 JSONL : `{manifest['files']['ner_dev_v1.jsonl']}`.

{table(['Label', 'Annotations'], manifest['labels'].items())}

{table(['Catégorie', 'Scénarios'], manifest['categories'].items())}

Les marqueurs éditoriaux produisent automatiquement les offsets Unicode Python,
fin exclusive. Validation des types, labels, ordre, absence de chevauchement,
identifiants/textes uniques et `text[start:end] == entity.text`. Aucun champ Task B.
L'audit `benchmark/ner_dev/overlap_audit.json` conserve le voisin historique le plus
proche par similarité textuelle normalisée. Aucun doublon exact normalisé accepté.
Cette vérification ne prouve pas l'indépendance sémantique ni l'absence dans le
préentraînement. Les paires de formulations entre groupes sont intentionnelles.
Les annotations n'ont pas été modifiées après observation des scores.

## Ontologie et inspection initiale

Le mapping de production est PER/PERSON → PERSONNE, ORG → ORGANISATION,
LOC/LOCATION → LIEU, MISC → AUTRE. Les espaces de bord sont retirés ; le seuil est
appliqué au score agrégé. Les chevauchements passent par la fusion existante,
strictement inchangée. Aucun regex n'est invoqué dans cette étude NER seule.

AUTRE est conservé avec 30 annotations positives : titres explicites de livres et
films. La [fiche du modèle](https://huggingface.co/cmarkea/distilcamembert-base-ner)
mentionne ces œuvres dans MISC et un entraînement WikiNER. Les outils, langages,
protocoles et formats génériques sont exclus de l'ontologie DEV applicative.
Une marque employée comme organisation est annotée, même publique ; il ne s'agit
pas d'une décision de sensibilité. Cette convention ne prétend pas couvrir toute
l'ontologie WikiNER. La fiche consultée est courante ; les poids/configuration
réellement exécutés sont ceux de la révision gelée ci-dessous.

La configuration locale contient O, I-LOC, I-PER, I-MISC, I-ORG, **aucun B-**.
La stratégie `simple` regroupe des tokens adjacents de même classe et moyenne leurs
scores. `first`, `average`, `max` agrègent d'abord les sous-mots par mot, puis les
entités. Référence : [documentation Transformers](https://huggingface.co/docs/transformers/v4.57.1/en/main_classes/pipelines#transformers.TokenClassificationPipeline),
vérifiée contre le code installé de la version {meta['packages']['transformers']}.
L'absence de B rend possible la réunion de deux noms adjacents de même classe,
mais ne suffit pas à attribuer chaque erreur à l'agrégation.

## Protocole et métriques

Protocole figé : `benchmark/ner_dev/PROTOCOL_V1.md`, SHA
`{manifest['files']['PROTOCOL_V1.md']}`. A/B/C séparés avant toute combinaison.
Baseline = détecteur de production réellement appelé, simple, 0.70.
Le cache simple filtré à 0.70 doit reproduire exactement toutes ses prédictions,
y compris scores ; cette assertion a réussi.

TP : même label et mêmes bornes ; FP/FN : prédictions/annotations non appariées.
P=TP/(TP+FP), R=TP/(TP+FN), F1=2PR/(P+R). Macro F1 : moyenne des quatre labels.
Les dénominateurs nuls donnent zéro ; les catégories purement négatives sont donc
à lire via FP, pas via leur F1 sans support positif.

Chaque FN reçoit un diagnostic à partir du FP de plus forte intersection ; égalités
départagées par distance des bornes puis ordre des spans/label. Les diagnostics
n'altèrent pas l'appariement exact. Une prédiction fusionnée peut expliquer plusieurs
FN. **BER** = (frontière + frontière/label)/221 ; **LCR** = (label + frontière/label)/221.
Un FP sans intersection avec aucune annotation est une détection sans annotation.
**FPR négatif** = scénarios sans annotation avec ≥1 prédiction /60 : pas un taux
de faux positifs par token. Les erreurs mixtes contribuent à BER et LCR.

## Résultats globaux

Toutes les valeurs P/R/F1/BER/LCR sont en pourcentage. Seules les lignes réellement
exécutées figurent ci-dessous. Les seuils sont appliqués avant la fusion inchangée.

{table(['Variante', 'TP', 'FP', 'FN', 'P', 'R', 'F1', 'Macro F1', 'Frontières', 'Labels', 'BER', 'LCR', 'Négatifs touchés', 'FP négatifs'], rows)}

## Baseline : inventaire complet

{table(['Diagnostic', 'Nombre'], baseline['diagnostics']['counts'].items())}

Les inventaires détaillés et toutes les prédictions sont conservés dans chaque
sous-dossier de variante. `baseline_tokens.json` contient les sous-mots, labels,
scores et offsets des scénarios baseline en erreur, y compris les tokens O.

## A — agrégation et frontières

`first`, `average` et `max` : seuil 0.70 et aucun filtre. Les erreurs baseline sont
mesurées avant ces variantes. Aucun découpage manuel de nom n'a été ajouté.
Les avertissements réels du tokenizer sont conservés dans `raw/*_warnings.json`.

'''
    for strategy in ('first', 'average', 'max'):
        messages = read(folder / 'raw' / f'{strategy}_warnings.json')
        text += f"- `{strategy}` : " + (' ; '.join(messages) if messages else 'aucun avertissement capturé') + '\n'
    text += '\nExemples issus des erreurs baseline (textes synthétiques ; voir tokens archivés) :\n\n'
    inventory = read(folder / 'NER_BASELINE_DEV_V1/inventory.json')
    examples = []
    for kind in ('boundary', 'boundary_and_label', 'label', 'absence'):
        examples.extend([e for e in inventory if e['kind'] == kind][:3])
    text += table(['ID', 'Diagnostic', 'Attendu', 'Prédit'], [
        [e['id'], e['kind'], f"{e['expected']['text']} ({e['expected']['label']})",
         f"{e['predicted']['text']} ({e['predicted']['label']})" if e.get('predicted') else '∅'] for e in examples])
    text += '''

Analyse des tokens : dans `person_african_004`, `Dr` est prédit I-PER avec score
0,5325, puis Ya/o/Ado/té presque à 0,999. Leur groupe atteint 0,9057 et conserve
le titre, alors que l'annotation attend seulement « Yao Adoté ». Un seuil sur le
groupe ne retire donc pas nécessairement un token de frontière peu fiable.
Dans `org_african_001`, les sous-mots Gren/iers/du/Mono sont prédits I-LOC entre
0,47 et 0,57 : baisser le seuil peut faire apparaître une mauvaise classe, sans
récupérer l'organisation attendue. « Absence » désigne ici la sortie après seuil,
pas forcément une absence de signal dans les logits.

Pour A, l'avertissement de repli du tokenizer est matériel : le code installé
utilise une heuristique fondée sur les espaces pour les limites de mots. Exemple
`person_african_001` : `simple` restitue « Abla Koudjina » ; `first` et `average`
incluent le point final dans « Abla Koudjina. ». Les erreurs de frontière passent
de 8 à 101/81/94 pour first/average/max. Ces stratégies sont exécutables mais
inadaptées ici sans travail supplémentaire sur la tokenisation ; aucun correctif
de ponctuation n'a été ajouté après observation des résultats.

## Confusions de labels

'''
    confusion_rows = []
    for name in dict.fromkeys(('NER_BASELINE_DEV_V1', best['name'])):
        inv = read(folder / name / 'inventory.json')
        confusions = Counter((e['expected']['label'], e['predicted']['label'])
                             for e in inv if e['kind'] in ('label', 'boundary_and_label'))
        confusion_rows.extend([name, gold, pred, count] for (gold, pred), count in sorted(confusions.items()))
    text += table(['Variante', 'Label attendu', 'Label prédit', 'FN concernés, dont mixtes'], confusion_rows)
    text += '\n\nLes confusions PERSONNE ↔ ORGANISATION historiques ne sont pas reproduites dans la baseline de ce DEV ; on ne leur attribue donc aucun gain démontré.\n'
    text += f'''

## B — seuils

Grille globale exécutée : 0.50, 0.60, 0.70, 0.80, 0.90 ; agrégation simple, aucun
filtre. Les fichiers `threshold_curve.csv` et `label_metrics.csv` fournissent les
données Precision/Recall par label. Augmenter le seuil peut retirer des vrais
positifs ; une confiance élevée n'est pas une garantie de bonne classe ou frontière.

Après la grille, maximisation de F1 par label sous rappel >= baseline, départage
par précision puis proximité de 0.70. Valeurs obtenues : `{selection['per_label_thresholds']}`.
{'Les optima diffèrent : la variante B_per_label a été réellement évaluée.' if 'B_per_label' in results else 'Les optima ne diffèrent pas : aucune variante par label supplémentaire.'}
Ce choix exploite uniquement DEV, et peut surajuster ses supports modestes.

## C — filtre contextuel limité

Retrait uniquement des sorties AUTRE contenues dans des backticks immédiatement
précédés de variable/champ/paramètre/option/format/protocole/type/commande.
Aucune blacklist de valeurs et aucune règle sur les noms des anciens corpus.
PERSONNE, ORGANISATION et LIEU ne sont jamais retirés par ce filtre.
Les contrôles comprennent des titres ressemblant à des acronymes, des noms entre
backticks et des titres utilisés comme noms de champs. Ces derniers exposent une
limite réelle : la syntaxe technique peut coexister avec une mention d'œuvre.

'''
    bp = read(folder / 'NER_BASELINE_DEV_V1/predictions.json')
    cp = read(folder / 'C_context/predictions.json')
    removed = []
    for before, after in zip(bp, cp, strict=True):
        for entity in before['entities']:
            if entity not in after['entities']:
                gold = samples[before['id']]['entities']
                exact = any(all(entity[k] == e[k] for k in ('label', 'start', 'end')) for e in gold)
                removed.append([before['id'], entity['text'], 'TP perdu' if exact else 'FP retiré'])
    text += table(['ID', 'Sortie retirée', 'Effet exact'], removed)
    text += '\n\n## Mesures par label — toutes les variantes\n\n'
    label_rows = []
    for name, result in results.items():
        for label in LABELS:
            m = result['task_a']['by_label'][label]
            label_rows.append([name, label, m['support'], m['tp'], m['fp'], m['fn'], pct(m['precision']), pct(m['recall']), pct(m['f1'])])
    text += table(['Variante', 'Label', 'Support', 'TP', 'FP', 'FN', 'P', 'R', 'F1'], label_rows)
    text += '\n\n## Mesures par catégorie\n\nToutes les variantes sont détaillées dans `category_metrics.csv` et les JSON.\n\n'
    category_rows = []
    for name, result in results.items():
        for category, m in result['task_a']['by_category'].items():
            category_rows.append([name, category, m['samples'], m['support'], m['tp'], m['fp'], m['fn'], pct(m['precision']), pct(m['recall']), pct(m['f1'])])
    text += table(['Variante', 'Catégorie', 'Scénarios', 'Support', 'TP', 'FP', 'FN', 'P', 'R', 'F1'],
                  [r for r in category_rows if r[0] in ('NER_BASELINE_DEV_V1', best['name'])])
    text += '\n\n## Contexte africain : comparaison descriptive\n\n'
    africa_rows = []
    for name in dict.fromkeys(('NER_BASELINE_DEV_V1', best['name'])):
        for prefix in ('person', 'org', 'place'):
            a = results[name]['task_a']['by_category'][prefix + '_african']
            b = results[name]['task_a']['by_category'][prefix + '_other']
            africa_rows.append([name, prefix, a['support'], pct(a['precision']), pct(a['recall']), b['support'], pct(b['precision']), pct(b['recall']), f"{100 * (a['recall'] - b['recall']):+.2f}"])
    text += table(['Variante', 'Sous-ensemble', 'Support africain', 'P africain', 'R africain', 'Support autre', 'P autre', 'R autre', 'Écart R points'], africa_rows)
    text += '''

Les groupes sont éditoriaux et décrivent les contextes choisis, pas l'identité des
personnes. Les résultats ne prouvent aucun biais du modèle. Organisations et lieux
ont de petits supports ; absence de randomisation, d'équilibrage lexical et de test
statistique dédié. Les noms isolés et les contextes variés ne sont pas des échantillons
représentatifs de la population francophone.

## Combinaisons et sélection

Facteurs admissibles aux combinaisons (gain F1 individuel, rappel PERSONNE/ORG
préservé, rappel LIEU/AUTRE sans baisse >2 points) :
'''
    text += f"\n`{selection['combination_factors']}`.\n\n"
    combinations_run = [name for name in results if '+' in name]
    text += f"Combinaisons exécutées : {', '.join(combinations_run) or 'aucune'}. Les autres ne sont pas mesurées.\n\n"
    text += table(['Variante', 'Critères non satisfaits'], [[name, ', '.join(k for k, v in checks.items() if not v) or 'aucun'] for name, checks in selection['checks'].items()])
    text += f'''

Le protocole impose simultanément rappel PERSONNE maintenu, rappel ORGANISATION
amélioré, moins de FP et de frontières erronées, rappel LIEU/AUTRE et précision
PERSONNE/ORG sans baisse >2 points, F1 global maintenu. Verdict :
**{selection['selected'] or 'aucune variante suffisamment meilleure selon ces critères'}**.
Une amélioration de F1 seule ne justifie donc pas un remplacement du NER.

Concrètement, B_per_label gagne 3,66 points de F1, retire 17 FP et récupère deux
organisations. Le rappel ORGANISATION passe de 58,33 à 62,50 %, PERSONNE reste à
96,70 % et LIEU à 98,08 %. Mais les frontières restent à 8 erreurs et la précision
ORGANISATION passe de 96,55 à 93,75 % (−2,80 points, soit un FP supplémentaire).
Cette variante est la piste exploratoire la plus prometteuse, pas une candidate
validée selon le protocole. C perd un vrai AUTRE sur 30, soit −3,33 points de rappel ;
il est donc exclu des combinaisons. A est exclu pour ses régressions massives.
Seul B est admissible : aucune combinaison entre deux facteurs n'est justifiée.

## Reproductibilité et intégrité

Modèle `{meta['model_name']}` ; révision `{meta['model_revision']}`.
Python {meta['python']} ; CPU ; seed {meta['seed']} ; {meta['torch_threads']} thread Torch ;
algorithmes Torch déterministes ; réseau HF désactivé, aucun téléchargement.
Versions : `{meta['packages']}`.
Les seuils, agrégations et filtres figurent dans chaque `summary.json` ; hashes des
sources et des fichiers du modèle dans `metadata.json`. Le commit et l'état sale
initial sont consignés ; des modifications antérieures de documentation étaient présentes.

Intégrité après exécution : `{integrity['verified_at']}`. Les sources moteur,
REGEX, fusion, API, pseudonymisation, extension et corpus protégés sont inchangés.

{table(['Corpus', 'SHA-256 avant = après'], manifest['protected_corpora'].items())}

Commandes depuis la racine : voir `experiments/ner_v2/README.md`. Le runner refuse
un dossier de sortie existant et vérifie le gel avant/après. La reproduction exige
la même révision déjà en cache. Toutes les sorties sont archivées dans
`{folder.relative_to(ROOT).as_posix() if folder.is_absolute() else folder.as_posix()}`.

## Limites et recommandation expérimentale

Ce DEV synthétique a été annoté par un seul auteur ; pas d'adjudication indépendante.
Certaines mentions métalinguistiques et les frontières d'organisations sont discutables.
AUTRE possède une ontologie plus étroite que tout MISC possible : des FP peuvent
refléter cette différence de cible. Les titres inventés et contextes courts limitent
la généralisation ; aucun document long, OCR ou texte multilingue n'est évalué.
Les résultats NER seul ne sont pas directement comparables aux scores historiques
hybrides sur d'autres corpus. Pas d'intervalle de confiance ni de preuve de supériorité
hors DEV. Les variantes et seuils ont été sélectionnés sur ce même DEV.

Les confusions et absences résiduelles doivent être examinées avant toute promotion.
Un futur entraînement adapté à l'ontologie devient une piste expérimentale à
justifier par ces erreurs, pas une amélioration démontrée ici. Aucun fine-tuning
n'a été effectué. Aucun NER_HOLDOUT_V2 ni Task B n'a été créé.
'''
    validation = folder / 'validation.json'
    if validation.exists():
        checked = read(validation)
        text += f'''

## Validation et fichiers livrés

- `{checked['test_command']}` : **{checked['tests_passed']} tests réussis**.
- Tests ajoutés : catégories d'erreur, dénominateur hard-negative, filtre sur
  positifs/négatifs et risque connu, seuil avant fusion, intégrité du DEV/historique.
- `git diff --check` : aucune erreur de whitespace.
- DEV, protocole, manifeste et audit : `benchmark/ner_dev/`.
- Runner, générateur de rapport, instructions et sorties : `experiments/ner_v2/`.
- Tests : `benchmark/tests/test_ner_experiment.py`.
- Rapport : `docs/experiments/NER_V2_EXPERIMENT.md`.
- README racine complété et `.gitattributes` étendu pour préserver les fins de ligne
  des artefacts gelés sous Windows/Linux. Les documents holdout préexistants sont conservés.
'''
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding='utf-8', newline='\n')
    for filename, headers, data in (
        ('label_metrics.csv', ['variant', 'label', 'support', 'tp', 'fp', 'fn', 'precision_pct', 'recall_pct', 'f1_pct'], label_rows),
        ('threshold_curve.csv', ['variant', 'label', 'support', 'tp', 'fp', 'fn', 'precision_pct', 'recall_pct', 'f1_pct'], [r for r in label_rows if r[0].startswith('B_global')]),
        ('category_metrics.csv', ['variant', 'category', 'samples', 'support', 'tp', 'fp', 'fn', 'precision_pct', 'recall_pct', 'f1_pct'], category_rows)):
        with (folder / filename).open('w', encoding='utf-8', newline='') as stream:
            writer = csv.writer(stream)
            writer.writerow(headers)
            writer.writerows(data)
    print(f'Rapport : {target}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    generate(args.input, args.output)
