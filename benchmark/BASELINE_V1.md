# Baseline Anonymis v1 — 24 septembre 2026

Exécutions réelles sur le corpus final : **300 scénarios, 307 entités**, dont
265 annotées sensibles et 42 non sensibles. Correspondance stricte du label et
des offsets, Task A uniquement. Aucun changement du moteur, des regex ou du seuil.

| Mode | Precision | Recall | F1 | TP | FP | FN |
|---|---:|---:|---:|---:|---:|---:|
| REGEX | 99,33 % | 48,53 % | 65,21 % | 149 | 1 | 158 |
| NER | 75,43 % | 43,00 % | 54,77 % | 132 | 43 | 175 |
| Hybride | 92,74 % | 91,53 % | 92,13 % | 281 | 22 | 26 |

Tous les modes sont évalués contre les mêmes 307 annotations. Les résultats
REGEX/NER isolés incluent donc leurs limites de couverture respectives.

## Résultats hybrides par catégorie

| Catégorie | Precision | Recall | F1 | TP | FP | FN |
|---|---:|---:|---:|---:|---:|---:|
| identity | 96,30 % | 94,55 % | 95,41 % | 52 | 2 | 3 |
| contact | 97,62 % | 93,18 % | 95,35 % | 41 | 1 | 3 |
| african_context | 94,64 % | 91,38 % | 92,98 % | 53 | 3 | 5 |
| mobile_money | 94,74 % | 87,80 % | 91,14 % | 36 | 2 | 5 |
| technical | 87,18 % | 91,89 % | 89,47 % | 34 | 5 | 3 |
| ai_prompt | 100,00 % | 94,59 % | 97,22 % | 35 | 0 | 2 |
| hard_negative | 76,92 % | 85,71 % | 81,08 % | 30 | 9 | 5 |

Dans les hard negatives, les 30 TP correspondent à de vraies entités publiques.
Ils ne signifient pas qu'une anonymisation de ces entités serait justifiée.

## Erreurs observées en hybride

- `hard_negative_007` : `2026-2027` détecté comme TELEPHONE par regex (FP).
- `hard_negative_002`, `hard_negative_012` : `HTTP 403` et `UUID` détectés
  comme AUTRE par NER, alors que ce sont des termes génériques (FP).
- `identity_019` : `Louise d'Arven` découpé en `Louise d` et `Arven`
  (deux FP et un FN en appariement strict).
- `african_context_006` : `Sika Adomé` classé ORGANISATION au lieu de
  PERSONNE (un FP et un FN).
- `african_context_043` et `ai_prompt_011` : `Dodzi Ananou` manqué.
- `contact_035`, `contact_036`, `contact_038` : téléphones avec `(0)`,
  points ou espaces insécables manqués.
- `identity_034` : `18 août 1990` non détecté comme DATE_NAISSANCE.
- `technical_026` et `technical_027` : secrets entre guillemets manqués par
  regex et classés AUTRE par NER, au lieu de CLE_API/TOKEN_SECRET.
- `mobile_money_035` : numéro de compte après « le compte » manqué,
  alors qu'il est explicitement bancaire dans la phrase.

Le détail complet, notamment les scores NER et les positions, se trouve dans
`results/<mode>/errors.json` et `report.md`. `predictions.json` permet de comparer
toutes les sorties, pas seulement les erreurs. Les résultats par label et les
métadonnées de référence sont conservés dans [baseline_v1.json](baseline_v1.json).
Ce fichier est une référence volontairement versionnée ; les rapports temporaires
de `results/` restent ignorés par Git.

## Configuration et preuves

- Python 3.14.6, Windows 11, CPU, un thread, graine 0.
- Modèle : `cmarkea/distilcamembert-base-ner`.
- Révision : `e539d952f70088b450c300c28ba455da87f2dc4b`.
- Seuil : 0,70 ; Transformers 4.57.6 ; PyTorch 2.14.0 ; tokenizers 0.22.2.
- Modèle chargé depuis le cache local, téléchargement interdit dans les trois modes.
- SHA-256 du dataset :
  `1b06f9a757293e439a52b29d4f5e51a3efd2fae027c54dbf7b5e99be6e252dc1`.
- SHA-256 des poids :
  `3e05cfc8538eda6bf0aa6932533c0533cbf063ddc245705ccb421ebb9a8da97c`.
- 112 tests Python réussis : 75 existants et 37 tests du benchmark.
- 6 tests Node de l'extension réussis.
- Deux exécutions hybrides indépendantes : prédictions, erreurs et résumés
  identiques (scores de confiance inclus), vérifiés par comparaison des sorties.
- Dataset validé, reconstruction identique, pas de duplication des anciennes
  phrases, empreinte gelée contrôlée à l'exécution.

Une annotation omise a été corrigée avant le gel final et les trois modes ont
été relancés ; voir [l'audit éditorial](data/ANNOTATION_AUDIT.md).

## Limites et suite

**Task B non évaluée** : le moteur n'expose pas de décision contextuelle de
sensibilité. Le score de 92,13 % ne mesure donc pas la capacité à choisir les
seules informations réellement privées à pseudonymiser.

La baseline est reproductible sur ce corpus synthétique ; elle ne constitue
pas une estimation statistique de la performance sur tous les textes réels.
Il reste souhaitable de faire une relecture indépendante des annotations.
Les futurs changements devront utiliser un jeu de développement distinct et
être évalués sur ce même v1. Une nouvelle version sera nécessaire pour élargir
la couverture (textes longs, AUTRE positif, autres langues, extraction de fichiers).
