# ANONYMIS — NER DATASET v1

## Objectif et verdict

**NOT_READY_FOR_FINE_TUNING**. Dataset supervisé préparatoire à une future expérience Task A,
sans entraînement, sans score NER, sans nouveau holdout et sans changement du moteur.
Le verdict ne vaut pas autorisation d'entraîner : l'utilisateur examine d'abord ce rapport.

| Critère | Résultat |
| --- | --- |
| size_2000_to_3000 | PASS |
| at_least_300_templates | PASS |
| at_most_6_variants | PASS |
| valid_spans_bio_and_unique_texts | PASS |
| all_labels_100_and_4_percent | PASS |
| person_not_dominant | PASS |
| org_coverage_20_percent | PASS |
| negatives_15_to_35_percent | PASS |
| all_splits_labels_negatives_contexts | PASS |
| no_cross_split_similarity | PASS |
| no_historical_leak_detected | PASS |
| group_size_below_10_percent | PASS |
| split_ratios_in_range | PASS |
| entity_frequency_caps | PASS |
| unseen_name_mentions_at_least_half | PASS |
| reproducible | PASS |
| provenance_known | PASS |
| editorial_review_without_blocker | FAIL |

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

2400 scénarios issus de 400 structures nouvelles, au plus six
variantes par structure ; 3978 mentions, 62297 tokens documentaires.
Les variantes partagent souvent leur syntaxe et ne sont pas indépendantes.
La génération n'a pas été guidée par les sorties d'un modèle. Aucun rééquilibrage
après observation des résultats : organisation prioritaire dans le plan éditorial,
sans recopier des exemples en fonction d'un score.

| Label | Mentions | % |
| --- | --- | --- |
| PERSONNE | 1410 | 35.44 |
| ORGANISATION | 1608 | 40.42 |
| LIEU | 588 | 14.78 |
| AUTRE | 372 | 9.35 |

| Catégorie | Scénarios |
| --- | --- |
| administrative | 210 |
| professional | 210 |
| conversation | 210 |
| ai_prompt | 210 |
| finance | 210 |
| mobile_money | 210 |
| technical | 210 |
| cultural | 210 |
| hard_negative_technical | 210 |
| hard_negative_ordinary | 210 |
| short_notes | 180 |
| long_documents | 120 |

1584 scénarios multi-entités ;
420 sans entité (17.50 %).
Longueur en tokens : moyenne 25.96, médiane
24.0, min 5, max
89, p95 39.
Longueur moyenne caractères : 142.09.
Diversité lexicale : 2766 types pour 54734
mots (ratio type/token 0.0505, sensible à la taille).

Les organisations couvrent dénominations courtes, acronymes, noms longs avec
prépositions, noms de personne ou de lieu, universités, banques, ONG, services,
associations et administrations fictives. Les négatifs techniques couvrent formats,
langages, protocoles, outils, codes, variables et paramètres ; les négatifs ordinaires
couvrent noms communs capitalisés, rubriques génériques et descriptions sans nom propre.

## Contextes éditoriaux

| Pays de contexte | Scénarios |
| --- | --- |
| Togo | 150 |
| Bénin | 150 |
| Côte d'Ivoire | 150 |
| France | 240 |
| Belgique | 240 |
| Suisse | 240 |
| Sénégal | 150 |
| Burkina Faso | 150 |
| Mali | 150 |
| Canada | 240 |
| Luxembourg | 240 |
| Guinée | 150 |
| Niger | 150 |

| Contexte | PERSONNE | ORGANISATION | LIEU | AUTRE |
| --- | --- | --- | --- | --- |
| african_context | 705 | 804 | 294 | 186 |
| other_context | 705 | 804 | 294 | 186 |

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

780 squelettes normalisés distincts ; 6000 paires
proches (0.208 % des paires possibles),
touchant 2400 scénarios.
Ces variantes proches sont conservées dans le même groupe, pas considérées comme
des observations indépendantes. Paires proches entre splits : **0**.
Paires proches avec les 765 scénarios historiques : **0** ;
doublons exacts historiques : **0**.
Toutes les paires signalées sont conservées dans les JSON d'audit, même en cas d'échec.
Les entités géographiques ou lexicales communes avec l'historique sont recensées
séparément ; partager une ville n'équivaut pas à partager un scénario.

## Splits et généralisation lexicale

Split par composantes connexes des templates, textes et squelettes proches :
400 groupes, groupe maximal 6 scénarios. Seed 20260925,
affectation gloutonne minimisant l'écart aux tailles et catégories cibles 70/15/15.
Les variantes d'un template ne peuvent jamais être distribuées entre splits.
Le champ source désigne le procédé général ; on groupe par famille de génération,
pas tous les textes synthetic_template en une seule composante.

| Split | Scénarios | % | Mentions | Tokens | Négatifs | PERSONNE | ORGANISATION | LIEU | AUTRE |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| train | 1704 | 71.00 | 2802 | 44124 | 300 | 1032 | 1116 | 402 | 252 |
| validation | 348 | 14.50 | 588 | 9032 | 60 | 198 | 234 | 102 | 54 |
| test_internal | 348 | 14.50 | 588 | 9141 | 60 | 180 | 258 | 84 | 66 |

Les personnes/organisations/œuvres fictives sont diversifiées par index de génération,
indépendamment du split ; la réservation effective de surfaces non vues est mesurée,
pas supposée. Les lieux et quelques marques courantes peuvent être partagés.

| Split | Label | Mentions | Surfaces uniques | Surfaces absentes TRAIN | % mentions non vues |
| --- | --- | --- | --- | --- | --- |
| validation | PERSONNE | 198 | 198 | 198 | 100.00 |
| validation | ORGANISATION | 234 | 234 | 214 | 91.45 |
| validation | LIEU | 102 | 69 | 2 | 1.96 |
| validation | AUTRE | 54 | 53 | 52 | 96.30 |
| test_internal | PERSONNE | 180 | 180 | 180 | 100.00 |
| test_internal | ORGANISATION | 258 | 258 | 246 | 95.35 |
| test_internal | LIEU | 84 | 61 | 8 | 15.48 |
| test_internal | AUTRE | 66 | 65 | 61 | 92.42 |

Fréquences maximales : `{'PERSONNE': 2, 'ORGANISATION': 2, 'LIEU': 13, 'AUTRE': 4}`. Fréquences exhaustives conservées dans
`processed/entity_frequencies.json`. `test_internal` appartient à l'expérience
supervisée ; ce n'est PAS NER_HOLDOUT_V2 et il n'est pas présenté comme aveugle.

## Revue éditoriale et limites

Revue documentée de 72 scénarios, par le même assistant
que celui ayant rédigé les ressources ; pas de double annotation indépendante.
Constats bloquants : `[{'id': 'LINGUISTIC_NATURALNESS', 'examples': ['anv1_ai_prompt_007_00', 'anv1_administrative_033_03', 'anv1_technical_015_01'], 'finding': 'Elisions/articles non adaptes lors de substitutions : de Ibrahim, au nom de Association, environnement de Institut. La validite des spans ne suffit pas a rendre ces formulations naturelles.', 'v2_action': 'Assembler des syntagmes avec elision et determinants explicites hors span, puis nouvelle revue linguistique.'}, {'id': 'NEGATIVE_SHORTCUT_CUES', 'examples': ['anv1_hard_negative_ordinary_008_03', 'anv1_hard_negative_ordinary_032_00', 'anv1_hard_negative_technical_024_05'], 'finding': 'De nombreux negatifs expliquent eux-memes pourquoi ils ne contiennent pas de nom cible ; plusieurs variantes ne changent que le code EX. Risque de raccourci lexical artificiel pour apprendre O.', 'v2_action': 'Remplacer ces familles dans une v2 par des messages naturels ; varier le contenu plutot que seulement un code, puis auditer la correlation des marqueurs avec les labels.'}]`.
Limites : `['400 structures, six variantes chacune : le volume ne represente pas 2400 redactions independantes.', 'Corpus uniquement synthetique et auteur unique.', 'Accords de genre et contraintes semantiques des noms organisations non garantis par le generateur.', 'Certains titres elliptiques demandent une adjudication ; exemple cultural_035.', 'Contextes nationaux parfois portes par les metadonnees seulement.']`.
Les annotations dérivent de rôles explicites dans les templates. Cela garantit
leurs offsets, pas une exhaustivité sémantique sur des textes réels. Certaines
constructions peuvent rester artificielles ; les noms de personnes ne garantissent
pas un accord grammatical de genre dans toutes les phrases.

## Reproductibilité et arrêt

Scripts : build_ner_dataset.py, split_ner_dataset.py, validate_ner_dataset.py,
audit_ner_dataset.py, avec ner_dataset_common.py. Génération déterministe sans
modèle ; seed appliquée au départage des groupes. Python 3.14.6,
bibliothèque standard pour génération/split/audit ; le vérificateur historique
réutilise les dépendances déjà présentes du projet. Aucun paquet ajouté.
Reproduction en mémoire des quatre JSONL : **passed**.
Empreintes complètes dans MANIFEST.json. Les corpus historiques et artefacts
expérimentaux ont été vérifiés avant/après, sans modification.

La phase s'arrête ici. Aucun Trainer, checkpoint, entraînement ou hyperparamètre
optimisé. Les critères en échec restent visibles ; une correction de données
nécessite une version v2, jamais une réécriture silencieuse pour changer le verdict.


### SHA-256 des quatre artefacts principaux

| Artefact | SHA-256 |
| --- | --- |
| processed\canonical.jsonl | cd97b6dd5e66ee35dc0fb13b51edb078d7e28c052fd5d8d3779b3a6a5bc033c2 |
| train.jsonl | d66b89cf18633965ab313c34afe8c87d1c9172fda960bc44ba459673a01e971c |
| validation.jsonl | 565c6e0726449587b385cc9bd92201ede30233cb2951b3c70e3f927f70df776b |
| test_internal.jsonl | f351614e28e67e788d9c20c9fcf5b9dffb3035e8f44f34d542e502324dbc52c9 |
