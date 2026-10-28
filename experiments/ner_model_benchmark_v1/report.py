"""Tableaux et recommandation à partir des seuls résultats DEV archivés."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / 'backend')]
from benchmark.ner_dev.manage import LABELS
from experiments.ner_model_benchmark_v1.run import HOME, candidate_checks, read, verify
from experiments.ner_model_benchmark_v1.prepare import sha
from experiments.ner_v2.report import table, pct


def export_csv(path, headers, rows):
    with path.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(headers)
        writer.writerows(rows)


def generate(folder, target):
    manifest = verify()
    records = read(HOME / 'downloads.json')
    results, metadata = {}, {}
    for record in records:
        key = record['key']
        complete = read(folder / key / 'complete.json')
        metadata[key] = read(folder / key / 'metadata.json')
        if not complete['integrity_verified'] or complete['dev_sha256'] != manifest['dev_sha256']:
            raise ValueError('Résultat incomplet ou mauvais DEV')
        if metadata[key]['manifest_sha256'] != sha(HOME / 'manifest.json'):
            raise ValueError('Manifeste différent entre modèles')
        results[key] = read(folder / key / 'summaries.json')
    if read(folder / 'distilcamembert/complete.json')['baseline_exact_match'] is not True:
        raise ValueError('Baseline non reproduite')
    primary = {key: r['0.70'] for key, r in results.items()}
    baseline = primary['distilcamembert']
    checks = {r['key']: candidate_checks(primary[r['key']], baseline, 'AUTRE' in r['mapping'].values())
              for r in records if r['key'] != 'distilcamembert'}
    eligible = [key for key, values in checks.items() if all(values.values())]
    chosen = max(eligible, key=lambda key: primary[key]['task_a']['global']['f1']) if eligible else None
    best_full = max(primary, key=lambda key: primary[key]['task_a']['global']['f1'])
    best_common = max(primary, key=lambda key: primary[key]['common_three_labels']['task_a']['global']['f1'])
    selection = {'candidate_full_ontology': chosen, 'highest_full_f1': best_full,
                 'highest_common_f1': best_common, 'checks': checks, 'threshold': .7,
                 'scope': 'DEV only; no production promotion'}
    (folder / 'selection.json').write_text(json.dumps(selection, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')

    model_rows, mapping_rows = [], []
    for record in records:
        key, meta = record['key'], metadata[record['key']]
        source = f"https://huggingface.co/{record['repo']}/blob/{record['revision']}/README.md"
        model_rows.append([f"[{key}]({source})", record['license'], record['family'],
                           f"{meta['num_hidden_layers']} × {meta['hidden_size']}",
                           f"{meta['parameters']:,}".replace(',', ' '), f"{record['weight_bytes'] / 1e6:.2f}", record['language_scope']])
        mapping_rows.append([key, ', '.join(meta['native_labels'].values()),
                             ', '.join(f'{k}→{v}' for k, v in record['mapping'].items()),
                             'supporté via MISC' if 'MISC' in record['mapping'] else 'non supporté'])
    global_rows, common_rows, label_rows, category_rows, curve_rows, diagnostic_rows = [], [], [], [], [], []
    for key, summary in primary.items():
        m, d = summary['task_a']['global'], summary['diagnostics']
        global_rows.append([key, m['tp'], m['fp'], m['fn'], pct(m['precision']), pct(m['recall']), pct(m['f1']),
                            pct(summary['macro_f1']), d['boundary_errors'], d['label_errors'],
                            pct(d['boundary_error_rate']), pct(d['label_confusion_rate'])])
        common = summary['common_three_labels']
        m = common['task_a']['global']
        common_rows.append([key, m['support'], m['tp'], m['fp'], m['fn'], pct(m['precision']), pct(m['recall']), pct(m['f1']), pct(common['macro_f1'])])
        diagnostic_rows.append([key, *[d['counts'][c] for c in ('absence', 'label', 'boundary', 'boundary_and_label', 'unannotated_prediction')]])
        for label in LABELS:
            m = summary['task_a']['by_label'][label]
            label_rows.append([key, label, m['support'], m['tp'], m['fp'], m['fn'], pct(m['precision']), pct(m['recall']), pct(m['f1'])])
        for category, m in summary['task_a']['by_category'].items():
            category_rows.append([key, category, m['samples'], m['support'], m['tp'], m['fp'], m['fn'], pct(m['precision']), pct(m['recall']), pct(m['f1'])])
        for threshold, s in results[key].items():
            m = s['task_a']['global']
            curve_rows.append([key, threshold, m['tp'], m['fp'], m['fn'], pct(m['precision']), pct(m['recall']), pct(m['f1']),
                               pct(s['common_three_labels']['task_a']['global']['f1']), s['diagnostics']['hard_negatives']['samples_with_fp']])
    negatives = []
    for key, s in primary.items():
        n = s['diagnostics']['hard_negatives']
        negatives.append([key, n['samples'], n['samples_with_fp'], pct(n['sample_fp_rate']), n['fp'],
                          *[s['hard_negative_fp_by_label'][label] for label in LABELS]])
    operational = []
    for key, meta in metadata.items():
        timing, mem = meta['timing'], meta['memory_after_inference']
        operational.append([key, f"{meta['load_seconds']:.2f}", f"{timing['total_seconds']:.2f}",
                            f"{timing['median_ms']:.2f}", f"{timing['p95_ms']:.2f}",
                            f"{mem['peak_working_set_bytes'] / 2**20:.1f}" if mem['available'] else 'indisponible'])
    text = f'''# NER MODEL BENCHMARK v1

## Résultat et périmètre

Quatre modèles évalués sur **NER_DEV_V1 uniquement**, aux mêmes réglages principaux.
Meilleur F1 complet à 0.70 : **{best_full}**. Meilleur F1 sur les trois labels
communs : **{best_common}**. Candidat satisfaisant tous les critères de remplacement
complet : **{chosen or 'aucun'}**. Aucune modification du moteur de production.
Il s'agit de résultats de développement observés, pas d'une validation indépendante.

## Sélection des modèles et sources

{table(['Modèle / fiche épinglée', 'Licence déclarée', 'Famille', 'Couches × dimension', 'Paramètres comptés', 'Poids Mo décimaux', 'Langues NER'], model_rows)}

DistilCamemBERT sert de référence légère ; CamemBERT apporte une comparaison
française non distillée avec le même inventaire. mBERT et XLM-R apportent deux
architectures multilingues et des labels BIO, sans nouvelle dépendance.
Les deux modèles français sont entraînés sur WikiNER français ; les deux Davlan
sur dix langues, avec Europeana Newspapers pour le français. Ces faits proviennent
des fiches liées ci-dessus ; leurs scores publiés ne sont pas repris comme scores
Anonymis. Les licences MIT/AFL-3.0 sont déclarées par les auteurs, archivées avec
leurs fiches : ce n'est pas une analyse juridique des jeux d'entraînement.
Les poids safetensors, configurations et tokenizers réellement utilisés sont
inventoriés et hachés dans `downloads.json`. Taille des poids ≠ mémoire nécessaire.

{table(['Modèle', 'Révision', 'Tokenizer'], [[r['key'], r['revision'], metadata[r['key']]['tokenizer']] for r in records])}

## Ontologie et mapping

{table(['Modèle', 'Labels natifs', 'Mapping', 'AUTRE'], mapping_rows)}

O reste hors entité. Les préfixes B-/I- sont interprétés par le pipeline, avant
mapping de la classe. Tout label inconnu provoque une erreur. Aucun label absent
n'est fabriqué ; aucune règle particulière pour un nom ou un terme technique.
AUTRE conserve le sens du DEV : titres nommés de livres/films. MISC est plus large
dans les corpus d'entraînement : un FP peut signaler ce décalage d'ontologie.
Les logiciels et protocoles utilisés génériquement restent des négatifs DEV.

**Écart fiche/configuration détecté avant inférence** : les modèles Davlan exposent
aussi B-DATE/I-DATE, contrairement à la description à trois classes de leurs fiches.
DATE est explicitement hors de l'ontologie évaluée, jamais converti en AUTRE ou
DATE_NAISSANCE. Les sorties natives sont conservées dans `native_predictions.json`.
Groupes exclus avant seuil, par modèle :
`{ {key: meta['excluded_native_groups'] for key, meta in metadata.items()} }`.

## Protocole et corpus

265 scénarios synthétiques français, **221 annotations** : PERSONNE 91,
ORGANISATION 48, LIEU 52, AUTRE 30 ; **60 scénarios négatifs**.
SHA-256 DEV : `{manifest['dev_sha256']}`.
Protocole, sources et registre figés le `{manifest['frozen_at']}`.
Le corpus et les anciennes expériences n'ont pas été réannotés ou ajustés.
Benchmark v1 et Holdout v1 sont seulement vérifiés par empreinte, jamais évalués.

CPU float32, seed 0, un thread Torch et interop, batch 1, agrégation simple,
stride 64, seuil principal **0.70**, aucun filtre contextuel. Modèles séparés en
processus distincts, cinq échauffements sur les mêmes premiers exemples, puis un
passage chronométré. Chargement local, `trust_remote_code=False`, safetensors,
HF hors ligne pendant l'inférence. Seuls les poids et métadonnées ont été téléchargés.
La normalisation des espaces et la fusion NER de production sont réutilisées.
La référence reproduit exactement les prédictions baseline antérieures, scores inclus.

## Définitions des métriques

Appariement exact label + bornes Unicode Python, fin exclusive. P=TP/(TP+FP),
R=TP/(TP+FN), F1=2PR/(P+R), zéro si dénominateur nul. Macro F1 : moyenne des
quatre labels pour la vue complète, des trois labels pour la vue commune.
BER = FN avec frontière erronée /221 ; LCR = FN avec label erroné /221.
Un FN est diagnostiqué à partir du FP de plus forte intersection, puis de la
distance minimale des bornes ; erreurs mixtes dans les deux taux. Une prédiction
fusionnée peut expliquer plusieurs FN ; cela ne modifie pas les TP/FP/FN exacts.
FPR négatif = scénarios négatifs avec ≥1 FP /60, pas un taux par token.

## Résultats complets — quatre labels, seuil 0.70

P/R/F1, BER et LCR en %. Les 30 AUTRE restent dans le dénominateur, même pour les
modèles qui ne les prennent pas en charge : aucune omission n'est cachée.

{table(['Modèle', 'TP', 'FP', 'FN', 'P', 'R', 'F1', 'Macro F1', 'Frontières', 'Labels', 'BER', 'LCR'], global_rows)}

## Vue complémentaire — trois labels communs

Même corpus de 265 textes ; annotations ET prédictions AUTRE retirées de cette
vue uniquement, donc **191 annotations**. Ce score ne mesure pas la couverture
complète d'Anonymis. Une prédiction AUTRE à la place d'une organisation demeure
un FN organisation, mais n'est plus un FP dans cette projection.

{table(['Modèle', 'Support', 'TP', 'FP', 'FN', 'P', 'R', 'F1', 'Macro F1'], common_rows)}

## Résultats par label

{table(['Modèle', 'Label', 'Support', 'TP', 'FP', 'FN', 'P', 'R', 'F1'], label_rows)}

## Hard negatives

Les mêmes 60 négatifs originaux servent à tous les modèles ; les textes avec un
titre AUTRE ne sont jamais ajoutés artificiellement à ce groupe.

{table(['Modèle', 'Scénarios', 'Avec FP', 'FPR %', 'FP', 'FP PERSONNE', 'FP ORG', 'FP LIEU', 'FP AUTRE'], negatives)}

## Erreurs de frontières et de labels

{table(['Modèle', 'Absence', 'Label seul', 'Frontière seule', 'Mixte', 'FP sans annotation'], diagnostic_rows)}

'''
    confusion_rows, examples = [], []
    for key in primary:
        inv = read(folder / key / 'inventory.json')
        counter = Counter((e['expected']['label'], e['predicted']['label']) for e in inv if e['kind'] in ('label', 'boundary_and_label'))
        confusion_rows.extend([key, gold, pred, count] for (gold, pred), count in sorted(counter.items()))
        for kind in ('boundary', 'label', 'absence'):
            example = next((e for e in inv if e['kind'] == kind), None)
            if example:
                examples.append([key, example['id'], kind, example['expected']['text'], example.get('predicted', {}).get('text', '∅') if example.get('predicted') else '∅'])
    text += table(['Modèle', 'Attendu', 'Prédit', 'FN concernés'], confusion_rows)
    text += '\n\nExemples sélectionnés par ordre du corpus, pas par préférence de modèle :\n\n'
    text += table(['Modèle', 'ID', 'Diagnostic', 'Attendu', 'Prédit'], examples)
    text += '\n\n## Catégories — seuil 0.70\n\nLes F1 des catégories sans annotations positives sont zéro par convention ; lire leurs FP.\n\n'
    text += table(['Modèle', 'Catégorie', 'Scénarios', 'Support', 'TP', 'FP', 'FN', 'P', 'R', 'F1'], category_rows)
    text += '\n\n## Contextes africains : description avec supports\n\n'
    africa_rows = []
    for key, summary in primary.items():
        for prefix in ('person', 'org', 'place'):
            a, b = [summary['task_a']['by_category'][prefix + '_' + group] for group in ('african', 'other')]
            africa_rows.append([key, prefix, a['support'], pct(a['precision']), pct(a['recall']), b['support'], pct(b['precision']), pct(b['recall']), f"{100 * (a['recall'] - b['recall']):+.2f}"])
    text += table(['Modèle', 'Groupe', 'Support africain', 'P africain', 'R africain', 'Support autre', 'P autre', 'R autre', 'Écart R points'], africa_rows)
    text += f'''

Ce sont des contextes éditoriaux, pas des identités inférées. Les écarts observés
sur ces petits sous-ensembles ne démontrent aucun biais, ni un effet causal de
l'architecture ou des langues d'entraînement.

## Sensibilité au seuil — aucune optimisation par modèle

Le seuil 0.70 n'est pas une calibration commune des probabilités. La grille fixe
ci-dessous rend visible le compromis ; elle ne change pas le classement principal.
Aucun seuil par label ni nouvelle agrégation n'est recherché.

{table(['Modèle', 'Seuil', 'TP', 'FP', 'FN', 'P', 'R', 'F1 complet', 'F1 commun', 'Négatifs touchés'], curve_rows)}

## Coût local mesuré

{table(['Modèle', 'Chargement s', 'Inférence totale s', 'Médiane ms/texte', 'p95 ms/texte', 'Pic processus Mio'], operational)}

La latence comprend le pipeline et la normalisation NER, hors fusion/évaluation/E/S.
Le pic mémoire inclut l'interpréteur, les bibliothèques et le chargement, pas seulement
les poids. Processus séparés, ordre fixe, un passage après échauffement : mesures
indicatives dépendantes du matériel, du cache disque et de la charge de la machine.
Pas de conclusion de débit en production ni d'économie sur GPU.

Environnement : Python {metadata['distilcamembert']['python']} ;
{metadata['distilcamembert']['platform']} ; CPU {metadata['distilcamembert']['cpu']}.
Versions : `{metadata['distilcamembert']['packages']}`.

## Recommandation expérimentale

Les critères ont été fixés avant ces inférences : couverture des quatre labels,
rappel PERSONNE maintenu, rappel ORG accru, moins de FP, frontières non augmentées,
F1 maintenu et pas de baisse >2 points du rappel LIEU/AUTRE ou de la précision
PERSONNE/ORG. Les modèles sans AUTRE ne sont donc pas des remplaçants complets.

{table(['Modèle', 'Critères non satisfaits'], [[key, ', '.join(name for name, passed in c.items() if not passed) or 'aucun'] for key, c in checks.items()])}

Candidat complet : **{chosen or 'aucun selon ce protocole'}**. Le meilleur F1 complet
est **{best_full}** et le meilleur F1 commun **{best_common}**, sans confondre leurs
périmètres. La comparaison indique des pistes de travail ; elle n'autorise aucune
promotion automatique. Tout candidat devra ensuite être figé et évalué sur un
nouveau holdout indépendant, qui n'est pas créé ici.

## Limites et intégrité

DEV synthétique déjà observé, annotateur unique, textes courts, ontologie AUTRE
restreinte, supports ORG/AUTRE modestes ; pas d'adjudication indépendante ni de
preuve de significativité. Les corpus d'entraînement et architectures diffèrent
simultanément : un écart ne peut pas être attribué à un seul facteur. Aucune preuve
d'absence du contenu dans le préentraînement. Les seuils de confiance ne sont pas
calibrés. Les latences ne sont pas un benchmark de charge.

Les quatre exécutions ont vérifié avant/après le DEV, les sources de production et
les artefacts de NER Experiment v2. Référence DistilCamemBERT : égalité exacte avec
la baseline précédente. Aucun changement de REGEX, fusion, API, extension,
pseudonymisation ou labels ; aucun fine-tuning, Task B ou NER_HOLDOUT_V2.
Les sorties brutes, prédictions pour chaque seuil, diagnostics à 0.70, métadonnées
et décisions sont conservés sous `{folder.as_posix()}`. Les CSV facilitent la
réutilisation des tableaux. Commandes : `experiments/ner_model_benchmark_v1/README.md`.
'''
    validation = folder / 'validation.json'
    if validation.exists():
        text += f"\nValidation automatisée : `{read(validation)['command']}` — **{read(validation)['passed']} tests réussis**.\n"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding='utf-8', newline='\n')
    export_csv(folder / 'label_metrics.csv', ['model', 'label', 'support', 'tp', 'fp', 'fn', 'precision_pct', 'recall_pct', 'f1_pct'], label_rows)
    export_csv(folder / 'category_metrics.csv', ['model', 'category', 'samples', 'support', 'tp', 'fp', 'fn', 'precision_pct', 'recall_pct', 'f1_pct'], category_rows)
    export_csv(folder / 'threshold_curve.csv', ['model', 'threshold', 'tp', 'fp', 'fn', 'precision_pct', 'recall_pct', 'f1_pct', 'common_f1_pct', 'negative_samples_hit'], curve_rows)
    print(json.dumps(selection, indent=2), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    generate(args.input, args.output)
