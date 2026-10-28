# Prochain chantier — Anonymis

Cette feuille de route prépare la prochaine session de travail. Les améliorations
ci-dessous sont à réaliser ; elles ne décrivent pas des fonctions déjà livrées.

## Objectif

Fiabiliser les décisions contextuelles, rendre l'extension plus simple à utiliser
et réduire la latence sans dégrader la protection des données.

## Architecture de référence

**Mode de test temporaire antérieur du 28 octobre : REGEX + NER → fusion →
remplacement, sans LLM.** Démarrage : `scripts/start_regex_ner.ps1`.
Toutes les entités fusionnées sont masquées ; plus de distinction contextuelle
public/privé. Sessions et réhydratation restent disponibles. Le filtre et
l'architecture cible ci-dessous sont préservés pour reprise ultérieure.
Voir le [rapport de vitesse](docs/experiments/REGEX_NER_SPEED_20261028.md).

**État courant après réactivation demandée :** REGEX + NER → fusion → LLM
KEEP/MASK sur tous les candidats → remplacement. Démarrage :
`scripts/start_backend.ps1`. Le profilage `scripts/profile_context.py` sépare
chargement, lecture du prompt et génération sur des exemples fictifs.
Les sessions texte et documentaires restent disponibles. Les résultats sans
LLM ci-dessus constituent une comparaison historique, pas la configuration active.

**Détection REGEX + NER → fusion et résolution des chevauchements → décision
LLM KEEP/MASK pour toutes les entités fusionnées → remplacement.**

- Le LLM juge toutes les catégories, quelle que soit leur source REGEX ou NER.
- KEEP laisse l'entité visible ; MASK la remplace par un marqueur.
- En cas d'échec technique du LLM, les candidats fusionnés restent à masquer.
- La réhydratation restaure uniquement les valeurs effectivement remplacées,
  grâce à une correspondance locale propre à la session.
- Le texte restauré reste dans l'extension ; il n'est pas réinjecté dans la page IA.

Le point d'entrée courant est `backend/app/context_main.py`.
Le parcours documentaire dispose désormais de sessions et d'une réhydratation
DOCX/PDF, ainsi que des réponses texte liées au document. Voir
[le guide](docs/REHYDRATION.md#documents-docx-et-pdf) pour les limites de format,
les sessions temporaires et les vérifications (328 tests backend, 22 extension).
Consulter aussi [README.md](README.md), [le guide contextuel](docs/CONTEXT_LLM.md)
et [le guide de réhydratation](docs/REHYDRATION.md).

## 1. Priorité : évaluer et fiabiliser le LLM

- [ ] Constituer un corpus de développement annoté avec les décisions attendues
  pour chaque entité : KEEP ou MASK.
- [ ] Couvrir personnes, organisations, lieux, coordonnées, identifiants et secrets.
- [ ] Comparer des valeurs de même format dans des contextes différents : email
  public de service client contre email personnel d'un patient, par exemple.
- [ ] Inclure les noms togolais, contextes médicaux, négations, citations,
  occurrences répétées, pronoms et tentatives d'injection.
- [ ] Mesurer séparément les données sensibles laissées visibles et les
  masquages inutiles, avec des résultats par catégorie.
- [ ] Distinguer erreurs de détection, de fusion et de décision contextuelle.
- [ ] Prévoir une évaluation séparée des exemples utilisés pour régler le prompt.

**Validation :** protocole reproductible, résultats par cas et rapport explicite
des échecs. Ne pas présenter les quelques exemples actuels comme une validation
générale de confidentialité. Préserver les corpus et manifestes historiques gelés.

## 2. Rendre les décisions compréhensibles

- [ ] Ajouter une vue locale des entités : type, source REGEX/NER et action KEEP/MASK.
- [ ] Prévoir un mode diagnostic avec une raison courte, sans imposer ce coût
  supplémentaire à chaque analyse normale.
- [ ] Distinguer décision du modèle, filtre désactivé et repli technique.
- [ ] Ne pas enregistrer les textes ou les valeurs originales dans les logs.

**Validation :** comprendre une erreur de traitement sans confondre réponse JSON
valide, repli protecteur et décision correcte. Les informations sensibles de
diagnostic restent locales et ne sont pas exposées au script de la page IA.

## 3. Simplifier l'expérience de l'extension

- [ ] Afficher la session active et sa durée de validité restante.
- [ ] Clarifier les étapes : pseudonymiser, relire et envoyer, puis réhydrater.
- [ ] Donner un retour clair pendant l'analyse, sans progression fictive.
- [ ] Expliquer simplement l'expiration, la perte de session après redémarrage
  du moteur et la marche à suivre pour recommencer.
- [ ] Clarifier les actions de nouvelle session et d'effacement.
- [ ] Vérifier le comportement après changement d'URL ou de conversation.

**Validation :** un utilisateur peut accomplir le parcours complet sans connaître
les routes API ni manipuler un identifiant de session. Les conversations et les
onglets ne mélangent pas leurs correspondances.

## 4. Mesurer puis réduire la latence

- [ ] Mesurer séparément REGEX, NER, fusion, appel Qwen et remplacement.
- [ ] Distinguer chargement initial et appels avec modèle déjà chargé.
- [ ] Tester plusieurs tailles de texte, nombres d'entités et requêtes concurrentes.
- [ ] Examiner le temps d'attente lié aux verrous et le temps d'inférence réel.
- [ ] Comparer les réglages, puis éventuellement un modèle plus léger, avec le
  même corpus de qualité et le même protocole de mesure.
- [ ] Conserver l'architecture où le LLM juge toutes les entités fusionnées.

**Validation :** comparaison avant/après reproductible, avec latences et erreurs
contextuelles présentées ensemble. Ne pas annoncer de gain garanti avant mesure.

## 5. Éviter les analyses identiques répétées

- [ ] Évaluer l'intérêt d'un cache temporaire, borné et isolé par session.
- [ ] Réutiliser une décision uniquement si le texte complet, le modèle et la
  configuration de décision sont identiques.
- [ ] Réévaluer une même valeur lorsqu'elle apparaît dans un contexte différent.
- [ ] Invalider le cache à l'expiration ou à la fermeture de session, et lors
  d'un changement du modèle ou de la politique du prompt.
- [ ] Ne pas ajouter de stockage persistant des textes.

**Validation :** gain mesuré sur les répétitions, sans réutilisation de décision
entre contextes ou sessions différents. Cette optimisation reste à justifier.

## 6. Faciliter la récupération de la réponse IA

- [ ] Réduire les manipulations entre sélection, récupération et réhydratation.
- [ ] Garder le collage manuel comme solution de secours.
- [ ] Signaler les marqueurs inconnus ou modifiés sans inventer leurs valeurs.
- [ ] Conserver la restauration dans la fenêtre de l'extension.
- [ ] Vérifier le parcours dans un navigateur réel, avec plusieurs réponses et
  plusieurs entités, sans prétendre couvrir tous les éditeurs des sites IA.

**Validation :** réponse réhydratée exactement pour les marqueurs connus, sans
permutation des coordonnées, remplacement récursif ni fuite vers la page IA.

## Démarrage de la prochaine session

### Premier lot engagé le 28 octobre 2026

- Corpus initial : `datasets/context_v1/`, 16 cas de développement et 8
  d'évaluation séparée ; annotations à relire, couverture encore limitée.
- Évaluateur : `scripts/evaluate_context_corpus.py`, rapports par entité et
  catégorie, fuites et masquages inutiles séparés des échecs techniques.
- Vue locale : section « Comprendre les décisions » du popup, avec type,
  source, action et distinction modèle/repli/filtre désactivé.
- Résultat contextuel propre à chaque appel, sans diagnostic sensible global.
- Vérifications : 318 tests backend et 14 tests extension réussis ; syntaxe JS
  valide. Ces tests ne valident pas le jugement du vrai modèle.
- Ollama non joignable lors de ce lot : référence réelle de qualité et de
  latence encore à établir. Vérification visuelle du popup encore à effectuer.
- Restent notamment : motifs courts optionnels, évaluation de détection/fusion,
  chronométrage détaillé, UX des sessions et récupération de réponse.

Les cases ci-dessus restent volontairement ouvertes tant que leurs critères
complets de validation ne sont pas satisfaits.

### Évaluation réelle réalisée le 28 octobre 2026

- Ollama 0.40.11 et Qwen local redémarrés avec les poids existants ; backend
  courant disponible sur `127.0.0.1:8000`, NER et filtre contextuel actifs.
- Une clarification du prompt : développement passé de 11/16 à 14/16,
  sans fuite observée ; deux masquages inutiles restent explicites.
- Prompt figé avant l'évaluation séparée : 8/8 cas, dix entités, sans fuite,
  masquage inutile ni repli observé sur ce petit jeu synthétique.
- Première mesure réelle par étape sur trois passages : appel contextuel
  médian 24,86 s ; aucun gain de vitesse revendiqué. Mesures longues,
  concurrence et séparation verrou/inférence encore nécessaires.
- Parcours HTTP réel vérifié : KEEP public, deux emails privés masqués,
  réhydratation exacte, marqueur inconnu conservé, fermeture et refus de
  session fermée. L'origine de la page IA est refusée pour l'inspection.
- 320 tests backend et 19 tests extension passent. Texte modifié pendant
  l'inspection : affichage du résultat refusé et nouvelle analyse demandée.
- Pilotage de Brave non fiable pendant cette session ; validation visuelle
  du popup toujours à faire. Les tests HTTP et avec doublures ne la remplacent pas.
- [Rapport et limites](docs/experiments/CONTEXT_LLM_V1_20261028.md), avec
  résultats par cas et catégories archivés dans le dossier associé.

1. Relire cette feuille de route et vérifier l'état réel du code et du moteur.
2. Commencer par le corpus annoté et la vue locale des décisions.
3. Établir une référence de qualité et de latence avant toute nouvelle optimisation.
4. Traiter ensuite l'expérience de l'extension à partir des difficultés observées.

Rester sur du code simple, compréhensible et maintenable. Ne pas ajouter de
bibliothèque tierce sans accord préalable. Les résultats de tests, les essais
avec le vrai LLM et les vérifications visuelles doivent être distingués.
