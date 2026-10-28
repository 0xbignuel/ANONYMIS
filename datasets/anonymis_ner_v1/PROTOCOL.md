# Protocole de construction et d'acceptation v1

Objectif : environ 2 000 à 3 000 scénarios contrôlables, sans entraîner de modèle.
Plan éditorial : plusieurs centaines de structures, six variantes maximum par
structure ; environ un cinquième de négatifs. ORGANISATION reçoit une couverture
riche sans duplications de phrases destinées à gonfler artificiellement son support.
Pas d'équilibrage a posteriori fondé sur un score NER. Seed : 20260925.

Les contrôles précèdent le verdict ; aucune correction de données après audit final
pour changer ce verdict. Une correction du validateur ou de l'outillage doit être
explicitée et ne peut pas réécrire silencieusement les exemples. Un défaut de
données découvert après audit devient une limite et une action pour v2.

Construction : assembler structures et pools, calculer spans, rejeter les doublons
exacts/normalisés éventuels avec journal des IDs rejetés. Pas d'exclusion choisie
à partir de scores. Pas d'élimination silencieuse des ressemblances historiques.
Générer le BIO puis construire les groupes avant le split.

Similarités : normalisation NFKC/casse/espaces/apostrophes et tirets ; comparaison
de textes ET squelettes remplaçant toute entité par le même marqueur. Signal de
proximité si ratio SequenceMatcher sur tokens >= 0,90 OU Jaccard des trigrammes
de tokens >= 0,75. Les égalités normalisées et de squelettes sont aussi contrôlées.
Le filtre préalable par multiensemble de tokens utilise une borne supérieure
mathématique du ratio, pas une recherche approximative. Ces contrôles lexicaux
ne prouvent pas l'absence de paraphrases sémantiques.

Regrouper les variantes de template, les textes proches et les squelettes proches
en composantes connexes. Split déterministe par composantes, objectif 70/15/15,
avec répartition par catégories. Aucun groupe n'est découpé. Les entités fictives
sont attribuées par index, indépendamment des scores, afin de multiplier les noms
non vus ; leurs chevauchements entre splits sont mesurés après affectation. Les
lieux publics et marques communes peuvent se retrouver dans plusieurs splits.

Critères explicites avant génération :
- 2 000–3 000 exemples ; >=300 structures originales, <=6 variantes/structure ;
- zéro annotation/BIO invalide, IDs et textes normalisés uniques ;
- chaque label >=100 mentions et >=4 % des mentions ; PERSONNE <=50 %,
  ORGANISATION >=20 % ; négatifs entre 15 et 35 % ;
- chaque split contient les quatre labels, les négatifs et les deux contextes ;
- aucune paire exacte, normalisée ou proche détectée entre splits ; aucune paire
  exacte/normalisée/proche ni squelette égal/proche avec les corpus historiques ;
- composante maximale <=10 % du corpus, splits dans 65–75/10–20/10–20 % ;
- fréquence d'un nom PERSONNE/ORGANISATION/AUTRE <=20, d'un LIEU <=100 ;
- >=50 % des mentions PERSONNE/ORG/AUTRE de validation et test ont une surface
  absente du TRAIN ; mesurer également les noms LIEU réservés sans imposer ce taux ;
- provenance, reproduction, hashes et revue éditoriale stratifiée documentés.

Les variantes proches intragroupe sont permises et quantifiées, pas présentées
comme des observations indépendantes. Si un critère échoue : NOT_READY_FOR_FINE_TUNING,
avec explication et corrections proposées pour v2. Même READY_FOR_FINE_TUNING ne
déclenche aucun entraînement et ne transforme pas test_internal en holdout aveugle.
