# Provenance

Corpus entièrement synthétique rédigé par l'assistant pour cette tâche, avec
assemblage déterministe local et aucune donnée utilisateur collectée.

- `raw/positive.txt` : 240 nouvelles bases, 12 catégories, six instanciations.
- `raw/negative.txt` : 144 nouvelles bases, 12 catégories, quatre suites.
- `raw/negative_tails.json` : 48 suites contextuelles rédigées, utilisées aussi
  dans les positifs pour ne pas créer une signature négative. Le nom de fichier
  indique leur origine de conception, pas leur affectation exclusive.
- `raw/lexicon_extensions.json` : têtes/traits d'organisations et noms de marque
  inventés, titres fictifs composés et articles des pays.
- `raw/lexicon.json` : reprend explicitement les prénoms, patronymes et listes
  géographiques v1 en lecture seule, avec les extensions nouvelles. Reproduction
  via `scripts/prepare_ner_v2_lexicon.py`, écriture exclusive, jamais vers v1.

Les marques combinées et personnes composées sont fictives ; une coïncidence
avec un nom existant demeure possible. Les lieux sont réels et hérités du
répertoire v1 : pas de revendication de validation géographique nouvelle.
Les modèles, réseaux sociaux, courriels et corpus distants ne sont pas utilisés.

Le champ source reste `synthetic_template` pour compatibilité avec le schéma
strict v1. `template_id`, `variant` et `slot_values` permettent de remonter au
texte source. Les suites dépendent de catégorie et variant modulo quatre.
Les métadonnées african_context/other_context et pays décrivent une intention
éditoriale, jamais l'origine réelle d'une personne ni la représentativité
statistique d'une population. Tous les pays ne sont pas nommés dans chaque texte.

Les copies de lexiques ne sont pas une collecte indépendante : l'audit v1/v2
publie les surfaces communes. Les phrases v1 ne sont ni corrigées ni reprises.
Les autres corpus historiques sont consultés uniquement pour l'audit de fuite.
Pas de licence externe nouvelle ; les droits de redistribution du projet restent
à déterminer par son propriétaire, sans attribution inventée d'une licence.
