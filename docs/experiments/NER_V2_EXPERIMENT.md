# ANONYMIS — NER EXPERIMENT v2

## Question et décision

Peut-on améliorer PERSONNE/ORGANISATION et réduire les faux positifs sans perte
importante de rappel ? Expériences Task A uniquement, modèle inchangé et hors ligne.

Candidate satisfaisant le protocole : **aucune**.
Le meilleur F1 observé appartient à **B_per_label** (86.41 %).
Ce classement descriptif ne remplace pas les critères de sélection multivariés.
Aucune promotion dans le moteur de production n'est effectuée.

## Construction et gel du DEV

NER_DEV_V1 : **265 scénarios, 221 annotations**,
dont 60 scénarios sans annotation. Textes synthétiques
rédigés pour cette expérience, pas de phrases copiées de corpus d'entraînement.
Gel avant baseline : `2026-09-24T22:48:55.864925+00:00` ; début du run : `2026-09-24T22:51:06.244360+00:00`.

SHA-256 JSONL : `23d9cfa26433c0c739d3c6dc2296bc177597541c34602ad9d397c857bb15ba13`.

| Label | Annotations |
| --- | --- |
| PERSONNE | 91 |
| ORGANISATION | 48 |
| LIEU | 52 |
| AUTRE | 30 |

| Catégorie | Scénarios |
| --- | --- |
| person_african | 35 |
| person_other | 35 |
| org_african | 20 |
| org_other | 20 |
| place_african | 20 |
| place_other | 20 |
| misc_positive | 25 |
| ai_prompt | 15 |
| technical_positive | 15 |
| hard_negative_technical | 40 |
| hard_negative_ordinary | 20 |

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
vérifiée contre le code installé de la version 4.57.6.
L'absence de B rend possible la réunion de deux noms adjacents de même classe,
mais ne suffit pas à attribuer chaque erreur à l'agrégation.

## Protocole et métriques

Protocole figé : `benchmark/ner_dev/PROTOCOL_V1.md`, SHA
`6eefea03c9f6f337b7fd46af9c29f400da30a93b13167ba49fa37b9a00b935ac`. A/B/C séparés avant toute combinaison.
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

| Variante | TP | FP | FN | P | R | F1 | Macro F1 | Frontières | Labels | BER | LCR | Négatifs touchés | FP négatifs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NER_BASELINE_DEV_V1 | 192 | 51 | 29 | 79.01 | 86.88 | 82.76 | 78.56 | 8 | 11 | 3.62 | 4.98 | 30/60 | 31 |
| A_first | 102 | 128 | 119 | 44.35 | 46.15 | 45.23 | 44.05 | 101 | 11 | 45.70 | 4.98 | 18/60 | 19 |
| A_average | 102 | 114 | 119 | 47.22 | 46.15 | 46.68 | 44.61 | 81 | 11 | 36.65 | 4.98 | 25/60 | 26 |
| A_max | 103 | 128 | 118 | 44.59 | 46.61 | 45.58 | 44.11 | 94 | 10 | 42.53 | 4.52 | 26/60 | 26 |
| B_global_0.50 | 196 | 72 | 25 | 73.13 | 88.69 | 80.16 | 76.34 | 13 | 15 | 5.88 | 6.79 | 38/60 | 39 |
| B_global_0.60 | 195 | 60 | 26 | 76.47 | 88.24 | 81.93 | 77.94 | 11 | 14 | 4.98 | 6.33 | 34/60 | 35 |
| B_global_0.70 | 192 | 51 | 29 | 79.01 | 86.88 | 82.76 | 78.56 | 8 | 11 | 3.62 | 4.98 | 30/60 | 31 |
| B_global_0.80 | 191 | 39 | 30 | 83.04 | 86.43 | 84.70 | 80.48 | 7 | 9 | 3.17 | 4.07 | 22/60 | 23 |
| B_global_0.90 | 184 | 30 | 37 | 85.98 | 83.26 | 84.60 | 79.61 | 5 | 6 | 2.26 | 2.71 | 18/60 | 19 |
| B_per_label | 194 | 34 | 27 | 85.09 | 87.78 | 86.41 | 82.27 | 8 | 7 | 3.62 | 3.17 | 18/60 | 19 |
| C_context | 191 | 43 | 30 | 81.62 | 86.43 | 83.96 | 79.38 | 8 | 11 | 3.62 | 4.98 | 22/60 | 23 |

## Baseline : inventaire complet

| Diagnostic | Nombre |
| --- | --- |
| absence | 12 |
| label | 9 |
| boundary | 6 |
| boundary_and_label | 2 |
| unannotated_prediction | 33 |

Les inventaires détaillés et toutes les prédictions sont conservés dans chaque
sous-dossier de variante. `baseline_tokens.json` contient les sous-mots, labels,
scores et offsets des scénarios baseline en erreur, y compris les tokens O.

## A — agrégation et frontières

`first`, `average` et `max` : seuil 0.70 et aucun filtre. Les erreurs baseline sont
mesurées avant ces variantes. Aucun découpage manuel de nom n'a été ajouté.
Les avertissements réels du tokenizer sont conservés dans `raw/*_warnings.json`.

- `first` : Tokenizer does not support real words, using fallback heuristic
- `average` : Tokenizer does not support real words, using fallback heuristic
- `max` : Tokenizer does not support real words, using fallback heuristic

Exemples issus des erreurs baseline (textes synthétiques ; voir tokens archivés) :

| ID | Diagnostic | Attendu | Prédit |
| --- | --- | --- | --- |
| person_african_004 | boundary | Yao Adoté (PERSONNE) | Dr Yao Adoté (PERSONNE) |
| org_african_018 | boundary | Union des artisans de Tsévié (ORGANISATION) | Union des artisans de (ORGANISATION) |
| place_other_007 | boundary | France (LIEU) | les communes de France (LIEU) |
| org_african_014 | boundary_and_label | Centre régional de formation de Sokodé (ORGANISATION) | Centre régional de formation (LIEU) |
| org_african_020 | boundary_and_label | Maison des initiatives de Kpalimé (ORGANISATION) | Kpalimé (LIEU) |
| org_african_007 | label | Institut des métiers du Golfe (ORGANISATION) | Institut des métiers du Golfe (LIEU) |
| org_african_009 | label | Flooz (ORGANISATION) | Flooz (AUTRE) |
| org_other_003 | label | Lectures en Partage (ORGANISATION) | Lectures en Partage (AUTRE) |
| person_african_027 | absence | Grâce Ahouansou (PERSONNE) | ∅ |
| org_african_001 | absence | Greniers du Mono (ORGANISATION) | ∅ |
| org_african_002 | absence | Ateliers de la Kara (ORGANISATION) | ∅ |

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

| Variante | Label attendu | Label prédit | FN concernés, dont mixtes |
| --- | --- | --- | --- |
| NER_BASELINE_DEV_V1 | ORGANISATION | AUTRE | 4 |
| NER_BASELINE_DEV_V1 | ORGANISATION | LIEU | 7 |
| B_per_label | ORGANISATION | AUTRE | 1 |
| B_per_label | ORGANISATION | LIEU | 6 |

Les confusions PERSONNE ↔ ORGANISATION historiques ne sont pas reproduites dans la baseline de ce DEV ; on ne leur attribue donc aucun gain démontré.


## B — seuils

Grille globale exécutée : 0.50, 0.60, 0.70, 0.80, 0.90 ; agrégation simple, aucun
filtre. Les fichiers `threshold_curve.csv` et `label_metrics.csv` fournissent les
données Precision/Recall par label. Augmenter le seuil peut retirer des vrais
positifs ; une confiance élevée n'est pas une garantie de bonne classe ou frontière.

Après la grille, maximisation de F1 par label sous rappel >= baseline, départage
par précision puis proximité de 0.70. Valeurs obtenues : `{'PERSONNE': 0.7, 'ORGANISATION': 0.6, 'LIEU': 0.8, 'AUTRE': 0.9}`.
Les optima diffèrent : la variante B_per_label a été réellement évaluée.
Ce choix exploite uniquement DEV, et peut surajuster ses supports modestes.

## C — filtre contextuel limité

Retrait uniquement des sorties AUTRE contenues dans des backticks immédiatement
précédés de variable/champ/paramètre/option/format/protocole/type/commande.
Aucune blacklist de valeurs et aucune règle sur les noms des anciens corpus.
PERSONNE, ORGANISATION et LIEU ne sont jamais retirés par ce filtre.
Les contrôles comprennent des titres ressemblant à des acronymes, des noms entre
backticks et des titres utilisés comme noms de champs. Ces derniers exposent une
limite réelle : la syntaxe technique peut coexister avec une mention d'œuvre.

| ID | Sortie retirée | Effet exact |
| --- | --- | --- |
| technical_positive_013 | Les Archives du soir | TP perdu |
| hard_negative_technical_007 | BIC | FP retiré |
| hard_negative_technical_013 | JWT | FP retiré |
| hard_negative_technical_021 | YAML | FP retiré |
| hard_negative_technical_024 | Content-Type | FP retiré |
| hard_negative_technical_025 | SameSite | FP retiré |
| hard_negative_technical_027 | OpenTelemetry | FP retiré |
| hard_negative_technical_028 | AMQP | FP retiré |
| hard_negative_technical_030 | SHA-25 | FP retiré |

## Mesures par label — toutes les variantes

| Variante | Label | Support | TP | FP | FN | P | R | F1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NER_BASELINE_DEV_V1 | PERSONNE | 91 | 88 | 2 | 3 | 97.78 | 96.70 | 97.24 |
| NER_BASELINE_DEV_V1 | ORGANISATION | 48 | 28 | 1 | 20 | 96.55 | 58.33 | 72.73 |
| NER_BASELINE_DEV_V1 | LIEU | 52 | 51 | 9 | 1 | 85.00 | 98.08 | 91.07 |
| NER_BASELINE_DEV_V1 | AUTRE | 30 | 25 | 39 | 5 | 39.06 | 83.33 | 53.19 |
| A_first | PERSONNE | 91 | 51 | 39 | 40 | 56.67 | 56.04 | 56.35 |
| A_first | ORGANISATION | 48 | 22 | 7 | 26 | 75.86 | 45.83 | 57.14 |
| A_first | LIEU | 52 | 13 | 47 | 39 | 21.67 | 25.00 | 23.21 |
| A_first | AUTRE | 30 | 16 | 35 | 14 | 31.37 | 53.33 | 39.51 |
| A_average | PERSONNE | 91 | 51 | 38 | 40 | 57.30 | 56.04 | 56.67 |
| A_average | ORGANISATION | 48 | 22 | 7 | 26 | 75.86 | 45.83 | 57.14 |
| A_average | LIEU | 52 | 13 | 27 | 39 | 32.50 | 25.00 | 28.26 |
| A_average | AUTRE | 30 | 16 | 42 | 14 | 27.59 | 53.33 | 36.36 |
| A_max | PERSONNE | 91 | 51 | 39 | 40 | 56.67 | 56.04 | 56.35 |
| A_max | ORGANISATION | 48 | 23 | 7 | 25 | 76.67 | 47.92 | 58.97 |
| A_max | LIEU | 52 | 13 | 40 | 39 | 24.53 | 25.00 | 24.76 |
| A_max | AUTRE | 30 | 16 | 42 | 14 | 27.59 | 53.33 | 36.36 |
| B_global_0.50 | PERSONNE | 91 | 89 | 5 | 2 | 94.68 | 97.80 | 96.22 |
| B_global_0.50 | ORGANISATION | 48 | 30 | 4 | 18 | 88.24 | 62.50 | 73.17 |
| B_global_0.50 | LIEU | 52 | 51 | 17 | 1 | 75.00 | 98.08 | 85.00 |
| B_global_0.50 | AUTRE | 30 | 26 | 46 | 4 | 36.11 | 86.67 | 50.98 |
| B_global_0.60 | PERSONNE | 91 | 89 | 5 | 2 | 94.68 | 97.80 | 96.22 |
| B_global_0.60 | ORGANISATION | 48 | 30 | 2 | 18 | 93.75 | 62.50 | 75.00 |
| B_global_0.60 | LIEU | 52 | 51 | 13 | 1 | 79.69 | 98.08 | 87.93 |
| B_global_0.60 | AUTRE | 30 | 25 | 40 | 5 | 38.46 | 83.33 | 52.63 |
| B_global_0.70 | PERSONNE | 91 | 88 | 2 | 3 | 97.78 | 96.70 | 97.24 |
| B_global_0.70 | ORGANISATION | 48 | 28 | 1 | 20 | 96.55 | 58.33 | 72.73 |
| B_global_0.70 | LIEU | 52 | 51 | 9 | 1 | 85.00 | 98.08 | 91.07 |
| B_global_0.70 | AUTRE | 30 | 25 | 39 | 5 | 39.06 | 83.33 | 53.19 |
| B_global_0.80 | PERSONNE | 91 | 87 | 2 | 4 | 97.75 | 95.60 | 96.67 |
| B_global_0.80 | ORGANISATION | 48 | 28 | 0 | 20 | 100.00 | 58.33 | 73.68 |
| B_global_0.80 | LIEU | 52 | 51 | 7 | 1 | 87.93 | 98.08 | 92.73 |
| B_global_0.80 | AUTRE | 30 | 25 | 30 | 5 | 45.45 | 83.33 | 58.82 |
| B_global_0.90 | PERSONNE | 91 | 86 | 2 | 5 | 97.73 | 94.51 | 96.09 |
| B_global_0.90 | ORGANISATION | 48 | 23 | 0 | 25 | 100.00 | 47.92 | 64.79 |
| B_global_0.90 | LIEU | 52 | 50 | 5 | 2 | 90.91 | 96.15 | 93.46 |
| B_global_0.90 | AUTRE | 30 | 25 | 23 | 5 | 52.08 | 83.33 | 64.10 |
| B_per_label | PERSONNE | 91 | 88 | 2 | 3 | 97.78 | 96.70 | 97.24 |
| B_per_label | ORGANISATION | 48 | 30 | 2 | 18 | 93.75 | 62.50 | 75.00 |
| B_per_label | LIEU | 52 | 51 | 7 | 1 | 87.93 | 98.08 | 92.73 |
| B_per_label | AUTRE | 30 | 25 | 23 | 5 | 52.08 | 83.33 | 64.10 |
| C_context | PERSONNE | 91 | 88 | 2 | 3 | 97.78 | 96.70 | 97.24 |
| C_context | ORGANISATION | 48 | 28 | 1 | 20 | 96.55 | 58.33 | 72.73 |
| C_context | LIEU | 52 | 51 | 9 | 1 | 85.00 | 98.08 | 91.07 |
| C_context | AUTRE | 30 | 24 | 31 | 6 | 43.64 | 80.00 | 56.47 |

## Mesures par catégorie

Toutes les variantes sont détaillées dans `category_metrics.csv` et les JSON.

| Variante | Catégorie | Scénarios | Support | TP | FP | FN | P | R | F1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NER_BASELINE_DEV_V1 | ai_prompt | 15 | 18 | 15 | 2 | 3 | 88.24 | 83.33 | 85.71 |
| NER_BASELINE_DEV_V1 | hard_negative_ordinary | 20 | 0 | 0 | 0 | 0 | 0.00 | 0.00 | 0.00 |
| NER_BASELINE_DEV_V1 | hard_negative_technical | 40 | 0 | 0 | 31 | 0 | 0.00 | 0.00 | 0.00 |
| NER_BASELINE_DEV_V1 | misc_positive | 25 | 26 | 22 | 2 | 4 | 91.67 | 84.62 | 88.00 |
| NER_BASELINE_DEV_V1 | org_african | 20 | 20 | 10 | 6 | 10 | 62.50 | 50.00 | 55.56 |
| NER_BASELINE_DEV_V1 | org_other | 20 | 20 | 13 | 5 | 7 | 72.22 | 65.00 | 68.42 |
| NER_BASELINE_DEV_V1 | person_african | 35 | 38 | 36 | 1 | 2 | 97.30 | 94.74 | 96.00 |
| NER_BASELINE_DEV_V1 | person_other | 35 | 38 | 38 | 0 | 0 | 100.00 | 100.00 | 100.00 |
| NER_BASELINE_DEV_V1 | place_african | 20 | 23 | 23 | 0 | 0 | 100.00 | 100.00 | 100.00 |
| NER_BASELINE_DEV_V1 | place_other | 20 | 23 | 22 | 1 | 1 | 95.65 | 95.65 | 95.65 |
| NER_BASELINE_DEV_V1 | technical_positive | 15 | 15 | 13 | 3 | 2 | 81.25 | 86.67 | 83.87 |
| B_per_label | ai_prompt | 15 | 18 | 15 | 1 | 3 | 93.75 | 83.33 | 88.24 |
| B_per_label | hard_negative_ordinary | 20 | 0 | 0 | 0 | 0 | 0.00 | 0.00 | 0.00 |
| B_per_label | hard_negative_technical | 40 | 0 | 0 | 19 | 0 | 0.00 | 0.00 | 0.00 |
| B_per_label | misc_positive | 25 | 26 | 22 | 1 | 4 | 95.65 | 84.62 | 89.80 |
| B_per_label | org_african | 20 | 20 | 12 | 4 | 8 | 75.00 | 60.00 | 66.67 |
| B_per_label | org_other | 20 | 20 | 13 | 4 | 7 | 76.47 | 65.00 | 70.27 |
| B_per_label | person_african | 35 | 38 | 36 | 1 | 2 | 97.30 | 94.74 | 96.00 |
| B_per_label | person_other | 35 | 38 | 38 | 0 | 0 | 100.00 | 100.00 | 100.00 |
| B_per_label | place_african | 20 | 23 | 23 | 0 | 0 | 100.00 | 100.00 | 100.00 |
| B_per_label | place_other | 20 | 23 | 22 | 1 | 1 | 95.65 | 95.65 | 95.65 |
| B_per_label | technical_positive | 15 | 15 | 13 | 3 | 2 | 81.25 | 86.67 | 83.87 |

## Contexte africain : comparaison descriptive

| Variante | Sous-ensemble | Support africain | P africain | R africain | Support autre | P autre | R autre | Écart R points |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NER_BASELINE_DEV_V1 | person | 38 | 97.30 | 94.74 | 38 | 100.00 | 100.00 | -5.26 |
| NER_BASELINE_DEV_V1 | org | 20 | 62.50 | 50.00 | 20 | 72.22 | 65.00 | -15.00 |
| NER_BASELINE_DEV_V1 | place | 23 | 100.00 | 100.00 | 23 | 95.65 | 95.65 | +4.35 |
| B_per_label | person | 38 | 97.30 | 94.74 | 38 | 100.00 | 100.00 | -5.26 |
| B_per_label | org | 20 | 75.00 | 60.00 | 20 | 76.47 | 65.00 | -5.00 |
| B_per_label | place | 23 | 100.00 | 100.00 | 23 | 95.65 | 95.65 | +4.35 |

Les groupes sont éditoriaux et décrivent les contextes choisis, pas l'identité des
personnes. Les résultats ne prouvent aucun biais du modèle. Organisations et lieux
ont de petits supports ; absence de randomisation, d'équilibrage lexical et de test
statistique dédié. Les noms isolés et les contextes variés ne sont pas des échantillons
représentatifs de la population francophone.

## Combinaisons et sélection

Facteurs admissibles aux combinaisons (gain F1 individuel, rappel PERSONNE/ORG
préservé, rappel LIEU/AUTRE sans baisse >2 points) :

`{'B': 'B_per_label'}`.

Combinaisons exécutées : aucune. Les autres ne sont pas mesurées.

| Variante | Critères non satisfaits |
| --- | --- |
| A_first | person_recall_maintained, org_recall_improved, fp_reduced, boundaries_reduced, other_recalls_preserved, person_org_precision_preserved, micro_f1_preserved |
| A_average | person_recall_maintained, org_recall_improved, fp_reduced, boundaries_reduced, other_recalls_preserved, person_org_precision_preserved, micro_f1_preserved |
| A_max | person_recall_maintained, org_recall_improved, fp_reduced, boundaries_reduced, other_recalls_preserved, person_org_precision_preserved, micro_f1_preserved |
| B_global_0.50 | fp_reduced, boundaries_reduced, person_org_precision_preserved, micro_f1_preserved |
| B_global_0.60 | fp_reduced, boundaries_reduced, person_org_precision_preserved, micro_f1_preserved |
| B_global_0.70 | org_recall_improved, fp_reduced, boundaries_reduced |
| B_global_0.80 | person_recall_maintained, org_recall_improved |
| B_global_0.90 | person_recall_maintained, org_recall_improved |
| B_per_label | boundaries_reduced, person_org_precision_preserved |
| C_context | org_recall_improved, boundaries_reduced, other_recalls_preserved |

Le protocole impose simultanément rappel PERSONNE maintenu, rappel ORGANISATION
amélioré, moins de FP et de frontières erronées, rappel LIEU/AUTRE et précision
PERSONNE/ORG sans baisse >2 points, F1 global maintenu. Verdict :
**aucune variante suffisamment meilleure selon ces critères**.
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

Modèle `cmarkea/distilcamembert-base-ner` ; révision `e539d952f70088b450c300c28ba455da87f2dc4b`.
Python 3.14.6 ; CPU ; seed 0 ; 1 thread Torch ;
algorithmes Torch déterministes ; réseau HF désactivé, aucun téléchargement.
Versions : `{'pydantic': '2.13.5', 'transformers': '4.57.6', 'torch': '2.14.0', 'tokenizers': '0.22.2', 'sentencepiece': '0.2.2', 'huggingface-hub': '0.36.2', 'safetensors': '0.8.0'}`.
Les seuils, agrégations et filtres figurent dans chaque `summary.json` ; hashes des
sources et des fichiers du modèle dans `metadata.json`. Le commit et l'état sale
initial sont consignés ; des modifications antérieures de documentation étaient présentes.

Intégrité après exécution : `2026-09-24T22:53:20.697009+00:00`. Les sources moteur,
REGEX, fusion, API, pseudonymisation, extension et corpus protégés sont inchangés.

| Corpus | SHA-256 avant = après |
| --- | --- |
| benchmark/data/benchmark_v1.jsonl | 1b06f9a757293e439a52b29d4f5e51a3efd2fae027c54dbf7b5e99be6e252dc1 |
| benchmark/holdout/holdout_v1.jsonl | 955eb2574ad9ee563019dca65ff845b5a0902b337bb5b17c0c4bc845d54c1086 |

Commandes depuis la racine : voir `experiments/ner_v2/README.md`. Le runner refuse
un dossier de sortie existant et vérifie le gel avant/après. La reproduction exige
la même révision déjà en cache. Toutes les sorties sont archivées dans
`experiments/ner_v2/results/dev_v1`.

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


## Validation et fichiers livrés

- `.\.venv\Scripts\python.exe -m pytest -q` : **276 tests réussis**.
- Tests ajoutés : catégories d'erreur, dénominateur hard-negative, filtre sur
  positifs/négatifs et risque connu, seuil avant fusion, intégrité du DEV/historique.
- `git diff --check` : aucune erreur de whitespace.
- DEV, protocole, manifeste et audit : `benchmark/ner_dev/`.
- Runner, générateur de rapport, instructions et sorties : `experiments/ner_v2/`.
- Tests : `benchmark/tests/test_ner_experiment.py`.
- Rapport : `docs/experiments/NER_V2_EXPERIMENT.md`.
- README racine complété et `.gitattributes` étendu pour préserver les fins de ligne
  des artefacts gelés sous Windows/Linux. Les documents holdout préexistants sont conservés.
