# NER DATASET v2 — protocole fixé avant construction et audit

Date : 2026-09-25. Task A exclusivement. Aucun entraînement ni changement du NER.
v1 reste figée ; v2 est une nouvelle construction issue de ses enseignements.

## Critères d'acceptation

Tous les critères bloquants suivants doivent passer. Les seuils ne sont pas
modifiés après observation de l'audit. Un échec donne NOT_READY_FOR_FINE_TUNING.

| Critère | Seuil fixé |
|---|---|
| Volume | 2 000 à 3 000 scénarios retenus |
| Schéma, provenance, spans, labels et aller-retour BIO | 100 % valides |
| Doublons exacts/normalisés internes | 0 |
| Distribution | au moins 200 mentions par label ; ORGANISATION entre 20 et 50 % des mentions |
| Négatifs | 20 à 35 % des scénarios ; au moins 100 structures de base distinctes ; maximum 4 variantes par base |
| Diversité négative | au moins 95 % de textes/squelettes uniques ; au plus 25 % des négatifs impliqués dans une paire proche |
| Hard negatives | au moins 150 négatifs avec un marqueur technique enregistré |
| Marqueurs techniques | présence agrégée dans au moins 15 % des positifs et des négatifs ; écart absolu des probabilités au plus 0,20 |
| Shortcut artificiel | 0 cue explicite d'absence d'entité ; pour chaque motif technique de support >= 30, écart absolu <= 0,20 ; aucun autre artefact majeur relevé en revue |
| Positifs | au moins 200 bases ; maximum 6 variantes par base ; aucun squelette exact > 1 % du corpus positif |
| Contextes | au moins 35 % et au plus 65 % african_context ; chacun des huit pays africains >= 50 scénarios |
| Splits | train 65–75 %, validation et test_internal 10–20 % chacun ; toutes catégories et tous labels présents dans chaque split ; groupes disjoints |
| Entités nouvelles | dans validation et test, au moins 60 % des mentions PERSONNE et ORGANISATION, 50 % AUTRE, absentes de TRAIN ; LIEU mesuré sans seuil, répertoire géographique fini |
| Fuite détectable | zéro paire inter-split et zéro paire historique exacte, normalisée, de squelette ou proche selon les méthodes ci-dessous |
| Langue | zéro raccord suspect connu non résolu ; tests de grammaire explicite réussis |
| Revue éditoriale | au moins 180 scénarios effectivement lus ; couverture catégorie × split × signe, chaque label et les deux contextes ; aucun défaut bloquant |
| Reproduction et intégrité | octets canoniques/BIO/splits identiques ; tous SHA historiques et v1 identiques avant/après ; tous tests anciens et nouveaux passent |

## Construction et séparation

240 bases positives prévues, six instanciations maximum ; 144 bases négatives,
quatre suites sémantiques différentes maximum. Les suites négatives doivent
apporter une action ou information, jamais uniquement un code différent.
Le volume effectif des structures sera exposé, sans assimiler variantes et
observations indépendantes. Pas de corpus externe téléchargé.

Précision de construction avant gel : les mêmes 48 suites contextuelles sont
également ajoutées aux positifs (indice de variante modulo quatre). Cela évite
une signature de suffixe exclusivement négative ; la répétition demeure mesurée
et signalée comme limite. La séparation prend aussi en compte les bases seules,
avant ajout de ces suites, pour ne pas diluer les proximités de structure.

Les articles/prépositions sont réalisés à partir de traits explicites avant
le calcul définitif des offsets. Aucun remplacement correctif après annotation.
Les suites négatives partagées sont déclarées dans la provenance ; leur seule
présence ne suffit pas à définir une paraphrase du scénario entier.

Union des variantes d'une base et des paires proches, puis affectation
déterministe des composantes à 70/15/15 avec équilibrage des catégories.
Seed 20260925. Pas de tri en fonction d'un score de modèle.

## Fuites et similarité

Audit exhaustif par paires sur textes normalisés et squelettes délexicalisés :
Unicode NFKC, casse, apostrophes/tirets, espaces ; remplacement des spans par
ENTITE indépendamment du label. Proche si SequenceMatcher sur tokens >= 0,90
ou Jaccard des trigrammes de tokens >= 0,75. La borne multiensemble permet
d'éviter les calculs SequenceMatcher qui ne peuvent atteindre 0,90.

Comparer aux 2 400 scénarios v1, 300 Benchmark v1, 200 Holdout v1 et 265
NER_DEV_V1, en lecture seule. Rechercher aussi les structures brutes de templates
v1/v2 normalisées après retrait de la syntaxe des slots. Les noms partagés ne
sont pas une fuite de scénario ; leurs taux sont néanmoins publiés.
Les paraphrases lexicalement proches sont détectables, les reformulations
sémantiques éloignées ne le sont pas : pas de garantie d'absence universelle
de paraphrases. Les corpus historiques servent seulement à cet audit, sans
annotation, entraînement, ni sélection de modèle.

Similarité moyenne des négatifs : Jaccard de trigrammes sur toutes leurs
paires, y compris les paires nulles. Publier également paires proches, bases,
squelettes et fréquence maximale des templates et marqueurs artificiels.

## Shortcuts

Motifs enregistrés : codes/références, versions, JSON, HTTP, JWT, UUID, SQL,
CSV, XML, YAML, API, UTF-8, CLI, acronymes techniques agrégés. Mesure par
scénario (présence, non nombre d'occurrences), avec dénominateurs explicites.
Rapporter aussi les 20 tokens hors spans les plus associés à chaque signe/label
(support >= 20), différence de probabilités conditionnelles. Ces corrélations
ne sont pas toutes artificielles : « roman » et AUTRE sont contextuellement
légitimes. Examiner particulièrement les cadres répétitifs et les marqueurs
absents d'une classe. Aucun équilibrage opportuniste après gel.

## Revue et gel

Échantillon déterministe de 180 minimum : au moins deux par catégorie × split
× signe, puis complément par label et contexte. Revue par le même assistant
qui construit le corpus : ni seconde personne ni double annotation indépendante.
Consigner les observations par ID, dont frontières, omissions et naturel.

Gel des sources, protocole, scripts de construction et données dans
DATA_FREEZE.json avant l'audit final. Les résultats d'audit, revue, tests et
rapport sont ensuite ajoutés au MANIFEST final. Après gel, aucun changement
de données pour faire passer l'audit ; correction ultérieure = v2.1 ou v3.
