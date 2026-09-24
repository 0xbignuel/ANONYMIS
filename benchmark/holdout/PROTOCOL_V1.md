# Anonymis Holdout v1 — protocole fixé avant inférence

## But et périmètre

Évaluer prospectivement le moteur REGEX v2 existant sur 200 textes nouveaux,
après construction et gel intégral du corpus. Modes prévus : REGEX et HYBRID.
Aucune modification du moteur, modèle NER, seuil, fusion, pseudonymisation,
labels, extension, données ou annotations du Benchmark v1. Pas d'expérience NER
à ce stade, pas de réglage en fonction des résultats du holdout.

## Construction et provenance

Tous les scénarios sont synthétiques et rédigés individuellement avec assistance
IA. Aucune collecte de données personnelles ni source externe. Noms privés et
coordonnées inventés, domaines d'exemple, secrets factices. Des lieux/services
réels fournissent le contexte. Les valeurs inventées peuvent coïncider avec des
valeurs existantes : elles ne doivent pas être utilisées comme contacts ou accès.

Répartition décidée avant inférence : identité 30, contacts 30, contexte africain
30, banque/Mobile Money 25, technique 25, prompts IA 20, hard negatives 40.
Combinaison de messages, dossiers, extraits multilignes, prompts, notes personnelles
et contextes publics. Certains noms/valeurs reviennent dans des scénarios distincts ;
les observations ne sont donc pas toutes statistiquement indépendantes.

Le rédacteur connaît les erreurs v1 et les règles v2. Le corpus contient des
formes déjà identifiées comme difficiles (par exemple BIC distant/minuscule,
configuration JSON), mais sans sélection d'après les prédictions du moteur.
Ce holdout est **prospectif et distinct**, pas une étude en aveugle par des
annotateurs indépendants. La répétition d'un suffixe synthétique dans des valeurs
techniques est une convention de fabrication, pas une caractéristique réelle.

## Annotation

Même ontologie que Benchmark v1, indépendamment des formats reconnus par le
moteur. Toutes les occurrences nommées et structurées cibles sont annotées.
PERSONNE inclut les particules, sans civilité ; BIC désigne le code même lorsqu'il
est écrit en minuscules ; les guillemets et libellés sont exclus des valeurs.
Une adresse informelle n'a pas de label ADRESSE : seuls ses lieux nommés sont
annotés LIEU. Marques/services Flooz et Mixx : ORGANISATION.

Les termes techniques génériques (HTTP, UUID, API_KEY, etc.), montants, ports,
dates générales et versions ne sont pas des entités cibles. AUTRE reste accepté
en sortie mais n'a aucun positif annoté : sa couverture positive ne sera pas mesurée.

Les marqueurs `[[LABEL|valeur]]` indiquent une donnée privée dans le scénario ;
`[[LABEL?|valeur]]` une entité non sensible. Données publiques et exemples
pédagogiques explicites : false. Données personnelles de simulation : true.
Les lieux associés au domicile/dossier personnel sont sensibles, la géographie
publique ne l'est pas. Les décisions sont éditoriales, sans double annotation.

La source `scenarios.txt` utilise `\n` pour les textes multilignes. Le compilateur
existant calcule tous les offsets sur le texte original Unicode Python, sans
normalisation. Début inclus, fin exclue. Validation stricte du schéma, des bornes,
de `text[start:end] == entity.text`, des chevauchements et des doublons.

## Contrôle de séparation et gel

Avant gel : vérifier les doublons textuels normalisés avec Benchmark v1,
`samples/test_cases.json` et les constantes textuelles des tests backend.
Comparer aussi les textes après remplacement des annotations par leurs labels
au Benchmark v1 (SequenceMatcher, seuil 0,85). Tout candidat au-dessus du seuil
bloque le gel pour examen éditorial, jamais pour optimisation d'un score.
L'audit lexical ne prouve pas l'absence de contamination sémantique ou de chaînes
reconstruites dynamiquement. Les noms géographiques publics communs sont permis.

Le manifeste est créé une seule fois, **avant** toute inférence sur ces textes.
Il enregistre le SHA-256 du JSONL, de sa source, du présent protocole, du runner,
les comptes, l'audit, les empreintes du moteur et des fichiers protégés, ainsi
que la référence NER issue de l'expérience v2. Le runner refuse un fichier
modifié et un dossier de sortie existant ; il journalise début et fin des runs.
L'horodatage est celui de la machine, pas une attestation par un tiers.

SHA-256 attendu de Benchmark v1, qui reste intact :
`1b06f9a757293e439a52b29d4f5e51a3efd2fae027c54dbf7b5e99be6e252dc1`.

## Analyse prévue

Task A : appariement exact (label, start, end), métriques micro globales, par
label et catégorie, TP/FP/FN, attribution des prédictions par source. Les
annotations sensitive=false sont aussi attendues. Mauvais label ou frontière :
FP + FN. Dénominateur nul : 0, comme dans le benchmark. Task B non évaluée.

Conserver les prédictions, erreurs, résumés et rapports sans corriger ensuite
le gold, modifier une règle ou choisir un seuil sur ces résultats. Comparer les
scores v2 du benchmark et du holdout descriptivement : les corpus ont des
compositions différentes, aucune différence ne prouve seule une régression
ou un gain causal. Aucune inférence v1 ou expérience NER seule n'est prévue.

Les modèles sont déjà locaux : téléchargement interdit, paramètres v2 conservés
(CPU, seuil 0,70, seed 0, un thread). Le runner vérifie les poids/révision NER
contre la référence v2 avant l'inférence hybride.

## Après exposition

Après cette première mesure, le holdout est connu. Il reste gelé pour des
comparaisons longitudinales mais ne doit plus être présenté comme totalement
inédit si ses erreurs guident une future expérience NER. Prévoir un nouveau
holdout aveugle, ou une évaluation par une personne indépendante, pour cette
expérience future. Les éventuels problèmes d'annotation feront l'objet d'errata
documentés dans une autre version, sans réécriture silencieuse de celle-ci.
