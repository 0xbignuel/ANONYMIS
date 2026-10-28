# Holdout v1 — première évaluation de REGEX v2 et HYBRID v2

## Protocole et intégrité

**Évaluation uniquement : aucune correction du moteur ou des annotations.** 200 scénarios synthétiques, 217 annotations, 25 labels positifs. Task A exacte (label, début, fin), micro-moyennes ; Task B non évaluée. AUTRE sans positif annoté. Les décisions sensitive=false restent des entités attendues.

Le [protocole préenregistré](../../benchmark/holdout/PROTOCOL_V1.md) et le [manifeste](../../benchmark/holdout/manifest_v1.json) ont été gelés avant les premières inférences. Les premières sorties sont conservées sans écrasement. La chronologie ci-dessous distingue ces mesures de la réexécution diagnostique utilisée ensuite pour examiner la fusion.

- SHA-256 avant : `955eb2574ad9ee563019dca65ff845b5a0902b337bb5b17c0c4bc845d54c1086`.
- SHA-256 après : `955eb2574ad9ee563019dca65ff845b5a0902b337bb5b17c0c4bc845d54c1086`.
- Gel UTC : `2026-09-24T16:45:47.227759+00:00`.
- Benchmark v1 intact : `1b06f9a757293e439a52b29d4f5e51a3efd2fae027c54dbf7b5e99be6e252dc1`.
- Aucun doublon exact ni dépassement du seuil lexical 0,85 avant gel ; 320 scénarios antérieurs et 113 constantes textuelles de tests contrôlés.
- Tous les fichiers protégés sont identiques avant/après : moteur v2, tests backend, fusion, modèle/configuration, pseudonymisation, API, extension et Benchmark v1.
- Modèle local `cmarkea/distilcamembert-base-ner`, révision `e539d952f70088b450c300c28ba455da87f2dc4b`, seuil 0,70, CPU, seed 0, un thread ; téléchargement interdit.

**263 tests Python réussis**, dont 9 contrôles du gel (empreintes, refus de reconstruction/écrasement, blocage avant gel et validation des 200 scénarios).

| Mode | Début UTC | Fin UTC |
|---|---|---|
| regex | 2026-09-24T16:46:50.120847+00:00 | 2026-09-24T16:46:50.441418+00:00 |
| hybrid | 2026-09-24T16:46:50.336412+00:00 | 2026-09-24T16:47:09.110843+00:00 |

Les journaux de début/fin ont été vérifiés contre les SHA-256 des résumés. Après les premières mesures, une réexécution diagnostique des détecteurs a permis d’observer les candidats avant fusion ; les sorties finales sont identiques aux premières prédictions, scores inclus. Aucun résultat remplacé.

## REGEX v2 : Benchmark v1 / Holdout v1

| Mesure | Benchmark v1 | Holdout v1 | Delta en points (H − B) |
|---|---|---|---|
| precision | 100.00 % | 100.00 % | +0.00 |
| recall | 52.77 % | 54.84 % | +2.07 |
| f1 | 69.08 % | 70.83 % | +1.75 |

| Corpus | Scénarios | Entités attendues | TP | FP | FN |
|---|---|---|---|---|---|
| Benchmark v1 | 300 | 307 | 162 | 0 | 145 |
| Holdout v1 | 200 | 217 | 119 | 0 | 98 |

Les comptes bruts sont descriptifs : les tailles et répartitions diffèrent. Leur différence n’est pas une mesure de généralisation.

### Labels — REGEX

P/R/F1 en pourcentage ; deltas en points. TP/FP/FN et support concernent le holdout.

| Groupe | Support H | TP H | FP H | FN H | P H | R H | F1 H | P/R/F1 B | Δ P/R/F1 |
|---|---|---|---|---|---|---|---|---|---|
| ADRESSE_IP | 5 | 5 | 0 | 0 | 100.00 % | 100.00 % | 100.00 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / +0.00 / +0.00 |
| ADRESSE_MAC | 3 | 3 | 0 | 0 | 100.00 % | 100.00 % | 100.00 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / +0.00 / +0.00 |
| BIC | 5 | 2 | 0 | 3 | 100.00 % | 40.00 % | 57.14 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / -60.00 / -42.86 |
| CARTE_BANCAIRE | 2 | 2 | 0 | 0 | 100.00 % | 100.00 % | 100.00 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / +0.00 / +0.00 |
| CLE_API | 6 | 5 | 0 | 1 | 100.00 % | 83.33 % | 90.91 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / -16.67 / -9.09 |
| CODE_POSTAL | 1 | 1 | 0 | 0 | 100.00 % | 100.00 % | 100.00 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / +0.00 / +0.00 |
| DATE_EXPIRATION | 3 | 3 | 0 | 0 | 100.00 % | 100.00 % | 100.00 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / +0.00 / +0.00 |
| DATE_NAISSANCE | 4 | 3 | 0 | 1 | 100.00 % | 75.00 % | 85.71 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / -25.00 / -14.29 |
| EMAIL | 20 | 20 | 0 | 0 | 100.00 % | 100.00 % | 100.00 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / +0.00 / +0.00 |
| IBAN | 2 | 2 | 0 | 0 | 100.00 % | 100.00 % | 100.00 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / +0.00 / +0.00 |
| IDENTIFIANT | 4 | 3 | 0 | 1 | 100.00 % | 75.00 % | 85.71 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / -25.00 / -14.29 |
| IDENTIFIANT_UTILISATEUR | 5 | 5 | 0 | 0 | 100.00 % | 100.00 % | 100.00 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / +0.00 / +0.00 |
| LIEU | 24 | 0 | 0 | 24 | 0.00 % | 0.00 % | 0.00 % | 0.00 % / 0.00 % / 0.00 % | +0.00 / +0.00 / +0.00 |
| NUMERO_CNI | 5 | 5 | 0 | 0 | 100.00 % | 100.00 % | 100.00 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / +0.00 / +0.00 |
| NUMERO_COMPTE | 9 | 9 | 0 | 0 | 100.00 % | 100.00 % | 100.00 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / +0.00 / +0.00 |
| NUMERO_PASSEPORT | 2 | 2 | 0 | 0 | 100.00 % | 100.00 % | 100.00 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / +0.00 / +0.00 |
| NUMERO_PERMIS | 2 | 2 | 0 | 0 | 100.00 % | 100.00 % | 100.00 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / +0.00 / +0.00 |
| NUMERO_SECURITE_SOCIALE | 1 | 1 | 0 | 0 | 100.00 % | 100.00 % | 100.00 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / +0.00 / +0.00 |
| ORGANISATION | 12 | 0 | 0 | 12 | 0.00 % | 0.00 % | 0.00 % | 0.00 % / 0.00 % / 0.00 % | +0.00 / +0.00 / +0.00 |
| PERSONNE | 55 | 0 | 0 | 55 | 0.00 % | 0.00 % | 0.00 % | 0.00 % / 0.00 % / 0.00 % | +0.00 / +0.00 / +0.00 |
| PLAQUE_IMMATRICULATION | 1 | 1 | 0 | 0 | 100.00 % | 100.00 % | 100.00 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / +0.00 / +0.00 |
| TELEPHONE | 30 | 30 | 0 | 0 | 100.00 % | 100.00 % | 100.00 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / +0.00 / +0.00 |
| TOKEN_SECRET | 6 | 5 | 0 | 1 | 100.00 % | 83.33 % | 90.91 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / -16.67 / -9.09 |
| URL | 6 | 6 | 0 | 0 | 100.00 % | 100.00 % | 100.00 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / +0.00 / +0.00 |
| UUID | 4 | 4 | 0 | 0 | 100.00 % | 100.00 % | 100.00 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / +0.00 / +0.00 |

### Catégories — REGEX

P/R/F1 en pourcentage ; deltas en points. TP/FP/FN et support concernent le holdout.

| Groupe | Support H | TP H | FP H | FN H | P H | R H | F1 H | P/R/F1 B | Δ P/R/F1 |
|---|---|---|---|---|---|---|---|---|---|
| african_context | 38 | 0 | 0 | 38 | 0.00 % | 0.00 % | 0.00 % | 100.00 % / 3.45 % / 6.67 % | -100.00 / -3.45 / -6.67 |
| ai_prompt | 30 | 16 | 0 | 14 | 100.00 % | 53.33 % | 69.57 % | 100.00 % / 51.35 % / 67.86 % | +0.00 / +1.98 / +1.71 |
| contact | 34 | 34 | 0 | 0 | 100.00 % | 100.00 % | 100.00 % | 100.00 % / 97.73 % / 98.85 % | +0.00 / +2.27 / +1.15 |
| hard_negative | 26 | 10 | 0 | 16 | 100.00 % | 38.46 % | 55.56 % | 100.00 % / 42.86 % / 60.00 % | +0.00 / -4.40 / -4.44 |
| identity | 33 | 12 | 0 | 21 | 100.00 % | 36.36 % | 53.33 % | 100.00 % / 34.55 % / 51.35 % | +0.00 / +1.82 / +1.98 |
| mobile_money | 29 | 23 | 0 | 6 | 100.00 % | 79.31 % | 88.46 % | 100.00 % / 68.29 % / 81.16 % | +0.00 / +11.02 / +7.30 |
| technical | 27 | 24 | 0 | 3 | 100.00 % | 88.89 % | 94.12 % | 100.00 % / 97.30 % / 98.63 % | +0.00 / -8.41 / -4.51 |

## HYBRID v2 : Benchmark v1 / Holdout v1

| Mesure | Benchmark v1 | Holdout v1 | Delta en points (H − B) |
|---|---|---|---|
| precision | 94.23 % | 90.00 % | -4.23 |
| recall | 95.77 % | 91.24 % | -4.52 |
| f1 | 94.99 % | 90.62 % | -4.37 |

| Corpus | Scénarios | Entités attendues | TP | FP | FN |
|---|---|---|---|---|---|
| Benchmark v1 | 300 | 307 | 294 | 18 | 13 |
| Holdout v1 | 200 | 217 | 198 | 22 | 19 |

Les comptes bruts sont descriptifs : les tailles et répartitions diffèrent. Leur différence n’est pas une mesure de généralisation.

### Labels — HYBRID

P/R/F1 en pourcentage ; deltas en points. TP/FP/FN et support concernent le holdout.

| Groupe | Support H | TP H | FP H | FN H | P H | R H | F1 H | P/R/F1 B | Δ P/R/F1 |
|---|---|---|---|---|---|---|---|---|---|
| ADRESSE_IP | 5 | 5 | 0 | 0 | 100.00 % | 100.00 % | 100.00 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / +0.00 / +0.00 |
| ADRESSE_MAC | 3 | 3 | 0 | 0 | 100.00 % | 100.00 % | 100.00 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / +0.00 / +0.00 |
| AUTRE | 0 | 0 | 15 | 0 | 0.00 % | 0.00 % | 0.00 % | 0.00 % / 0.00 % / 0.00 % | +0.00 / +0.00 / +0.00 |
| BIC | 5 | 2 | 0 | 3 | 100.00 % | 40.00 % | 57.14 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / -60.00 / -42.86 |
| CARTE_BANCAIRE | 2 | 2 | 0 | 0 | 100.00 % | 100.00 % | 100.00 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / +0.00 / +0.00 |
| CLE_API | 6 | 5 | 0 | 1 | 100.00 % | 83.33 % | 90.91 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / -16.67 / -9.09 |
| CODE_POSTAL | 1 | 1 | 0 | 0 | 100.00 % | 100.00 % | 100.00 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / +0.00 / +0.00 |
| DATE_EXPIRATION | 3 | 3 | 0 | 0 | 100.00 % | 100.00 % | 100.00 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / +0.00 / +0.00 |
| DATE_NAISSANCE | 4 | 3 | 0 | 1 | 100.00 % | 75.00 % | 85.71 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / -25.00 / -14.29 |
| EMAIL | 20 | 20 | 0 | 0 | 100.00 % | 100.00 % | 100.00 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / +0.00 / +0.00 |
| IBAN | 2 | 2 | 0 | 0 | 100.00 % | 100.00 % | 100.00 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / +0.00 / +0.00 |
| IDENTIFIANT | 4 | 3 | 0 | 1 | 100.00 % | 75.00 % | 85.71 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / -25.00 / -14.29 |
| IDENTIFIANT_UTILISATEUR | 5 | 5 | 0 | 0 | 100.00 % | 100.00 % | 100.00 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / +0.00 / +0.00 |
| LIEU | 24 | 24 | 3 | 0 | 88.89 % | 100.00 % | 94.12 % | 97.14 % / 100.00 % / 98.55 % | -8.25 / +0.00 / -4.43 |
| NUMERO_CNI | 5 | 5 | 0 | 0 | 100.00 % | 100.00 % | 100.00 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / +0.00 / +0.00 |
| NUMERO_COMPTE | 9 | 9 | 0 | 0 | 100.00 % | 100.00 % | 100.00 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / +0.00 / +0.00 |
| NUMERO_PASSEPORT | 2 | 2 | 0 | 0 | 100.00 % | 100.00 % | 100.00 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / +0.00 / +0.00 |
| NUMERO_PERMIS | 2 | 2 | 0 | 0 | 100.00 % | 100.00 % | 100.00 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / +0.00 / +0.00 |
| NUMERO_SECURITE_SOCIALE | 1 | 1 | 0 | 0 | 100.00 % | 100.00 % | 100.00 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / +0.00 / +0.00 |
| ORGANISATION | 12 | 5 | 2 | 7 | 71.43 % | 41.67 % | 52.63 % | 77.78 % / 50.00 % / 60.87 % | -6.35 / -8.33 / -8.24 |
| PERSONNE | 55 | 50 | 2 | 5 | 96.15 % | 90.91 % | 93.46 % | 97.85 % / 93.81 % / 95.79 % | -1.70 / -2.91 / -2.33 |
| PLAQUE_IMMATRICULATION | 1 | 1 | 0 | 0 | 100.00 % | 100.00 % | 100.00 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / +0.00 / +0.00 |
| TELEPHONE | 30 | 30 | 0 | 0 | 100.00 % | 100.00 % | 100.00 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / +0.00 / +0.00 |
| TOKEN_SECRET | 6 | 5 | 0 | 1 | 100.00 % | 83.33 % | 90.91 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / -16.67 / -9.09 |
| URL | 6 | 6 | 0 | 0 | 100.00 % | 100.00 % | 100.00 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / +0.00 / +0.00 |
| UUID | 4 | 4 | 0 | 0 | 100.00 % | 100.00 % | 100.00 % | 100.00 % / 100.00 % / 100.00 % | +0.00 / +0.00 / +0.00 |

### Catégories — HYBRID

P/R/F1 en pourcentage ; deltas en points. TP/FP/FN et support concernent le holdout.

| Groupe | Support H | TP H | FP H | FN H | P H | R H | F1 H | P/R/F1 B | Δ P/R/F1 |
|---|---|---|---|---|---|---|---|---|---|
| african_context | 38 | 35 | 2 | 3 | 94.59 % | 92.11 % | 93.33 % | 94.64 % / 91.38 % / 92.98 % | -0.05 / +0.73 / +0.35 |
| ai_prompt | 30 | 25 | 6 | 5 | 80.65 % | 83.33 % | 81.97 % | 100.00 % / 97.30 % / 98.63 % | -19.35 / -13.96 / -16.66 |
| contact | 34 | 34 | 1 | 0 | 97.14 % | 100.00 % | 98.55 % | 97.78 % / 100.00 % / 98.88 % | -0.63 / +0.00 / -0.33 |
| hard_negative | 26 | 22 | 6 | 4 | 78.57 % | 84.62 % | 81.48 % | 81.58 % / 88.57 % / 84.93 % | -3.01 / -3.96 / -3.45 |
| identity | 33 | 31 | 1 | 2 | 96.88 % | 93.94 % | 95.38 % | 96.43 % / 98.18 % / 97.30 % | +0.45 / -4.24 / -1.91 |
| mobile_money | 29 | 26 | 2 | 3 | 92.86 % | 89.66 % | 91.23 % | 95.12 % / 95.12 % / 95.12 % | -2.26 / -5.47 / -3.89 |
| technical | 27 | 25 | 4 | 2 | 86.21 % | 92.59 % | 89.29 % | 92.50 % / 100.00 % / 96.10 % | -6.29 / -7.41 / -6.82 |

## Origine et mécanisme des erreurs hybrides

FP : source observable portée par la prédiction. FN : composant attendu selon le label, pas une source prédite. Fusion seulement si un candidat exact disparaît entre les sorties des détecteurs et la sortie fusionnée.

| origin | FP | FN |
|---|---|---|
| NER | 22 | 0 |
| NER attendu | 0 | 12 |
| REGEX attendu | 0 | 7 |

| mechanism | FP | FN |
|---|---|---|
| absence de détection | 0 | 7 |
| détection sans annotation | 9 | 0 |
| erreur de frontière | 2 | 1 |
| erreur de label | 8 | 8 |
| frontière et label | 3 | 3 |

Les candidats NER observés sont déjà filtrés au seuil : on ne peut pas attribuer une absence à un score trop bas ou à une cause d’entraînement sans autre expérience. La réexécution ne supprime aucun FN exact via la fusion ; les résultats sont attribués aux détecteurs dans ce périmètre uniquement.

## Inventaire hybride des FN

| ID | Catégorie | Entité attendue | Composant attendu | Mécanisme |
|---|---|---|---|---|
| holdout_identity_009 | identity | Basile → PERSONNE [51,57) | NER attendu | absence de détection |
| holdout_identity_018 | identity | 22 janvier 1979 → DATE_NAISSANCE [46,61) | REGEX attendu | absence de détection |
| holdout_african_context_002 | african_context | Kokouvi Lantam → PERSONNE [14,28) | NER attendu | erreur de frontière |
| holdout_african_context_012 | african_context | Menuiserie Lune de Cèdre → ORGANISATION [91,115) | NER attendu | erreur de label |
| holdout_african_context_013 | african_context | Kpatcha Sondé → PERSONNE [26,39) | NER attendu | absence de détection |
| holdout_mobile_money_001 | mobile_money | Flooz → ORGANISATION [13,18) | NER attendu | erreur de label |
| holdout_mobile_money_020 | mobile_money | fictfr2bxxx → BIC [57,68) | REGEX attendu | absence de détection |
| holdout_mobile_money_024 | mobile_money | TESTTG4DXXX → BIC [65,76) | REGEX attendu | absence de détection |
| holdout_technical_014 | technical | DemoSandbox203_QwErTy5829 → CLE_API [29,54) | REGEX attendu | erreur de label |
| holdout_technical_016 | technical | JsonDemo203_UiOpAs7392 → TOKEN_SECRET [38,60) | REGEX attendu | erreur de label |
| holdout_ai_prompt_002 | ai_prompt | Komivi Dagnon → PERSONNE [45,58) | NER attendu | erreur de label |
| holdout_ai_prompt_002 | ai_prompt | Mosaïque des Rives → ORGANISATION [77,95) | NER attendu | frontière et label |
| holdout_ai_prompt_012 | ai_prompt | Hanaë Montclar → PERSONNE [74,88) | NER attendu | frontière et label |
| holdout_ai_prompt_013 | ai_prompt | Rucher des Collines → ORGANISATION [104,123) | NER attendu | erreur de label |
| holdout_ai_prompt_020 | ai_prompt | SUP-739582 → IDENTIFIANT [55,65) | REGEX attendu | frontière et label |
| holdout_hard_negative_026 | hard_negative | Mixx → ORGANISATION [32,36) | NER attendu | erreur de label |
| holdout_hard_negative_026 | hard_negative | Flooz → ORGANISATION [40,45) | NER attendu | erreur de label |
| holdout_hard_negative_035 | hard_negative | DEMOFR5EXXX → BIC [67,78) | REGEX attendu | absence de détection |
| holdout_hard_negative_040 | hard_negative | Tissage des Brumes → ORGANISATION [21,39) | NER attendu | absence de détection |

## Inventaire hybride des FP

| ID | Catégorie | Entité prédite | Source | Score | Mécanisme |
|---|---|---|---|---|---|
| holdout_identity_024 | identity | Passeport → AUTRE [0,9) | NER | 0.710538 | détection sans annotation |
| holdout_contact_003 | contact | SMS → AUTRE [44,47) | NER | 0.760690 | détection sans annotation |
| holdout_african_context_002 | african_context | Kokouvi → PERSONNE [14,21) | NER | 0.799473 | erreur de frontière |
| holdout_african_context_012 | african_context | Menuiserie Lune de Cèdre → LIEU [91,115) | NER | 0.750260 | erreur de label |
| holdout_mobile_money_001 | mobile_money | Flooz → AUTRE [13,18) | NER | 0.892067 | erreur de label |
| holdout_mobile_money_010 | mobile_money | SWIFT → AUTRE [8,13) | NER | 0.833811 | détection sans annotation |
| holdout_technical_005 | technical | MAC → AUTRE [9,12) | NER | 0.847270 | détection sans annotation |
| holdout_technical_014 | technical | DemoSandbox203_QwErTy5829 → AUTRE [29,54) | NER | 0.871343 | erreur de label |
| holdout_technical_016 | technical | JSON → AUTRE [22,26) | NER | 0.927149 | détection sans annotation |
| holdout_technical_016 | technical | JsonDemo203_UiOpAs7392 → AUTRE [38,60) | NER | 0.975602 | erreur de label |
| holdout_ai_prompt_002 | ai_prompt | Komivi Dagnon → ORGANISATION [45,58) | NER | 0.907292 | erreur de label |
| holdout_ai_prompt_002 | ai_prompt | Mosaïque des → ORGANISATION [77,89) | NER | 0.882373 | erreur de frontière |
| holdout_ai_prompt_002 | ai_prompt | Rives → LIEU [90,95) | NER | 0.814955 | frontière et label |
| holdout_ai_prompt_012 | ai_prompt | Hana → LIEU [74,78) | NER | 0.750439 | frontière et label |
| holdout_ai_prompt_013 | ai_prompt | Rucher des Collines → PERSONNE [104,123) | NER | 0.983851 | erreur de label |
| holdout_ai_prompt_020 | ai_prompt | SUP- → AUTRE [55,59) | NER | 0.913180 | frontière et label |
| holdout_hard_negative_003 | hard_negative | HTTP → AUTRE [19,23) | NER | 0.997244 | détection sans annotation |
| holdout_hard_negative_011 | hard_negative | BIC → AUTRE [41,44) | NER | 0.832258 | détection sans annotation |
| holdout_hard_negative_026 | hard_negative | Mixx → AUTRE [32,36) | NER | 0.876243 | erreur de label |
| holdout_hard_negative_026 | hard_negative | Flooz → AUTRE [40,45) | NER | 0.884690 | erreur de label |
| holdout_hard_negative_034 | hard_negative | MAC → AUTRE [13,16) | NER | 0.933814 | détection sans annotation |
| holdout_hard_negative_036 | hard_negative | UUID → AUTRE [22,26) | NER | 0.900614 | détection sans annotation |

L’[annexe exhaustive](HOLDOUT_V1_ERRORS.md) couvre **les deux modes**, avec texte complet, attendu, prédit, origine, score, erreurs de label/frontière et candidats avant fusion. L’[archive JSON](HOLDOUT_V1_RESULTS.json) conserve ces données, les métriques et les empreintes de référence.

## Analyse de la généralisation des règles

Le score global REGEX augmente légèrement, mais il ne faut pas conclure à une
amélioration générale : les entités structurées représentent **126/217 = 58,06 %**
du holdout, contre **162/307 = 52,77 %** du benchmark. Les noms, lieux et
organisations non couverts par REGEX restent inclus dans le rappel global.

Sur les **seuls labels structurés**, analyse descriptive complémentaire après
exécution, le rappel passe de **162/162 = 100 %** sur Benchmark v1 à
**119/126 = 94,44 %** sur Holdout v1. Les sept omissions sont réelles malgré
la hausse du F1 global. Ce sous-ensemble n'est pas une nouvelle métrique optimisée
ni une sélection de cas réussis : il regroupe tous les labels hors NER.

| Famille modifiée | TP / attendus sur holdout (REGEX) | Rappel | Observation |
|---|---:|---:|---|
| TELEPHONE | 30 / 30 | 100 % | Nouvelles valeurs avec points, NBSP, NNBSP et notation `(0)` reconnues. |
| NUMERO_COMPTE | 9 / 9 | 100 % | Contextes nus/explicites et valeur sur la ligne suivante reconnus. |
| NUMERO_CNI | 5 / 5 | 100 % | Formulations variées et retour à la ligne reconnus. |
| IDENTIFIANT_UTILISATEUR | 5 / 5 | 100 % | `user`, login, username et identifiant utilisateur reconnus. |
| DATE_NAISSANCE | 3 / 4 | 75 % | « date de naissance est … » ne correspond pas au contexte admis. |
| CLE_API | 5 / 6 | 83,33 % | Le libellé éloigné « Clé API de mon bac à sable : … » est manqué. |
| TOKEN_SECRET | 5 / 6 | 83,33 % | La clé JSON entre guillemets (`"token":`) reste manquée, même si une valeur citée après une clé nue fonctionne. |
| BIC | 2 / 5 | 40 % | Contextes trop éloignés, ponctuation/apostrophe et casse minuscule exposent les bornes actuelles. |

Ces huit labels correspondent aux sept familles de changements (clés et tokens
étaient regroupés). Ils totalisent **64 TP / 70 attendus**, soit 91,43 % de rappel.
Le septième FN structuré relève d'IDENTIFIANT, règle non modifiée par v2 :
« référence client est SUP-739582 » n'utilise pas le séparateur requis.

### Garde-fous et couverture réelle des restrictions

**Aucun FP REGEX sur les 200 scénarios.** Les plages d'années (`2030-2031`,
`1988-1989`), montants, port 9092, version 2031.4, HTTP 429, nombre sans contexte
et IP invalide n'ont pas généré de fausse détection REGEX. Les adresses IPv4
annotées restent ADRESSE_IP ; leurs détections exactes ne sont pas des FP.
Les 20 premiers hard negatives sans annotation sont exempts de FP REGEX.

Le **BIC minuscule** apparaît et est manqué (`holdout_mobile_money_020`). Ce
scénario cumule également des mots intermédiaires et une virgule : il ne permet
pas d'isoler expérimentalement la seule causalité de la casse. Les deux autres
BIC manqués exposent un contexte dépassant les limites de distance, avec une
apostrophe dans l'un des cas. Aucune variante diagnostique n'a été ajoutée au corpus.

La restriction **téléphone valide ressemblant à une plage d'années n'est pas
testée positivement dans ce holdout**. Les scénarios présents portent sur de
vraies périodes annuelles ; leur rejet ne démontre pas l'absence de perte de
rappel pour un véritable téléphone écrit en groupes de quatre chiffres. Cette
lacune de couverture est documentée sans enrichir le corpus après gel.

### Place du NER et de la fusion

Les **22 FP hybrides portent la source NER**. Sur les 19 FN, **12 concernent des
labels attendus du NER**, et **7 des labels structurés attendus des REGEX**.
Aucun candidat exact correspondant à ces FN n'a été supprimé par la fusion.
Le NER reste donc la principale source observable de fausses détections et
la majorité des omissions hybrides concernent ses labels, sans être l'unique
limite du pipeline.

Des mots génériques sont classés AUTRE (SMS, MAC, HTTP, BIC, UUID, JSON), des
personnes et organisations sont confondues, et des frontières sont tronquées.
Exemples : `Kokouvi Lantam` devient `Kokouvi`, `Komivi Dagnon` devient
ORGANISATION, `Rucher des Collines` devient PERSONNE. Une confiance élevée,
par exemple environ 0,984 pour ce dernier cas, ne garantit pas le bon label.

### Catégories africaines, hard negatives et prompts

- **african_context** : F1 hybride **93,33 %**, contre **92,98 %** sur Benchmark
  v1 (**+0,35 point**). Résultats descriptivement proches ; 38 entités seulement
  dans ce sous-ensemble du holdout, sans preuve de performance sur tous les noms africains.
- **hard_negative** : F1 hybride **81,48 %**, contre **84,93 %** (**−3,45 points**).
  Les six FP proviennent du NER ; quatre annotations attendues sont manquées.
  La présence d'entités publiques rend ce groupe différent d'un ensemble vide :
  un téléphone public ou un lieu correctement reconnu reste un TP de Task A.
- **ai_prompt** : F1 hybride **81,97 %**, contre **98,63 %** (**−16,66 points**).
  Ce sous-ensemble révèle des confusions/troncatures NER et une référence client
  manquée. Les phrases avec plusieurs entités contribuent à la dégradation.
- **technical** : F1 hybride **89,29 %**, contre **96,10 %** (**−6,82 points**) ;
  clés éloignées, syntaxe JSON et termes génériques non cibles restent problématiques.

## Régressions : ce que l'on peut et ne peut pas affirmer

Aucun nouveau faux positif REGEX n'est observé dans ce corpus. En revanche,
des limitations absentes du benchmark apparaissent sur des textes nouveaux.
Ce sont des **échecs de couverture révélés par le holdout**, pas automatiquement
des régressions causées par v2 : aucune mesure REGEX v1 sur ce holdout n'a été
effectuée, conformément au protocole. Le modèle NER est inchangé ; ses scores
plus faibles ici ne prouvent pas non plus un changement du modèle.

La baisse du F1 hybride de **4,37 points** est descriptive. Aucun test de
significativité ni intervalle de confiance n'a été calculé ; « significatif »
au sens statistique serait injustifié.

## Limites scientifiques et conclusion

Ce holdout est nouveau, figé avant inférence et sans doublon détecté. Il n'est
**pas entièrement indépendant du processus éditorial** : le même assistant
connaissait les erreurs du benchmark et a rédigé les nouveaux scénarios. Les
phrases restent synthétiques, francophones et majoritairement courtes ; certaines
valeurs/noms sont répétés. Les contrôles de similarité sont lexicaux et les
annotations n'ont pas fait l'objet d'une double relecture humaine. Le score AUTRE
n'a pas de contrepartie positive annotée. Aucun résultat ne concerne la Task B,
l'extraction DOCX/PDF, la latence ou la qualité du texte pseudonymisé.

**Les résultats soutiennent une robustesse de plusieurs extensions de REGEX v2
sur ces exemples nouveaux, sans nouveaux FP REGEX observés. Ils révèlent aussi
une généralisation incomplète sur les BIC, les contextes de naissance et de
secrets. L'hybride baisse de 94,99 % à 90,62 % de F1, notamment sur les prompts
et les textes techniques. La généralisation n'est donc pas prouvée.**

Le moteur et les annotations sont laissés intacts. Le holdout est maintenant
exposé : une future expérience NER doit utiliser un jeu de développement
distinct et un nouveau contrôle aveugle si ses erreurs servent à guider les
modifications. Ces résultats restent une référence historique, sans correction
silencieuse du corpus ni réécriture des premières mesures.

## Conservation et commandes

Fichier : `benchmark/holdout/manage.py`

```powershell
.venv\Scripts\python.exe benchmark/holdout/manage.py verify
.venv\Scripts\python.exe benchmark/holdout/manage.py run --mode regex
$env:ANONYMIS_NER_ENABLED = "true"
.venv\Scripts\python.exe benchmark/holdout/manage.py run --mode hybrid
.venv\Scripts\python.exe -m pytest -q
```

Les premières sorties existent déjà : une répétition exige `--output` vers un
nouveau dossier. Les sorties détaillées originales sont conservées sous
`benchmark/results/holdout_v1/{regex,hybrid}/`, ignorées par Git. L'archive
[HOLDOUT_V1_RESULTS.json](HOLDOUT_V1_RESULTS.json) et l'annexe
[HOLDOUT_V1_ERRORS.md](HOLDOUT_V1_ERRORS.md) sont conservées avec ce rapport.

Aucun fichier du moteur n'a été modifié pendant la construction, le gel,
l'évaluation ou l'analyse du holdout.
