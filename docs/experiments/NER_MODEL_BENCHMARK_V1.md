# NER MODEL BENCHMARK v1

## Résultat et périmètre

Quatre modèles évalués sur **NER_DEV_V1 uniquement**, aux mêmes réglages principaux.
Meilleur F1 complet à 0.70 : **distilcamembert**. Meilleur F1 sur les trois labels
communs : **camembert**. Candidat satisfaisant tous les critères de remplacement
complet : **aucun**. Aucune modification du moteur de production.
Il s'agit de résultats de développement observés, pas d'une validation indépendante.

Lecture pratique à 0.70 : CamemBERT récupère 3 PERSONNE et 4 ORGANISATION
supplémentaires, mais perd 1 LIEU et ajoute 11 FP. Son rappel PERSONNE atteint
100 % et ORGANISATION 66,67 %, contre 96,70 % et 58,33 % pour la référence.
Sa latence médiane est environ 1,91 fois celle de DistilCamemBERT sur ce passage.
mBERT et XLM-R améliorent davantage le rappel ORGANISATION (77,08 % et 81,25 %),
mais régressent sur PERSONNE (87,91 % et 64,84 %) et ne couvrent pas AUTRE.
Le faible FPR négatif des modèles sans AUTRE ne prouve donc pas un filtrage
contextuel supérieur : la majorité des FP techniques de la référence sont AUTRE.

## Sélection des modèles et sources

| Modèle / fiche épinglée | Licence déclarée | Famille | Couches × dimension | Paramètres comptés | Poids Mo décimaux | Langues NER |
| --- | --- | --- | --- | --- | --- | --- |
| [distilcamembert](https://huggingface.co/cmarkea/distilcamembert-base-ner/blob/e539d952f70088b450c300c28ba455da87f2dc4b/README.md) | mit | CamemBERT distillé | 6 × 768 | 67 507 973 | 270.05 | français |
| [camembert](https://huggingface.co/Jean-Baptiste/camembert-ner/blob/ef35fe7767c1dad71f5c853838cdd80d0b3441ed/README.md) | mit | CamemBERT base | 12 × 768 | 110 035 205 | 440.17 | français |
| [mbert](https://huggingface.co/Davlan/bert-base-multilingual-cased-ner-hrl/blob/e756de7f7b8f64fea0c3d7c3872f1322fab747b1/README.md) | afl-3.0 | BERT multilingue cased | 12 × 768 | 177 269 769 | 709.11 | 10 langues dont français |
| [xlmr](https://huggingface.co/Davlan/xlm-roberta-base-ner-hrl/blob/253f557bd8249b8515114cfd7f71974fe5fa4d2f/README.md) | afl-3.0 | XLM-RoBERTa base | 12 × 768 | 277 459 977 | 1109.87 | 10 langues dont français |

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

| Modèle | Révision | Tokenizer |
| --- | --- | --- |
| distilcamembert | e539d952f70088b450c300c28ba455da87f2dc4b | CamembertTokenizerFast |
| camembert | ef35fe7767c1dad71f5c853838cdd80d0b3441ed | CamembertTokenizerFast |
| mbert | e756de7f7b8f64fea0c3d7c3872f1322fab747b1 | BertTokenizerFast |
| xlmr | 253f557bd8249b8515114cfd7f71974fe5fa4d2f | XLMRobertaTokenizerFast |

## Ontologie et mapping

| Modèle | Labels natifs | Mapping | AUTRE |
| --- | --- | --- | --- |
| distilcamembert | O, I-LOC, I-PER, I-MISC, I-ORG | PER→PERSONNE, ORG→ORGANISATION, LOC→LIEU, MISC→AUTRE | supporté via MISC |
| camembert | O, I-LOC, I-PER, I-MISC, I-ORG | PER→PERSONNE, ORG→ORGANISATION, LOC→LIEU, MISC→AUTRE | supporté via MISC |
| mbert | O, B-DATE, I-DATE, B-PER, I-PER, B-ORG, I-ORG, B-LOC, I-LOC | PER→PERSONNE, ORG→ORGANISATION, LOC→LIEU | non supporté |
| xlmr | O, B-DATE, I-DATE, B-PER, I-PER, B-ORG, I-ORG, B-LOC, I-LOC | PER→PERSONNE, ORG→ORGANISATION, LOC→LIEU | non supporté |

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
`{'distilcamembert': {}, 'camembert': {}, 'mbert': {}, 'xlmr': {}}`.

## Protocole et corpus

265 scénarios synthétiques français, **221 annotations** : PERSONNE 91,
ORGANISATION 48, LIEU 52, AUTRE 30 ; **60 scénarios négatifs**.
SHA-256 DEV : `23d9cfa26433c0c739d3c6dc2296bc177597541c34602ad9d397c857bb15ba13`.
Protocole, sources et registre figés le `2026-09-24T23:23:15.604824+00:00`.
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

| Modèle | TP | FP | FN | P | R | F1 | Macro F1 | Frontières | Labels | BER | LCR |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| distilcamembert | 192 | 51 | 29 | 79.01 | 86.88 | 82.76 | 78.56 | 8 | 11 | 3.62 | 4.98 |
| camembert | 198 | 62 | 23 | 76.15 | 89.59 | 82.33 | 78.74 | 9 | 8 | 4.07 | 3.62 |
| mbert | 167 | 34 | 54 | 83.08 | 75.57 | 79.15 | 63.50 | 16 | 6 | 7.24 | 2.71 |
| xlmr | 144 | 84 | 77 | 63.16 | 65.16 | 64.14 | 54.40 | 40 | 2 | 18.10 | 0.90 |

## Vue complémentaire — trois labels communs

Même corpus de 265 textes ; annotations ET prédictions AUTRE retirées de cette
vue uniquement, donc **191 annotations**. Ce score ne mesure pas la couverture
complète d'Anonymis. Une prédiction AUTRE à la place d'une organisation demeure
un FN organisation, mais n'est plus un FP dans cette projection.

| Modèle | Support | TP | FP | FN | P | R | F1 | Macro F1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| distilcamembert | 191 | 167 | 12 | 24 | 93.30 | 87.43 | 90.27 | 87.01 |
| camembert | 191 | 173 | 16 | 18 | 91.53 | 90.58 | 91.05 | 88.49 |
| mbert | 191 | 167 | 34 | 24 | 83.08 | 87.43 | 85.20 | 84.67 |
| xlmr | 191 | 144 | 84 | 47 | 63.16 | 75.39 | 68.74 | 72.54 |

## Résultats par label

| Modèle | Label | Support | TP | FP | FN | P | R | F1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| distilcamembert | PERSONNE | 91 | 88 | 2 | 3 | 97.78 | 96.70 | 97.24 |
| distilcamembert | ORGANISATION | 48 | 28 | 1 | 20 | 96.55 | 58.33 | 72.73 |
| distilcamembert | LIEU | 52 | 51 | 9 | 1 | 85.00 | 98.08 | 91.07 |
| distilcamembert | AUTRE | 30 | 25 | 39 | 5 | 39.06 | 83.33 | 53.19 |
| camembert | PERSONNE | 91 | 91 | 5 | 0 | 94.79 | 100.00 | 97.33 |
| camembert | ORGANISATION | 48 | 32 | 2 | 16 | 94.12 | 66.67 | 78.05 |
| camembert | LIEU | 52 | 50 | 9 | 2 | 84.75 | 96.15 | 90.09 |
| camembert | AUTRE | 30 | 25 | 46 | 5 | 35.21 | 83.33 | 49.50 |
| mbert | PERSONNE | 91 | 80 | 15 | 11 | 84.21 | 87.91 | 86.02 |
| mbert | ORGANISATION | 48 | 37 | 11 | 11 | 77.08 | 77.08 | 77.08 |
| mbert | LIEU | 52 | 50 | 8 | 2 | 86.21 | 96.15 | 90.91 |
| mbert | AUTRE | 30 | 0 | 0 | 30 | 0.00 | 0.00 | 0.00 |
| xlmr | PERSONNE | 91 | 59 | 58 | 32 | 50.43 | 64.84 | 56.73 |
| xlmr | ORGANISATION | 48 | 39 | 13 | 9 | 75.00 | 81.25 | 78.00 |
| xlmr | LIEU | 52 | 46 | 13 | 6 | 77.97 | 88.46 | 82.88 |
| xlmr | AUTRE | 30 | 0 | 0 | 30 | 0.00 | 0.00 | 0.00 |

## Hard negatives

Les mêmes 60 négatifs originaux servent à tous les modèles ; les textes avec un
titre AUTRE ne sont jamais ajoutés artificiellement à ce groupe.

| Modèle | Scénarios | Avec FP | FPR % | FP | FP PERSONNE | FP ORG | FP LIEU | FP AUTRE |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| distilcamembert | 60 | 30 | 50.00 | 31 | 0 | 0 | 0 | 31 |
| camembert | 60 | 39 | 65.00 | 40 | 3 | 0 | 1 | 36 |
| mbert | 60 | 4 | 6.67 | 4 | 3 | 1 | 0 | 0 |
| xlmr | 60 | 5 | 8.33 | 7 | 6 | 1 | 0 | 0 |

## Erreurs de frontières et de labels

| Modèle | Absence | Label seul | Frontière seule | Mixte | FP sans annotation |
| --- | --- | --- | --- | --- | --- |
| distilcamembert | 12 | 9 | 6 | 2 | 33 |
| camembert | 8 | 6 | 7 | 2 | 43 |
| mbert | 35 | 3 | 13 | 3 | 7 |
| xlmr | 37 | 0 | 38 | 2 | 11 |

| Modèle | Attendu | Prédit | FN concernés |
| --- | --- | --- | --- |
| distilcamembert | ORGANISATION | AUTRE | 4 |
| distilcamembert | ORGANISATION | LIEU | 7 |
| camembert | AUTRE | PERSONNE | 1 |
| camembert | LIEU | PERSONNE | 1 |
| camembert | ORGANISATION | AUTRE | 1 |
| camembert | ORGANISATION | LIEU | 5 |
| mbert | ORGANISATION | LIEU | 3 |
| mbert | PERSONNE | LIEU | 3 |
| xlmr | PERSONNE | ORGANISATION | 2 |

Exemples sélectionnés par ordre du corpus, pas par préférence de modèle :

| Modèle | ID | Diagnostic | Attendu | Prédit |
| --- | --- | --- | --- | --- |
| distilcamembert | person_african_004 | boundary | Yao Adoté | Dr Yao Adoté |
| distilcamembert | org_african_007 | label | Institut des métiers du Golfe | Institut des métiers du Golfe |
| distilcamembert | person_african_027 | absence | Grâce Ahouansou | ∅ |
| camembert | org_other_001 | boundary | Vergers du Vercors | Vergers |
| camembert | org_african_020 | label | Maison des initiatives de Kpalimé | Maison des initiatives de Kpalimé |
| camembert | org_african_004 | absence | Université de Lomé | ∅ |
| mbert | person_african_017 | boundary | Awa-Marie Konaté | wa-Marie Konaté |
| mbert | person_african_002 | label | Sena Amouzou | Sena Amouzou |
| mbert | person_african_007 | absence | Akouvi Sélom | ∅ |
| xlmr | person_african_001 | boundary | Abla Koudjina | Koudjina |
| xlmr | person_african_027 | absence | Grâce Ahouansou | ∅ |

## Catégories — seuil 0.70

Les F1 des catégories sans annotations positives sont zéro par convention ; lire leurs FP.

| Modèle | Catégorie | Scénarios | Support | TP | FP | FN | P | R | F1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| distilcamembert | ai_prompt | 15 | 18 | 15 | 2 | 3 | 88.24 | 83.33 | 85.71 |
| distilcamembert | hard_negative_ordinary | 20 | 0 | 0 | 0 | 0 | 0.00 | 0.00 | 0.00 |
| distilcamembert | hard_negative_technical | 40 | 0 | 0 | 31 | 0 | 0.00 | 0.00 | 0.00 |
| distilcamembert | misc_positive | 25 | 26 | 22 | 2 | 4 | 91.67 | 84.62 | 88.00 |
| distilcamembert | org_african | 20 | 20 | 10 | 6 | 10 | 62.50 | 50.00 | 55.56 |
| distilcamembert | org_other | 20 | 20 | 13 | 5 | 7 | 72.22 | 65.00 | 68.42 |
| distilcamembert | person_african | 35 | 38 | 36 | 1 | 2 | 97.30 | 94.74 | 96.00 |
| distilcamembert | person_other | 35 | 38 | 38 | 0 | 0 | 100.00 | 100.00 | 100.00 |
| distilcamembert | place_african | 20 | 23 | 23 | 0 | 0 | 100.00 | 100.00 | 100.00 |
| distilcamembert | place_other | 20 | 23 | 22 | 1 | 1 | 95.65 | 95.65 | 95.65 |
| distilcamembert | technical_positive | 15 | 15 | 13 | 3 | 2 | 81.25 | 86.67 | 83.87 |
| camembert | ai_prompt | 15 | 18 | 16 | 2 | 2 | 88.89 | 88.89 | 88.89 |
| camembert | hard_negative_ordinary | 20 | 0 | 0 | 6 | 0 | 0.00 | 0.00 | 0.00 |
| camembert | hard_negative_technical | 40 | 0 | 0 | 34 | 0 | 0.00 | 0.00 | 0.00 |
| camembert | misc_positive | 25 | 26 | 21 | 7 | 5 | 75.00 | 80.77 | 77.78 |
| camembert | org_african | 20 | 20 | 13 | 5 | 7 | 72.22 | 65.00 | 68.42 |
| camembert | org_other | 20 | 20 | 13 | 3 | 7 | 81.25 | 65.00 | 72.22 |
| camembert | person_african | 35 | 38 | 38 | 0 | 0 | 100.00 | 100.00 | 100.00 |
| camembert | person_other | 35 | 38 | 38 | 0 | 0 | 100.00 | 100.00 | 100.00 |
| camembert | place_african | 20 | 23 | 23 | 0 | 0 | 100.00 | 100.00 | 100.00 |
| camembert | place_other | 20 | 23 | 22 | 1 | 1 | 95.65 | 95.65 | 95.65 |
| camembert | technical_positive | 15 | 15 | 14 | 4 | 1 | 77.78 | 93.33 | 84.85 |
| mbert | ai_prompt | 15 | 18 | 15 | 0 | 3 | 100.00 | 83.33 | 90.91 |
| mbert | hard_negative_ordinary | 20 | 0 | 0 | 2 | 0 | 0.00 | 0.00 | 0.00 |
| mbert | hard_negative_technical | 40 | 0 | 0 | 2 | 0 | 0.00 | 0.00 | 0.00 |
| mbert | misc_positive | 25 | 26 | 0 | 0 | 26 | 0.00 | 0.00 | 0.00 |
| mbert | org_african | 20 | 20 | 16 | 4 | 4 | 80.00 | 80.00 | 80.00 |
| mbert | org_other | 20 | 20 | 17 | 6 | 3 | 73.91 | 85.00 | 79.07 |
| mbert | person_african | 35 | 38 | 32 | 6 | 6 | 84.21 | 84.21 | 84.21 |
| mbert | person_other | 35 | 38 | 35 | 7 | 3 | 83.33 | 92.11 | 87.50 |
| mbert | place_african | 20 | 23 | 22 | 1 | 1 | 95.65 | 95.65 | 95.65 |
| mbert | place_other | 20 | 23 | 22 | 1 | 1 | 95.65 | 95.65 | 95.65 |
| mbert | technical_positive | 15 | 15 | 8 | 5 | 7 | 61.54 | 53.33 | 57.14 |
| xlmr | ai_prompt | 15 | 18 | 12 | 8 | 6 | 60.00 | 66.67 | 63.16 |
| xlmr | hard_negative_ordinary | 20 | 0 | 0 | 4 | 0 | 0.00 | 0.00 | 0.00 |
| xlmr | hard_negative_technical | 40 | 0 | 0 | 3 | 0 | 0.00 | 0.00 | 0.00 |
| xlmr | misc_positive | 25 | 26 | 0 | 0 | 26 | 0.00 | 0.00 | 0.00 |
| xlmr | org_african | 20 | 20 | 16 | 7 | 4 | 69.57 | 80.00 | 74.42 |
| xlmr | org_other | 20 | 20 | 18 | 4 | 2 | 81.82 | 90.00 | 85.71 |
| xlmr | person_african | 35 | 38 | 28 | 14 | 10 | 66.67 | 73.68 | 70.00 |
| xlmr | person_other | 35 | 38 | 23 | 28 | 15 | 45.10 | 60.53 | 51.69 |
| xlmr | place_african | 20 | 23 | 20 | 5 | 3 | 80.00 | 86.96 | 83.33 |
| xlmr | place_other | 20 | 23 | 21 | 3 | 2 | 87.50 | 91.30 | 89.36 |
| xlmr | technical_positive | 15 | 15 | 6 | 8 | 9 | 42.86 | 40.00 | 41.38 |

## Contextes africains : description avec supports

| Modèle | Groupe | Support africain | P africain | R africain | Support autre | P autre | R autre | Écart R points |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| distilcamembert | person | 38 | 97.30 | 94.74 | 38 | 100.00 | 100.00 | -5.26 |
| distilcamembert | org | 20 | 62.50 | 50.00 | 20 | 72.22 | 65.00 | -15.00 |
| distilcamembert | place | 23 | 100.00 | 100.00 | 23 | 95.65 | 95.65 | +4.35 |
| camembert | person | 38 | 100.00 | 100.00 | 38 | 100.00 | 100.00 | +0.00 |
| camembert | org | 20 | 72.22 | 65.00 | 20 | 81.25 | 65.00 | +0.00 |
| camembert | place | 23 | 100.00 | 100.00 | 23 | 95.65 | 95.65 | +4.35 |
| mbert | person | 38 | 84.21 | 84.21 | 38 | 83.33 | 92.11 | -7.89 |
| mbert | org | 20 | 80.00 | 80.00 | 20 | 73.91 | 85.00 | -5.00 |
| mbert | place | 23 | 95.65 | 95.65 | 23 | 95.65 | 95.65 | +0.00 |
| xlmr | person | 38 | 66.67 | 73.68 | 38 | 45.10 | 60.53 | +13.16 |
| xlmr | org | 20 | 69.57 | 80.00 | 20 | 81.82 | 90.00 | -10.00 |
| xlmr | place | 23 | 80.00 | 86.96 | 23 | 87.50 | 91.30 | -4.35 |

Ce sont des contextes éditoriaux, pas des identités inférées. Les écarts observés
sur ces petits sous-ensembles ne démontrent aucun biais, ni un effet causal de
l'architecture ou des langues d'entraînement.

## Sensibilité au seuil — aucune optimisation par modèle

Le seuil 0.70 n'est pas une calibration commune des probabilités. La grille fixe
ci-dessous rend visible le compromis ; elle ne change pas le classement principal.
Aucun seuil par label ni nouvelle agrégation n'est recherché.

| Modèle | Seuil | TP | FP | FN | P | R | F1 complet | F1 commun | Négatifs touchés |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| distilcamembert | 0.00 | 196 | 81 | 25 | 70.76 | 88.69 | 78.71 | 86.73 | 40 |
| distilcamembert | 0.50 | 196 | 72 | 25 | 73.13 | 88.69 | 80.16 | 87.86 | 38 |
| distilcamembert | 0.60 | 195 | 60 | 26 | 76.47 | 88.24 | 81.93 | 89.24 | 34 |
| distilcamembert | 0.70 | 192 | 51 | 29 | 79.01 | 86.88 | 82.76 | 90.27 | 30 |
| distilcamembert | 0.80 | 191 | 39 | 30 | 83.04 | 86.43 | 84.70 | 90.71 | 22 |
| distilcamembert | 0.90 | 184 | 30 | 37 | 85.98 | 83.26 | 84.60 | 89.08 | 18 |
| camembert | 0.00 | 204 | 78 | 17 | 72.34 | 92.31 | 81.11 | 90.63 | 50 |
| camembert | 0.50 | 204 | 74 | 17 | 73.38 | 92.31 | 81.76 | 91.09 | 46 |
| camembert | 0.60 | 201 | 66 | 20 | 75.28 | 90.95 | 82.38 | 91.43 | 43 |
| camembert | 0.70 | 198 | 62 | 23 | 76.15 | 89.59 | 82.33 | 91.05 | 39 |
| camembert | 0.80 | 194 | 55 | 27 | 77.91 | 87.78 | 82.55 | 90.62 | 33 |
| camembert | 0.90 | 184 | 46 | 37 | 80.00 | 83.26 | 81.60 | 88.83 | 31 |
| mbert | 0.00 | 167 | 39 | 54 | 81.07 | 75.57 | 78.22 | 84.13 | 5 |
| mbert | 0.50 | 167 | 38 | 54 | 81.46 | 75.57 | 78.40 | 84.34 | 5 |
| mbert | 0.60 | 167 | 35 | 54 | 82.67 | 75.57 | 78.96 | 84.99 | 4 |
| mbert | 0.70 | 167 | 34 | 54 | 83.08 | 75.57 | 79.15 | 85.20 | 4 |
| mbert | 0.80 | 167 | 29 | 54 | 85.20 | 75.57 | 80.10 | 86.30 | 3 |
| mbert | 0.90 | 164 | 23 | 57 | 87.70 | 74.21 | 80.39 | 86.77 | 1 |
| xlmr | 0.00 | 145 | 104 | 76 | 58.23 | 65.61 | 61.70 | 65.91 | 6 |
| xlmr | 0.50 | 145 | 103 | 76 | 58.47 | 65.61 | 61.83 | 66.06 | 6 |
| xlmr | 0.60 | 145 | 88 | 76 | 62.23 | 65.61 | 63.88 | 68.40 | 6 |
| xlmr | 0.70 | 144 | 84 | 77 | 63.16 | 65.16 | 64.14 | 68.74 | 5 |
| xlmr | 0.80 | 141 | 80 | 80 | 63.80 | 63.80 | 63.80 | 68.45 | 5 |
| xlmr | 0.90 | 136 | 68 | 85 | 66.67 | 61.54 | 64.00 | 68.86 | 5 |

## Coût local mesuré

| Modèle | Chargement s | Inférence totale s | Médiane ms/texte | p95 ms/texte | Pic processus Mio |
| --- | --- | --- | --- | --- | --- |
| distilcamembert | 2.97 | 12.81 | 44.79 | 74.35 | 637.3 |
| camembert | 2.86 | 23.78 | 85.75 | 121.94 | 796.9 |
| mbert | 3.38 | 20.12 | 74.21 | 88.60 | 1011.3 |
| xlmr | 6.05 | 22.15 | 80.97 | 104.02 | 1678.6 |

La latence comprend le pipeline et la normalisation NER, hors fusion/évaluation/E/S.
Le pic mémoire inclut l'interpréteur, les bibliothèques et le chargement, pas seulement
les poids. Processus séparés, ordre fixe, un passage après échauffement : mesures
indicatives dépendantes du matériel, du cache disque et de la charge de la machine.
Pas de conclusion de débit en production ni d'économie sur GPU.

Environnement : Python 3.14.6 ;
Windows-11-10.0.26200-SP0 ; CPU Intel64 Family 6 Model 142 Stepping 10, GenuineIntel.
Versions : `{'torch': '2.14.0', 'transformers': '4.57.6', 'tokenizers': '0.22.2', 'sentencepiece': '0.2.2', 'huggingface-hub': '0.36.2', 'safetensors': '0.8.0'}`.

## Recommandation expérimentale

Les critères ont été fixés avant ces inférences : couverture des quatre labels,
rappel PERSONNE maintenu, rappel ORG accru, moins de FP, frontières non augmentées,
F1 maintenu et pas de baisse >2 points du rappel LIEU/AUTRE ou de la précision
PERSONNE/ORG. Les modèles sans AUTRE ne sont donc pas des remplaçants complets.

| Modèle | Critères non satisfaits |
| --- | --- |
| camembert | fp_reduced, boundaries_not_increased, person_org_precision_preserved, f1_maintained |
| mbert | supports_all_four_labels, person_recall_maintained, boundaries_not_increased, lieu_autre_recall_preserved, person_org_precision_preserved, f1_maintained |
| xlmr | supports_all_four_labels, person_recall_maintained, fp_reduced, boundaries_not_increased, lieu_autre_recall_preserved, person_org_precision_preserved, f1_maintained |

Candidat complet : **aucun selon ce protocole**. Le meilleur F1 complet
est **distilcamembert** et le meilleur F1 commun **camembert**, sans confondre leurs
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
et décisions sont conservés sous `experiments/ner_model_benchmark_v1/results/dev_v1`. Les CSV facilitent la
réutilisation des tableaux. Commandes : `experiments/ner_model_benchmark_v1/README.md`.

Validation automatisée : `.\.venv\Scripts\python.exe -m pytest -q` — **285 tests réussis**.

## Audit complémentaire du tokenizer après les mesures

Transformers 4.57.6 a émis un avertissement « incorrect regex pattern » associé
à Mistral lors du chargement des deux modèles Davlan. Le code installé
`tokenization_utils_base.py`, lignes 2460–2496, active cet avertissement local
lorsque la configuration ne contient pas `transformers_version` : la sortie
anticipée pour un modèle non-Mistral est alors contournée. Les deux configurations
Davlan n'ont effectivement pas ce champ ; leurs types sont `bert` et `xlm-roberta`.

L'audit `experiments/ner_model_benchmark_v1/tokenizer_audit.py` charge les tokenizers
fast et slow des mêmes révisions, hors ligne, puis compare leurs identifiants de
tokens sur les 265 textes DEV. **Aucune différence pour les quatre modèles.**
Les backends constatés sont WordPiece pour mBERT et Unigram pour les trois autres.
Le drapeau de correction Mistral reste désactivé ; aucun paramètre expérimental,
poids ou résultat n'a été modifié. Cette vérification établit la cohérence fast/slow
sur ce DEV, sans prétendre garantir toute segmentation possible.

Les avertissements, types de tokenizers, résultats de comparaison et SHA du code
Transformers inspecté sont archivés dans
`experiments/ner_model_benchmark_v1/results/dev_v1/tokenizer_audit.json`.
Cet audit postérieur est distinct du protocole figé avant les scores. Cette section
et la lecture pratique initiale sont des ajouts éditoriaux au rapport généré ;
le générateur reproduit les tableaux et décisions issus des métriques archivées.
