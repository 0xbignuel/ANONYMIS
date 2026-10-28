# Filtre contextuel local

Modèle retenu : **Qwen3.5-4B**, distribution Ollama `qwen3.5:4b`.
Il s'agit d'un candidat à évaluer, pas d'un modèle certifié pour la confidentialité.
Les poids distribués occupent environ 4 Go, auxquels s'ajoutent le moteur et la
mémoire d'exécution. Aucun nouveau paquet Python n'est nécessaire.

## Démarrage sous Windows

Le LLM a été réactivé après les essais sans filtre du 28 octobre pour travailler
sur la latence contextuelle. `scripts/start_backend.ps1` démarre le backend avec
le contexte actif, sans téléchargement, si Ollama et les poids sont déjà disponibles.
`scripts/start_regex_ner.ps1` reste le mode de comparaison sans LLM.

Voir les [mesures sans LLM](experiments/REGEX_NER_SPEED_20261028.md).

Pour profiler le LLM seul, sur trois cas de développement fictifs avec candidats
fusionnés fournis, sans faire intervenir la qualité du NER :

Chemin : racine `anonymis/`, Ollama disponible localement.

```powershell
.venv/Scripts/python.exe scripts/profile_context.py --repeat 2 --output .cache/context-profile-new.json
```

Le rapport est sauvegardé après chaque appel : durée totale côté client,
chargement, lecture du prompt, génération et comptes de tokens renvoyés par
Ollama, décisions attendues/obtenues et empreintes du corpus et du prompt.
Il ne contient ni textes ni valeurs originales. Aucun cache applicatif ajouté.
La sortie reste en échec si une décision est incorrecte ou en repli.
Les appels sont séquentiels ; ce profil ne mesure pas la concurrence ou le NER.
Le [profil du moteur réactivé](experiments/CONTEXT_PROFILE_20261028.md) identifie
la lecture du prompt comme coût principal sur les cas courts mesurés.

Chemin : racine `anonymis/`

```powershell
powershell -ExecutionPolicy Bypass -File scripts/start_context.ps1
$env:ANONYMIS_CONTEXT_ENABLED = 'true'
$env:ANONYMIS_NER_ENABLED = 'true'
$env:ANONYMIS_DEMO_MODE = 'false'
$env:ANONYMIS_ALLOW_DOWNLOAD = 'false'
$env:HF_HUB_OFFLINE = '1'
.venv/Scripts/python.exe -m uvicorn app.context_main:app --app-dir backend --host 127.0.0.1 --port 8000 --no-access-log
```

Le premier lancement télécharge Ollama puis le modèle. Les fichiers sont dans
`.cache/`, ignoré par Git. Le serveur écoute sur loopback et le script désactive
les fonctions cloud. L'inférence utilise exclusivement `127.0.0.1:11434`, sans proxy.
Le NER doit également être disponible selon les instructions du backend.
Le nouveau point d'entrée est `app.context_main:app`. `app.main:app` reste
le moteur historique, préservé avec ses empreintes de benchmark.
Le point d'entrée contextuel désactive le mode démonstration par défaut :
pas de texte original ni de valeurs sensibles dans les champs de diagnostic.

`GET /api/context/status` expose le modèle configuré et le résultat du dernier
appel : `not_used`, `ok`, `fallback` ou `disabled`. Ce résultat global est un
diagnostic, pas un statut attribuable à une requête concurrente particulière.
`ok` signifie réponse structurellement valide, pas décision correcte.

## Politique

Le pipeline courant est **REGEX + NER → fusion et résolution des chevauchements
→ décision LLM KEEP/MASK → remplacement**. La même fonction est utilisée par
`/api/detect`, `/api/anonymize`, `/api/files/anonymize`, `/api/sessions` et
`/api/sessions/anonymize`. La réhydratation ne relance pas le LLM.

Qwen reçoit le texte complet et tous les candidats fusionnés : type, source
REGEX/NER, positions et valeur. Il renvoie un tableau JSON contenant exactement
une action `KEEP` ou `MASK` par candidat, dans le même ordre. Aucun candidat
n'est ajouté. `KEEP` retire le candidat des remplacements ; `MASK` le conserve.
Une entité éliminée lors de la fusion n'est jamais réintroduite après un KEEP.

Toutes les catégories sont soumises au jugement contextuel : personnes,
organisations, lieux, emails, téléphones, identifiants, secrets, etc. Aucune
catégorie n'est automatiquement exclue ou forcée par une règle de code.
La politique du prompt demande KEEP pour les informations explicitement publiques
ou non sensibles et les faux positifs, MASK pour la vie privée, les données
sensibles, les secrets et le doute. Elle demande aussi de tenir compte des
pronoms, des négations et des occurrences répétées. Les données utilisateur
sont séparées des instructions, mais la résistance aux injections reste à évaluer.

La décision de chaque candidat appartient au LLM : le code n'ajoute pas ensuite
de filtre limité aux personnes, ni de règle rétablissant les entités REGEX.
Les correspondances de session sont créées uniquement pour les entités MASK.

Timeout (60 s), serveur absent, JSON invalide, génération tronquée, action inconnue
ou nombre de décisions incorrect : tous les candidats fusionnés restent masqués.
Au-delà de 12 000 caractères ou 32 entités fusionnées, aucun appel LLM n'est effectué.
Sans entité, le statut est `not_used` ; un email REGEX seul appelle bien Qwen.
Pas de troncature du contexte, pas de logs du texte, pas de cache des prompts.

Pour désactiver le filtre : `ANONYMIS_CONTEXT_ENABLED=false`.
Pour comparer un autre modèle local téléchargé : `ANONYMIS_CONTEXT_MODEL`.

## Limites et validation

### Premier lot du prochain chantier

Le [corpus contextuel initial](../datasets/context_v1/README.md) fournit 16 cas
de développement et 8 cas d'évaluation séparée. L'évaluateur distingue les
fuites, les masquages inutiles et les échecs techniques, avec décisions par
entité et durées par cas. Il évalue des candidats fournis, pas la détection
ni la fusion. Les annotations et la représentativité restent à améliorer.

Dans le popup, ouvrir « Comprendre les décisions · analyse locale » et coller
un texte original. Cette analyse indépendante affiche chaque valeur, son type,
sa source et son action. Elle ne crée pas de correspondance de session et ne
réinjecte rien dans la page. Fermer le popup efface cet affichage.
Cette analyse relance le modèle : ce n'est pas la trace d'un traitement précédent.

`POST /api/context/inspect` accepte le même texte que les routes normales et
renvoie uniquement positions, types, sources, actions et statut propre à l'appel.
Les valeurs sont reconstruites dans le popup à partir du texte saisi.
`ok`, `fallback`, `disabled` et `not_used` distinguent décision du modèle,
repli, filtre désactivé et absence de candidat. Aucun motif généré par le LLM
n'est demandé ; le mode de raisons courtes reste à réaliser.

La mécanique est testée avec doublures. La validation visuelle du nouveau
popup reste à effectuer. L'évaluation réelle du 28 octobre est détaillée dans
le [rapport contextuel](experiments/CONTEXT_LLM_V1_20261028.md) : développement
14/16 après clarification du prompt, évaluation séparée 8/8, deux masquages
inutiles de développement non résolus. Le parcours HTTP réel et les premières
mesures par étape ont été exécutés, sans constituer une validation générale.
Les anciens chiffres de validation ci-dessous concernent les essais précédents.

Le modèle ne détecte pas les entités manquées par REGEX et NER. Les pronoms et
identifiants indirects peuvent encore permettre une réidentification : remplacer
un nom constitue une pseudonymisation, sans garantie d'anonymat.
Les documents sont traités par les passages fournis par le moteur de fichiers ;
aucune mémoire entre paragraphes ou requêtes n'est ajoutée.
Le texte non fiable peut tenter une injection ; le prompt ne garantit pas
à lui seul la résistance. Un modèle peut produire un faux `KEEP` valide.

Avant usage réel, mesurer sur un corpus français annoté les fuites sensibles,
les masquages inutiles, les injections et la latence. Inclure des noms togolais,
les négations, les citations, les pronoms et les répétitions.
Les tests automatisés avec doublures vérifient la mécanique et le repli,
pas la qualité du modèle réel.

Essai du vrai modèle sur douze exemples fictifs avec des candidats fournis,
sans dépendre de la qualité de détection NER. Ils couvrent personnes, emails,
organisations, lieux, téléphone privé et clé API avec tentative d'injection.
Ce script évalue la décision contextuelle, pas le pipeline de détection complet.

Chemin : racine `anonymis/`

```powershell
.venv/Scripts/python.exe scripts/evaluate_context.py
```

Le rapport est écrit dans `.cache/context-evaluation-fused.json`. Un repli protecteur
ne compte pas comme une réussite de compréhension. Le NER est à vérifier
séparément, puis avec le parcours API complet.

## Vérification du pipeline corrigé

- 314 tests backend et 14 tests extension réussis. Les tests couvrent les actions
  KEEP/MASK sur toutes les catégories, les candidats REGEX seuls, la suppression
  des chevauchements avant le LLM, les fichiers et les correspondances de session.
- La suite backend + benchmark compte 465 réussites et cinq échecs d'empreintes
  liés aux modifications antérieures de l'extension. Les manifestes historiques
  et les fichiers du moteur historique n'ont pas été modifiés pour les contourner.
- Douze décisions réelles sur des exemples fictifs : 11 attendues, sans repli.
  Le cas de fonction publique reste masqué à tort. Les cas REGEX et les exemples
  d'organisation et de lieu donnent les décisions attendues. Rapport local :
  `.cache/context-evaluation-fused.json`. Le script retourne un code d'échec
  tant qu'un résultat diffère de l'attendu ; ce résultat n'est pas dissimulé.
- Les appels de cet essai ont pris environ 14 à 22 secondes sur CPU, pendant
  d'autres vérifications locales : ce n'est pas un benchmark contrôlé de latence.
- Après redémarrage, deux parcours HTTP avec le vrai modèle ont conservé un
  email public et masqué un email privé, avec réhydratation exacte et fermeture
  des sessions. Temps ponctuels : 17,86 et 18,45 secondes, sans repli.

Le changement corrige l'architecture ; il ne résout pas à lui seul les erreurs
de jugement ou la lenteur de Qwen. Les prochaines évaluations doivent porter
sur toutes les catégories et sur des passages contenant plusieurs candidats.

## Mesures historiques — ancienne architecture limitée aux personnes

Les mesures et nombres de tests ci-dessous précèdent la correction du pipeline.
Ils ne décrivent pas les performances de la décision sur toutes les entités.

Les premières optimisations conservaient Qwen3.5:4b et le texte complet. Les
consignes avaient été raccourcies et la sortie structurée était un tableau de raisons,
dans l'ordre des candidats. Toute réponse invalide ou de longueur incorrecte
conserve le masquage initial. Les occurrences sensibles répétées restent protégées.

Le contexte réservé est de 4 096, 8 192 ou 16 384 tokens selon un budget
conservateur incluant le texte, les consignes, le schéma et la sortie.
La génération est bornée à `64 + 16 × nombre de candidats` tokens, au lieu de
2 048. Le modèle reste chargé pendant 30 minutes après un appel. Aucun cache
applicatif de textes ou de décisions n'est ajouté.

Mesures locales sur les six exemples fictifs : six décisions attendues, sans
repli ; premier appel avec chargement à 18,47 s, puis 9,31 à 11,71 s. Le NER
seul a pris environ 0,05 s sur une phrase courte. Les temps dépendent de la
charge de la machine ; ces exemples ne constituent pas un benchmark de qualité.
Les 240 tests backend passent, dont les contrôles du budget sans troncature
et du repli sur sorties manquantes, excédentaires ou invalides.

Qwen reste exécuté sur CPU : ces changements ne rendent pas son inférence
instantanée. Les essais de 4 et 8 threads n'ont pas montré de gain net ; le
réglage par défaut est conservé.

API redémarrée avec cette version : la phrase de fonction publique prend
8,60 s contre 17,10 s avant modification (mesures ponctuelles, pas une moyenne).
La phrase médicale prend 9,61 s et masque le nom ; l'email seul prend 0,039 s
sans appel LLM. Le statut contextuel après ces appels est `ok`.

Sources : [modèle](https://huggingface.co/Qwen/Qwen3.5-4B),
[distribution](https://ollama.com/library/qwen3.5:4b),
[API structurée](https://docs.ollama.com/api/chat).

### Première vérification locale du 27 octobre 2026 (historique)

- Ollama 0.40.11, Qwen3.5-4B quantifié, exécution sur CPU, machine de 16 Go.
- Six exemples fictifs : six décisions attendues, sans repli ; 18,87 à 22,09 s
  par appel. Rapport détaillé : `.cache/context-evaluation.json`.
- Deux parcours réels NER + LLM + API réussis : fonction publique conservée,
  affirmation médicale pseudonymisée ; champs originaux absents en mode normal.
- Tests : 229 tests backend réussis. Suite complète : 380 réussites et cinq
  échecs de vérification historique dus au dossier `extension/` déjà absent.
- Ces essais ne constituent pas une évaluation représentative de confidentialité.
