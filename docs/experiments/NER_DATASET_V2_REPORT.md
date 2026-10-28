# ANONYMIS — NER DATASET v2

NOT_READY_FOR_FINE_TUNING

## Résultats et critères préétablis

| Critère | Résultat |
| --- | --- |
| volume_2000_3000 | PASS |
| schema_spans_bio_provenance_unique | PASS |
| labels_200_org_20_50_percent | PASS |
| negatives_20_35_percent_100_structures_max4 | PASS |
| negative_diversity | PASS |
| hard_negatives_150 | PASS |
| technical_presence_and_gap | FAIL |
| no_major_artificial_shortcut | FAIL |
| positive_diversity | PASS |
| contexts | PASS |
| split_ratios | PASS |
| split_coverage | PASS |
| unseen_entities | PASS |
| no_detected_leakage | PASS |
| known_linguistic_patterns | PASS |
| editorial_review | FAIL |
| reproduction_integrity_tests | PASS |

Les seuils exacts figurent dans PROTOCOL_V2.md, dont le SHA est inclus dans DATA_FREEZE.json avant les mesures. Aucune donnée n’a été corrigée après ce gel.

## Composition

2016 scénarios, 1860 mentions, 83708 tokens de référence ; 420 scénarios multi-entités.

| Label | Mentions |
| --- | --- |
| PERSONNE | 564 |
| ORGANISATION | 714 |
| LIEU | 288 |
| AUTRE | 294 |

| Catégorie | Scénarios |
| --- | --- |
| conversation | 168 |
| professional | 168 |
| support | 168 |
| documentation | 168 |
| ai_prompt | 168 |
| finance | 168 |
| mobile_money | 168 |
| administrative | 168 |
| notes | 168 |
| development | 168 |
| ordinary | 168 |
| cultural | 168 |

| Contexte éditorial / pays | Scénarios |
| --- | --- |
| african_context | 1008 |
| other_context | 1008 |
| Togo | 126 |
| France | 201 |
| Bénin | 126 |
| Belgique | 202 |
| Côte d'Ivoire | 126 |
| Suisse | 202 |
| Sénégal | 126 |
| Canada | 202 |
| Burkina Faso | 126 |
| Luxembourg | 201 |
| Mali | 126 |
| Guinée | 126 |
| Niger | 126 |

| Split | Scénarios | Mentions | Tokens | Négatifs | P / ORG / LIEU / AUTRE |
| --- | --- | --- | --- | --- | --- |
| train | 1392 | 1320 | 57882 | 384 | 396 / 480 / 204 / 240 |
| validation | 312 | 270 | 12908 | 96 | 60 / 126 / 42 / 42 |
| test_internal | 312 | 270 | 12918 | 96 | 108 / 108 / 42 / 12 |

Longueur : moyenne 41.52, médiane 41.0, min 32, max 54, p95 47. 383 groupes, taille maximale 10.

## Diversité

| Mesure | Négatifs | Positifs |
| --- | --- | --- |
| scenarios | 576 | 1440 |
| structures | 144 | 240 |
| unique_texts | 576 | 1440 |
| unique_skeletons | 576 | 1166 |
| unique_base_skeletons | 144 | 508 |
| max_template_frequency | 4 | 6 |
| max_skeleton_frequency | 1 | 2 |
| near_pairs | 0 | 480 |
| near_involved_scenarios | 0 | 960 |
| near_involved_rate | 0.0 | 0.6666666666666666 |
| mean_all_pairs_trigram_jaccard | 0.010385166098558083 | 0.010664429980454223 |
| max_shared_tail_frequency | 12 | 40 |
| max_artificial_absence_marker_frequency | 0 | 0 |

Les 384 bases et les 48 suites partagées limitent la diversité effective. Les suites sont présentes dans les deux signes ; les variantes ne constituent pas des observations indépendantes. Ordres des entités et fréquences complètes dans processed/metrics.json.

## Marqueurs et shortcuts

| Marqueur | count_positive | count_negative | P(marker / positive) | P(marker / negative) | Écart |
| --- | --- | --- | --- | --- | --- |
| JSON | 60 | 40 | 0.0417 | 0.0694 | 0.0278 |
| HTTP | 54 | 36 | 0.0375 | 0.0625 | 0.0250 |
| JWT | 24 | 20 | 0.0167 | 0.0347 | 0.0181 |
| UUID | 24 | 20 | 0.0167 | 0.0347 | 0.0181 |
| SQL | 42 | 16 | 0.0292 | 0.0278 | 0.0014 |
| CSV | 84 | 40 | 0.0583 | 0.0694 | 0.0111 |
| XML | 42 | 24 | 0.0292 | 0.0417 | 0.0125 |
| YAML | 6 | 12 | 0.0042 | 0.0208 | 0.0167 |
| API | 42 | 12 | 0.0292 | 0.0208 | 0.0083 |
| UTF-8 | 6 | 12 | 0.0042 | 0.0208 | 0.0167 |
| CLI | 12 | 12 | 0.0083 | 0.0208 | 0.0125 |
| codes | 90 | 48 | 0.0625 | 0.0833 | 0.0208 |
| versions | 18 | 40 | 0.0125 | 0.0694 | 0.0569 |
| technical_acronyms | 420 | 260 | 0.2917 | 0.4514 | 0.1597 |
| any_technical | 522 | 348 | 0.3625 | 0.6042 | 0.2417 |

Voir SHORTCUT_AUDIT.md pour les corrélations hors spans et leur interprétation.

## Langue et revue

0 raccords suspects selon les motifs ciblés ; 180 scénarios revus par l’auteur, sans second annotateur.

Revue effective en quatre lots de 45 textes : 180 lectures avec texte complet et spans, couvrant chaque catégorie × split × signe et les labels × contextes dans chaque split. Aucune seconde personne indépendante disponible.

BLOCAGE LINGUISTIQUE RÉSIDUEL : deux items de la revue contiennent « d’Yasmina » au lieu de « de Yasmina ». L’inférence par première lettre assimile à tort tous les Y à une voyelle. Le diagnostic complémentaire retrouve 22 occurrences avec Yasmina, Yaovi, Yawa ou Yérim. Le contrôle initial de+voyelle ne détecte pas cette sur-élision. Aucune correction après gel.

BLOCAGE SHORTCUT POSITIF : 294/294 mentions AUTRE sont exactement les contenus des 294 segments entre guillemets ; 0 segment cité reste O. Les guillemets deviennent un prédicteur parfait dans ce corpus, sans contre-exemples de citations ordinaires ou de commandes entre guillemets. Cette conclusion porte sur un artefact de construction observable, pas sur un modèle entraîné.

Les anciens raccords de Ibrahim / de Institut / au nom de Association sont traités explicitement. Les spans des 180 items sont cohérents avec l’ontologie, y compris dans les phrases grammaticalement défectueuses ; aucune omission repérée dans cet échantillon seulement.

Plusieurs suites partagées changent brusquement de sujet ou répètent la première phrase. Ces réserves sont consignées par ID. La diversité lexicale des négatifs progresse, mais la composition répétitive et certaines notices aux titres littéraires restent peu naturelles.

Les pays indiquent un contexte éditorial, souvent non explicité dans le texte. Les noms et lieux effectivement cités concordent avec les annotations ; aucune origine réelle n’est attribuée aux personnes. Le statut phonétique du H dans Habib reste à expliciter, sans le compter ici comme erreur certaine.

## Déduplication et fuite

Zéro doublon interne exact/normalisé (validateur strict, aucun rejet silencieux).

Paires inter-split : 0 sur texte/squelette complet, 0 sur les bases seules.

| Contrôle historique | Occurrences |
| --- | --- |
| exact | 0 |
| normalized | 0 |
| same_skeleton | 0 |
| shared_raw_templates | 0 |
| near_pairs | 0 |

L’historique comprend les 2 400 scénarios v1 et les 765 scénarios Benchmark/Holdout/DEV. La vue base_skeleton retire les suites contextuelles v2 avant comparaison pour éviter de diluer une reprise. Les templates bruts et surfaces communes sont publiés dans processed/historical_overlap.json. Audit lexical exhaustif, sans garantie sur les paraphrases sémantiques éloignées.

## Surfaces absentes de TRAIN

| Split | Label | Mentions | Surfaces uniques | Part des mentions non vues |
| --- | --- | --- | --- | --- |
| validation | PERSONNE | 60 | 60 | 100.00% |
| validation | ORGANISATION | 126 | 126 | 100.00% |
| validation | LIEU | 42 | 26 | 9.52% |
| validation | AUTRE | 42 | 42 | 100.00% |
| test_internal | PERSONNE | 108 | 108 | 100.00% |
| test_internal | ORGANISATION | 108 | 108 | 100.00% |
| test_internal | LIEU | 42 | 31 | 0.00% |
| test_internal | AUTRE | 12 | 12 | 100.00% |

## Comparaison explicite v1 / v2

| Défaut | v1 figée | v2 |
| --- | --- | --- |
| Raccords linguistiques | de Ibrahim / de Institut / au nom de Association observés | Rendu préalable à traits explicites ; 0 suspects ciblés ; voir revue pour les autres défauts |
| Code comme indice négatif | Slot CODE : 366/420 négatifs (87,14 %) ; 12/1980 positifs (0,61 %) ; 360 négatifs varient seulement par code | 0 famille variant seulement par code ; 144 bases négatives, suites sémantiques ; marqueur technique agrégé : 348/576 négatifs et 522/1440 positifs |
| Revue | 72, même auteur, deux blocages | 180, même auteur ; défauts consignés sans correction après gel |

La mesure v1 « slot CODE » n’est pas équivalente au motif technique agrégé v2. La comparaison homogène par les mêmes regex est fournie dans processed/v1_marker_comparison.json.

## Provenance, reproductibilité, intégrité et tests

Corpus synthétique local ; listes de prénoms/patronymes/lieux héritées explicitement de v1, bases et organisations/titres nouveaux. Source et limites dans DATA_SOURCES.md.

Python 3.14.6, génération et audit stdlib ; aucune nouvelle dépendance. Tests : 334 passed in 7.54s (code 0). Reproduction canonique/BIO/splits et empreintes historiques avant/après : PASS.

| Artefact | SHA-256 |
| --- | --- |
| processed/canonical.jsonl | 89678c7302320e53cbf8bee91f7d984a0a577c79564062f583914c0cbd263068 |
| train.jsonl | 9457cb889194b8c95f56aef2aadc4f7d191531a0268c4400da69d7b1c5b9e95d |
| validation.jsonl | 2d6e9a391e127041af7d222cb9960aa6583719cbec3df6ac0fc4b414fb395ebd |
| test_internal.jsonl | 08572b923e5784a89ae05690c62ad2dadad6baa4c4cbf75f8e3724b64cc89055 |
| PROTOCOL_V2.md | 049c17afcd589a4070f15a48c626ec537e14883052960c118331a6857c80d1a1 |
| DATA_FREEZE.json | eee3b663809919395cf3b699120a64dde7fd8beb5f7eddf5f6c5da893cba7422 |

Commandes : `python scripts/ner_dataset_v2.py verify` pour vérifier le gel et reproduire en mémoire ; `python -m pytest -q` pour les tests. La construction et les audits utilisent une ouverture exclusive : aucun écrasement d’artefact. MANIFEST.json protège les sources, scripts, données, résultats et ce rapport ; son propre SHA est publié dans SHA256SUMS.txt.

## Limites et décision

Entièrement synthétique, groupes répétitifs, assemblage de deux phrases, nomenclature d’organisations restreinte, géographie finie partagée avec v1. Pas de validation externe, aucune mesure du gain NER réel. Les vérifications ne prouvent ni le naturel universel ni l’absence de toutes les paraphrases. Toute correction après gel doit être une version v2.1 ou v3.

Aucun entraînement, aucun NER_HOLDOUT_V2, aucun changement du moteur de production. Rapport à examiner avant toute autorisation ultérieure.

NOT_READY_FOR_FINE_TUNING
