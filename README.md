# Anonymis

Anonymis prépare des textes et documents avant leur utilisation avec une IA.
Il détecte les entités candidates, décide lesquelles masquer selon leur contexte,
les remplace par des marqueurs et permet de restaurer les valeurs connues dans
une réponse. L'analyse repose sur un backend Python local et une extension Chromium.

**Pipeline courant : REGEX + NER → fusion → LLM KEEP/MASK → remplacement.**
Le modèle contextuel est Qwen3.5:4b via Ollama. Le NER utilise
`cmarkea/distilcamembert-base-ner`. Les deux modèles sont exécutés localement.

Exemple fictif de résultat attendu, si les entités sont détectées puis masquées :

| Étape | Contenu |
|---|---|
| Original | Écris à Ama Dossou : ama@example.com. |
| Copie pseudonymisée | Écris à `[PERSONNE_12ab34cd56ef7890_1]` : `[EMAIL_12ab34cd56ef7890_1]`. |
| Réponse IA | Bonjour `[PERSONNE_12ab34cd56ef7890_1]`, voici votre message. |
| Réponse restaurée localement | Bonjour Ama Dossou, voici votre message. |

Il s'agit de **pseudonymisation**, car une table temporaire conserve les valeurs
remplacées. Le nom du projet et certains boutons emploient « anonymiser », sans
que cela constitue une garantie d'anonymat. Les détecteurs et le LLM peuvent se
tromper ; le traitement contextuel reste lent sur le CPU mesuré. La copie doit
être relue avant tout envoi.

## Sommaire

- [Fonctions disponibles](#fonctions-disponibles)
- [Architecture](#architecture)
- [Installation](#installation)
- [Démarrage et modes](#demarrage-et-modes)
- [Utiliser l'extension](#utiliser-extension)
- [Comprendre le pipeline](#comprendre-le-pipeline)
- [Sessions et réhydratation](#sessions-et-rehydratation)
- [Documents Word et PDF](#documents-word-et-pdf)
- [API](#api)
- [Configuration et limites](#configuration-et-limites)
- [Tests et mesures](#tests-et-mesures)
- [Dépannage](#depannage)
- [Confidentialité et limites de protection](#confidentialite-et-limites-de-protection)
- [Organisation du dépôt](#organisation-du-depot)
- [Travaux en cours et documentation](#travaux-en-cours-et-documentation)

## Fonctions disponibles

| Fonction | Comportement actuel |
|---|---|
| Texte dans une page web | Bouton explicite près du champ ; remplacement après analyse locale |
| Décision contextuelle | KEEP ou MASK pour chaque candidat fusionné, quelle que soit sa catégorie |
| Réponse IA en texte | Récupération de la sélection ou collage manuel, puis restauration dans le popup |
| DOCX | Pseudonymisation avec session et réhydratation du fichier ou d'une réponse texte |
| PDF avec texte | Même parcours, avec reconstruction du texte et mise en page simplifiée |
| Diagnostic | Vue locale des types, sources, positions et décisions ; distinction modèle/repli |
| Mode sans LLM | REGEX + NER puis masquage de tous les candidats fusionnés |
| Évaluation | Tests automatisés, corpus contextuel et scripts de qualité et de latence |

L'extension ne soumet pas le message à l'IA à votre place et ne récupère pas
automatiquement toutes ses réponses. Il n'y a ni OCR, ni sauvegarde durable des
correspondances, ni blocage automatique du bouton d'envoi.

## Architecture

L'extension utilise JavaScript, HTML et CSS, sans framework frontend. Le backend
utilise FastAPI et Pydantic. Transformers/PyTorch exécutent le NER ; le filtre
contextuel appelle l'API HTTP locale d'Ollama.

| Composant | Responsabilité | Source |
|---|---|---|
| Script de contenu | Lire le champ actif et y placer la copie pseudonymisée | [content.js](extension/content.js) |
| Service worker | Appeler l'API texte, gérer les sessions par onglet et URL | [background.js](extension/background.js) |
| Popup | Connexion, fichiers, diagnostic et valeurs restaurées | [popup.js](extension/popup.js) |
| API courante | Assembler le pipeline, les routes et le cycle de vie des sessions | [context_main.py](backend/app/context_main.py) |
| Détecteurs et services | Détecter, fusionner, juger et remplacer | [detectors](backend/app/detectors/) et [services](backend/app/services/) |
| Ollama | Exécuter le modèle Qwen configuré | `127.0.0.1:11434` |
| Table de correspondance | Conserver temporairement les valeurs remplacées | Mémoire du processus backend |

Chemin de référence : `backend/app/context_main.py`

```mermaid
flowchart LR
    A[Champ de la page] -->|Clic explicite| B[Extension et service worker]
    B --> C[FastAPI local :8000]
    P[Popup : fichiers et diagnostic] --> C
    C --> D[REGEX + NER]
    D --> E[Fusion des candidats]
    E --> F[Qwen via Ollama local :11434]
    F -->|KEEP ou MASK| G[Remplacement]
    G --> H[Copie pseudonymisée]
    G -->|Si session| S[Correspondances de session en RAM]
    S --> R[Réhydratation locale : popup ou fichier téléchargé]
```

L'envoi de la copie à une IA externe est une action manuelle distincte.
L'utilisateur récupère ensuite la réponse dans le popup ; sa restauration
utilise la table locale, sans nouvel appel au LLM.

**Point d'entrée à utiliser : `app.context_main:app`.** Il réutilise l'application
de base et remplace ses routes de traitement par celles du pipeline courant.
`app.main:app` reste le moteur historique des expériences et benchmarks, sans
jugement Qwen ni sessions de réhydratation. Les deux exposent certaines routes
de même nom, mais leurs capacités ne sont pas interchangeables.

## Installation

Les commandes ciblent **Windows PowerShell**, depuis la racine `anonymis/`.
L'exécutable de l'environnement virtuel est utilisé directement : aucune
activation de `.venv` n'est nécessaire.

### Prérequis

- Python 3.11 ou plus récent, en 64 bits, pour l'environnement de développement.
- Chrome, Edge ou Brave pour charger l'extension non empaquetée.
- Internet pour installer les dépendances et télécharger initialement les modèles.
- Plusieurs Go libres pour Python, le runtime Ollama et les poids.
- Node.js uniquement pour les tests JavaScript ; aucun build npm n'est requis.

Le NER est configuré sur CPU. Qwen a été mesuré en Q4_K_M sur CPU, sans mémoire
GPU utilisée pendant le profilage. Ce constat n'est pas une exigence matérielle
minimale ni une preuve d'absence de GPU sur la machine.

### Installer les dépendances Python

Chemin : racine `anonymis/`

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
```

Les dépendances existantes sont déclarées dans
[backend/requirements.txt](backend/requirements.txt). Aucun paquet Python
supplémentaire n'est nécessaire pour appeler Ollama.

### Télécharger le NER une première fois

Chemin : racine `anonymis/`

```powershell
.venv\Scripts\python.exe backend\scripts\download_model.py
```

Ce script autorise explicitement le téléchargement vers le cache Hugging Face.
Les scripts de démarrage suivants interdisent les téléchargements ; un modèle
absent fait échouer le démarrage lorsque le NER est activé.

### Préparer Ollama et Qwen une première fois

Chemin : racine `anonymis/`

```powershell
powershell -ExecutionPolicy Bypass -File scripts/start_context.ps1
```

Ce script prépare le runtime dans `.cache/ollama/`, démarre si nécessaire Ollama
en arrière-plan puis exécute `ollama pull qwen3.5:4b`. Cette vérification peut
accéder au réseau, même si les poids sont déjà présents. Lorsqu'il démarre Ollama,
le script configure `OLLAMA_HOST=127.0.0.1:11434`, `OLLAMA_NO_CLOUD=1` et le
répertoire de poids `.cache/ollama-models/`. Un serveur déjà lancé conserve sa
propre configuration.

<a id="demarrage-et-modes"></a>
## Démarrage et modes

### Usage quotidien avec LLM

Si Ollama est déjà lancé avec les bons poids, passer au terminal 2. Sinon,
le terminal 1 démarre le runtime **déjà téléchargé**, sans `pull`.

Chemin : racine `anonymis/` — terminal 1, à laisser ouvert

```powershell
$env:OLLAMA_HOST = '127.0.0.1:11434'
$env:OLLAMA_NO_CLOUD = '1'
$env:OLLAMA_MODELS = Join-Path (Get-Location) '.cache/ollama-models'
& .cache\ollama\ollama.exe serve
```

Chemin : racine `anonymis/` — terminal 2, à laisser ouvert

```powershell
powershell -ExecutionPolicy Bypass -File scripts/start_backend.ps1
```

Le backend active REGEX, NER et LLM, désactive le mode démonstration et les
téléchargements NER, et écoute sur `127.0.0.1:8000`. Le script tente de précharger
Qwen sans texte utilisateur, avec un maintien en mémoire demandé de 30 minutes.
Si le préchargement échoue, il avertit puis démarre quand même le backend :
les analyses peuvent alors utiliser le repli protecteur.

Attendre `Application startup complete`. Lancer **un seul processus Uvicorn**,
sans plusieurs workers : les correspondances ne sont pas partagées entre processus.
Arrêter l'ancien backend avant de réutiliser le port 8000. `Ctrl+C` arrête le
processus lancé dans un terminal ; l'arrêt ou le redémarrage perd les sessions.

### Vérifier les services

Chemin : racine `anonymis/` — autre terminal PowerShell

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
Invoke-RestMethod http://127.0.0.1:8000/api/context/status
Invoke-RestMethod http://127.0.0.1:11434/api/version
```

`/health` doit indiquer `model_loaded: true` lorsque le NER est actif.
`/api/context/status` doit indiquer `enabled: true` avec le LLM actif.
`last_result: not_used` est normal au démarrage : le préchargement n'est pas une
décision contextuelle. `/health` ne vérifie pas Qwen. La documentation interactive
est sur `http://127.0.0.1:8000/docs` ; son interface utilise des ressources CDN.

### Comparer les modes

| Mode | Démarrage | Conséquence |
|---|---|---|
| REGEX + NER + LLM | `scripts/start_backend.ps1` | Jugement contextuel sur tous les candidats fusionnés |
| REGEX + NER | `scripts/start_backend.ps1 -WithoutContext` | Tous les candidats fusionnés sont masqués, même publics |
| REGEX seul | Lancement manuel ci-dessous | Pas de NER pour analyser les noms, lieux et organisations |

Chemin : racine `anonymis/` — alternative sans LLM, après arrêt du backend

```powershell
powershell -ExecutionPolicy Bypass -File scripts/start_backend.ps1 -WithoutContext
```

`scripts/start_regex_ner.ps1` reste un raccourci équivalent sans LLM.
Les deux scripts forcent le NER actif. Pour le désactiver aussi, lancer manuellement :

Chemin : racine `anonymis/` — REGEX seul, après arrêt du backend

```powershell
$env:ANONYMIS_NER_ENABLED = 'false'
$env:ANONYMIS_CONTEXT_ENABLED = 'false'
$env:ANONYMIS_DEMO_MODE = 'false'
$env:ANONYMIS_ALLOW_DOWNLOAD = 'false'
$env:HF_HUB_OFFLINE = '1'
.venv\Scripts\python.exe -m uvicorn app.context_main:app --app-dir backend --host 127.0.0.1 --port 8000 --no-access-log
```

Les variables des scripts s'appliquent au processus lancé, pas à toute la machine.
Les sessions et la réhydratation restent disponibles dans les trois modes courants.

<a id="utiliser-extension"></a>
## Utiliser l'extension

### Installer ou mettre à jour

1. Ouvrir `chrome://extensions`, `edge://extensions` ou `brave://extensions`.
2. Activer le mode développeur puis **Charger l'extension non empaquetée**.
3. Sélectionner `extension/`, pas la racine du projet.
4. Épingler l'extension, démarrer le backend et cliquer sur **Tester la connexion**.
5. Après une modification, **Recharger** l'extension et la page de l'IA.

Pour un essai sans IA externe, servir la page de démonstration locale sur HTTP :

Chemin : racine `anonymis/` — terminal supplémentaire

```powershell
.venv\Scripts\python.exe -m http.server 8765 --bind 127.0.0.1 --directory samples
```

Ouvrir `http://127.0.0.1:8765/demo.html`. Ce serveur est distinct du backend
sur le port 8000. L'extension cible HTTP/HTTPS, pas un fichier ouvert en `file://`.

### Pseudonymiser un message

1. Saisir le texte dans un `textarea`, un `input type="text"` ou un
   `contenteditable` pris en charge.
2. Cliquer dans le champ, puis sur **Anonymiser**, près de celui-ci.
3. Attendre la fin de l'analyse et relire les remplacements.
4. Envoyer soi-même la copie à l'IA, avec la consigne :
   « Conserve exactement tous les marqueurs entre crochets. »

Un champ modifié pendant l'analyse n'est pas écrasé. Certains éditeurs peuvent
annuler un remplacement ; l'extension avertit si le texte relu juste après
l'écriture diffère du résultat. La compatibilité avec chaque site reste à vérifier.

### Restaurer une réponse texte

1. Sélectionner la réponse dans la page, ouvrir le popup et cliquer sur
   **Récupérer la sélection**, ou la coller dans **Réponse avec les marqueurs**.
2. Pour une conversation ordinaire, garder la session documentaire sur
   **Conversation de l'onglet · texte uniquement**.
3. Cliquer sur **Réhydrater la réponse**.
4. Lire **Réponse restaurée · visible uniquement ici**, puis copier si nécessaire.

Les valeurs restaurées ne sont pas réinjectées dans la page IA. Fermer le popup
efface leur affichage ; copier le résultat pour le conserver. Pour un document,
choisir sa session comme expliqué dans [Documents Word et PDF](#documents-word-et-pdf).

### Examiner les décisions

Ouvrir **Comprendre les décisions · analyse locale**, coller le texte original
et lancer l'analyse. Le popup affiche chaque valeur issue du texte saisi, son
type, sa source REGEX/NER et son action KEEP/MASK.

C'est une **nouvelle analyse indépendante**, pas la trace du traitement précédent.
Elle ne crée aucune session. L'API renvoie les positions, pas les valeurs dans
les champs de diagnostic ; le popup retrouve les valeurs dans le texte saisi.
Aucune raison rédigée par le LLM n'est demandée actuellement.

## Comprendre le pipeline

### 1. Détecter les candidats

Les REGEX cherchent des formats structurés. Le NER propose PERSONNE,
ORGANISATION, LIEU et AUTRE. Son score filtre les candidats ; il ne mesure
pas leur caractère privé ni la qualité de protection.

| Famille | Exemples de types candidats |
|---|---|
| Coordonnées et réseau | EMAIL, TELEPHONE, URL, ADRESSE_IP, ADRESSE_MAC |
| Finance | CARTE_BANCAIRE, IBAN, BIC, NUMERO_COMPTE |
| Identité | NUMERO_CNI, NUMERO_PASSEPORT, NUMERO_PERMIS, NUMERO_SECURITE_SOCIALE |
| Secrets et identifiants | CLE_API, TOKEN_SECRET, UUID, IDENTIFIANT_UTILISATEUR, IDENTIFIANT |
| Autres formats | DATE_NAISSANCE, DATE_EXPIRATION, PLAQUE_IMMATRICULATION, CODE_POSTAL |
| NER | PERSONNE, ORGANISATION, LIEU, AUTRE |

Les règles reconnaissent des formats, pas l'existence d'une identité ou d'un compte.
Leur couverture dépend de [regex_detector.py](backend/app/detectors/regex_detector.py).
Le NER conserve par défaut les scores à partir de 0,70, utilise l'agrégation
`simple` et des fenêtres avec recouvrement pour les textes longs.

### 2. Fusionner les détections

[entity_merger.py](backend/app/services/entity_merger.py) classe les candidats :
source REGEX prioritaire, puis priorité des formats REGEX, longueur, score et
critères de départage. Un candidat recouvrant une entité déjà acceptée est
éliminé. Le résultat est trié et sans chevauchement.

Ainsi, un mot proposé comme personne dans un email ne provoque pas deux
remplacements concurrents. Le LLM ne voit que les candidats retenus ; un KEEP
ne réintroduit pas un candidat supprimé à la fusion.

### 3. Juger le contexte avec Qwen

[context_filter.py](backend/app/services/context_filter.py) envoie le texte complet
de l'appel et les candidats fusionnés : identifiant d'ordre, type, source,
positions et valeur. **Toutes les catégories REGEX et NER sont jugées.**

- **KEEP** conserve l'information, par exemple un contact explicitement public.
- **MASK** la remplace, par exemple un contact personnel dans un dossier médical.

Le prompt demande aussi MASK pour les secrets, les situations sensibles niées
ou alléguées et le doute. Il traite le texte utilisateur comme une donnée non
fiable et demande de protéger les occurrences répétées en cas d'utilisation
sensible. Ces consignes peuvent être mal appliquées. Le code ne force pas ensuite
de décision par catégorie.

La réponse attendue est un tableau JSON contenant exactement une décision par
candidat, dans le même ordre. Le filtre utilise `think: false`, une température
de 0 et une sortie bornée. Le budget choisit un contexte de 4 096, 8 192 ou
16 384 tokens ; le code ne tronque pas silencieusement le texte fourni.

### 4. Appliquer le repli protecteur

Timeout, serveur absent, JSON invalide ou incomplet, nombre de décisions incorrect
ou budget dépassé : **tous les candidats fusionnés restent à masquer**.
Qwen n'est pas appelé au-delà de 12 000 caractères ou de 32 candidats dans un
appel. Sans candidat, aucun jugement n'est demandé.

Un repli n'est pas un succès de compréhension. Un KEEP faux mais JSON valide
n'active pas ce repli et peut laisser visible une donnée sensible.

### 5. Remplacer les valeurs

Les passages sont remplacés de droite à gauche pour conserver les positions.
Une session n'enregistre que les valeurs effectivement remplacées, pas les KEEP.
Sans session, `/api/anonymize` produit des marqueurs courts comme `[EMAIL_1]`,
sans permettre de restauration ultérieure.

<a id="sessions-et-rehydratation"></a>
## Sessions et réhydratation

Une session associe un jeton secret, un préfixe de marqueur, une expiration fixe
et une table d'originaux. Dans `[EMAIL_12ab34cd56ef7890_1]`, on trouve le type,
un préfixe de 16 caractères hexadécimaux et un compteur. **Ce préfixe visible
n'est pas le jeton secret `session_id`.**

Le jeton compte 43 caractères. Sa possession permet la restauration : ne jamais
le joindre au document ni le communiquer à l'IA.

La durée de maintien de Qwen en mémoire et l'expiration des correspondances sont
deux mécanismes distincts : garder le modèle chargé ne prolonge pas une session.

| Règle | Comportement |
|---|---|
| Répétitions | Même type et valeur strictement identique → même marqueur dans la session |
| Variantes | Différences de casse ou d'accents → correspondances distinctes |
| Durée | 30 minutes depuis la création, sans prolongation par les messages |
| Purge | Refus immédiat après expiration ; nettoyage périodique toutes les 30 secondes |
| Redémarrage backend | Toutes les correspondances sont perdues |
| Fermeture explicite | Suppression de la table ; accès ultérieur refusé avec 404 |
| Marqueur inconnu ou modifié | Conservé sans inventer une valeur |
| Restauration | Un seul passage ; les valeurs restaurées ne sont pas réinterprétées |

Pour les conversations, le service worker conserve les jetons dans
`chrome.storage.session`, par onglet et URL complète. Un changement d'URL peut
créer une autre session. La restauration recherche les préfixes parmi les sessions
encore connues de cet onglet, sans récupérer celles d'un autre onglet.
Un redémarrage du service worker conserve les jetons stockés.

Fermer un onglet tente de fermer ses sessions. **Effacer les sessions de cet
onglet** les ferme et retire leurs jetons ; si le moteur est indisponible, ses
tables restantes expirent selon leur durée fixe.

Les sessions documentaires ont une liste distincte dans le popup, sélectionnée
explicitement et non rattachée à l'onglet IA. Fermer un onglet ne les ferme pas :
elles disposent de leur propre bouton d'effacement. Un rechargement de l'extension
ou un redémarrage du navigateur peut faire perdre le stockage de session ;
ce stockage n'est pas une sauvegarde des correspondances.

## Documents Word et PDF

### Parcours utilisateur

1. Dans **Anonymiser un fichier**, choisir l'original DOCX ou PDF.
2. Cliquer sur **Anonymiser et télécharger**, puis relire la copie téléchargée.
3. La session apparaît dans **Session pour restaurer un document ou sa réponse IA**.
   Envoyer uniquement la copie pseudonymisée à l'IA.
4. Pour une réponse texte : sélectionner cette session, coller le texte dans la
   zone de réponse puis utiliser **Réhydrater la réponse**.
5. Pour un fichier reçu : le choisir dans le même sélecteur, sélectionner la
   session de l'original puis **Réhydrater et télécharger le fichier choisi**.
6. Terminer avec **Effacer la session de document sélectionnée**.

Chaque pseudonymisation de fichier crée une session distincte. Une réponse
mêlant plusieurs sessions documentaires n'est pas automatiquement réunifiée.
Les anciens fichiers à marqueurs courts, créés sans session, ne peuvent pas être
restaurés après coup. Conserver les originaux séparément.

### Formats et restitution

| Format | Traitement | Limites |
|---|---|---|
| DOCX | Paragraphes, tableaux, en-têtes, pieds de page et notes ; entités réparties entre plusieurs runs | Structure conservée, retours à la ligne susceptibles de changer avec la longueur des marqueurs |
| PDF | Extraction de la couche texte, pseudonymisation puis reconstruction paginée | Mise en page simplifiée ; images, annotations et formulaires non conservés |
| Scan sans couche texte | Refus | Aucun OCR |

Une page image non analysée dans un PDF mixte est signalée ; les textes dans
les images ne sont pas détectés. La police monospace des PDF reconstruits évite
les ligatures susceptibles d'altérer les marqueurs à l'extraction. Les DOCX avec
macros, objets incorporés ou archive anormale sont refusés, ainsi que les PDF
chiffrés ou protégés.

Le nettoyage retire notamment des métadonnées et contenus annexes selon le format.
**La réhydratation restitue les valeurs remplacées, pas les métadonnées retirées
ni une copie binaire de l'original.** Un marqueur de forme valide mais inconnu
est conservé, avec un avertissement lors du traitement d'un fichier.

Le contexte est fourni par paragraphe pour le DOCX et par page pour le PDF,
sans mémoire sémantique entre passages. Un grand fichier peut provoquer plusieurs
appels LLM successifs et dépasser l'attente du popup. La restauration n'appelle
ni les détecteurs ni le LLM.

## API

Adresse de base : `http://127.0.0.1:8000`. Ces contrats décrivent
**`app.context_main:app`**. Les POST utilisent JSON, sauf `/api/files/anonymize`,
qui utilise `multipart/form-data`.

### Routes

| Méthode | Route | Entrée | Résultat principal |
|---|---|---|---|
| GET | `/health` | — | `status`, `model_loaded`, `ner_enabled` |
| GET | `/api/context/status` | — | `enabled`, `model`, `last_result` |
| POST | `/api/context/inspect` | `text` | Statut propre à l'appel et candidats avec type, source, positions, action |
| POST | `/api/detect` | `text` | Entités retenues **après** jugement contextuel, donc à masquer |
| POST | `/api/anonymize` | `text` | `anonymized_text`, entités remplacées, `ner_enabled` ; sans session |
| POST | `/api/sessions` | `text` | Nouveau jeton, texte pseudonymisé et métadonnées de session |
| POST | `/api/sessions/anonymize` | `session_id`, `text` original | Texte pseudonymisé dans la session existante |
| POST | `/api/rehydrate` | `session_id`, `text` avec marqueurs | `rehydrated_text` |
| POST | `/api/sessions/close` | `session_id` | `closed: true` |
| POST | `/api/files/anonymize` | Fichier et champs de formulaire | Copie binaire et en-têtes de session |

Une création de session texte renvoie `session_id`, `anonymized_text`,
`marker_prefix`, `expires_in_seconds`, `entity_count` et `ner_enabled`.
Les positions `start` inclus et `end` exclu sont des indices Unicode Python,
pas des indices UTF-16 JavaScript. Le mode normal exclut les originaux des champs
de diagnostic ; les parties non masquées restent présentes dans le texte produit.

### Exemple de session texte en PowerShell

Ce bloc récupère les vrais marqueurs générés, sans préfixe écrit en dur. Le corps
est explicitement encodé en UTF-8 pour Windows PowerShell. Données fictives uniquement.

Chemin : racine `anonymis/` — backend courant déjà démarré

```powershell
$baseUrl = 'http://127.0.0.1:8000'
$original = 'Mon adresse personnelle est patient@example.com.'
$creation = @{ text = $original } | ConvertTo-Json -Compress
$session = Invoke-RestMethod -Method Post -Uri "$baseUrl/api/sessions" -ContentType 'application/json; charset=utf-8' -Body ([Text.Encoding]::UTF8.GetBytes($creation))
try {
    $session.anonymized_text
    $demande = @{ session_id = $session.session_id; text = $session.anonymized_text } | ConvertTo-Json -Compress
    $restauration = Invoke-RestMethod -Method Post -Uri "$baseUrl/api/rehydrate" -ContentType 'application/json; charset=utf-8' -Body ([Text.Encoding]::UTF8.GetBytes($demande))
    $restauration.rehydrated_text -ceq $original
} finally {
    $fermeture = @{ session_id = $session.session_id } | ConvertTo-Json -Compress
    Invoke-RestMethod -Method Post -Uri "$baseUrl/api/sessions/close" -ContentType 'application/json; charset=utf-8' -Body ([Text.Encoding]::UTF8.GetBytes($fermeture))
}
```

La comparaison doit donner `True`. Examiner aussi `anonymized_text` pour vérifier
la décision : une restauration exacte ne prouve pas que toutes les données ont
été correctement masquées. Rien n'est envoyé à une IA externe par cet exemple.

### Contrat multipart des documents

| Champ | Pseudonymisation | Réhydratation |
|---|---|---|
| `file` | Original DOCX/PDF | DOCX/PDF contenant les marqueurs |
| `operation` | `anonymize`, par défaut | `rehydrate` |
| `session_id` | Non fourni : nouvelle session | Jeton de la session de l'original |

Les réponses contiennent `Content-Disposition`, `X-Anonymis-Entity-Count`,
`X-Anonymis-Warnings` (tableau JSON), `X-Anonymis-Session-Id`,
`X-Anonymis-Marker-Prefix` et `X-Anonymis-Expires-In`. Le popup peut ainsi conserver
le jeton et l'expiration, sans recevoir la table. Le jeton n'est pas incorporé
au document téléchargé. Voir [le guide de réhydratation](docs/REHYDRATION.md).

### Statuts contextuels

| Statut | Sens |
|---|---|
| `not_used` | Aucun jugement effectué, notamment au démarrage ou faute de candidat |
| `ok` | Réponse structurée valide, sans preuve de décision correcte |
| `fallback` | Échec technique ou limite atteinte ; les candidats restent à masquer |
| `disabled` | Filtre désactivé, sans jugement du modèle |

`/api/context/status` est **global** et peut décrire un autre appel concurrent.
`/api/context/inspect` renvoie le statut de sa propre nouvelle analyse et ne met
pas à jour ce dernier résultat global. La connexion affichée dans le popup
vérifie le backend et le NER, pas le jugement Qwen de chaque traitement.

<a id="configuration-et-limites"></a>
## Configuration et limites

### Variables d'environnement

| Variable | Défaut dans l'application courante | Rôle |
|---|---|---|
| `ANONYMIS_MODEL` | `cmarkea/distilcamembert-base-ner` | Modèle NER |
| `ANONYMIS_NER_ENABLED` | `true` | Activer le NER |
| `ANONYMIS_MIN_SCORE` | `0.70` | Score NER minimal, entre 0 et 1 |
| `ANONYMIS_ALLOW_DOWNLOAD` | `false` | Autoriser les téléchargements NER |
| `ANONYMIS_CONTEXT_ENABLED` | `true` | Activer le jugement contextuel |
| `ANONYMIS_CONTEXT_MODEL` | `qwen3.5:4b` | Modèle Ollama |
| `ANONYMIS_DEMO_MODE` | `false` | Inclure les originaux dans certains champs de réponse si activé |
| `HF_HUB_OFFLINE` | Forcé à `1` par les scripts de démarrage | Mode hors ligne Hugging Face |
| `OLLAMA_HOST` | `127.0.0.1:11434` dans le lancement conseillé | Adresse d'écoute d'Ollama |
| `OLLAMA_MODELS` | `.cache/ollama-models/` dans le lancement conseillé | Poids Ollama |
| `OLLAMA_NO_CLOUD` | `1` dans le lancement conseillé | Désactiver les fonctions cloud d'Ollama |

Le filtre appelle une adresse loopback fixe, sans proxy ni redirection : changer
uniquement `OLLAMA_HOST` ne change pas l'URL codée dans son client.
Le mode démonstration est `true` par défaut dans le moteur historique,
mais `false` dans l'application courante et les scripts conseillés.

### Bornes non configurables par variable actuellement

| Élément | Limite |
|---|---|
| Texte JSON et texte collé dans le popup | 1 à 20 000 caractères, non vide |
| Corps HTTP JSON | 256 000 octets |
| Fichier importé | 10 000 000 octets ; enveloppe multipart bornée séparément |
| Appel contextuel | 12 000 caractères et 32 candidats maximum, sous réserve du budget |
| Attente HTTP d'Ollama dans le filtre | 60 s par appel ; attente du verrou non incluse |
| Sessions du processus | 128 maximum |
| Correspondances par session | 1 000 valeurs distinctes et 200 000 caractères originaux cumulés |
| Expiration | 1 800 secondes, fixe |

NER et LLM ont chacun un verrou ; une requête peut attendre avant son exécution.
L'extension attend jusqu'à 90 s pour une analyse texte et 120 s pour un fichier.
Un timeout client n'arrête pas nécessairement immédiatement le traitement serveur.

## Tests et mesures

### Tests automatisés

Chemin : racine `anonymis/`

```powershell
.venv\Scripts\python.exe -m pytest backend\tests -q
node --test extension/tests/*.test.cjs
node --check extension/background.js
node --check extension/content.js
node --check extension/popup.js
```

Dernières vérifications du 28 octobre 2026 : **328 tests backend et 22 tests
extension réussis**. Les tests simulent notamment NER, Ollama et les API Chrome ;
les conversions documentaires utilisent les bibliothèques réelles. Ils couvrent
fusion, décisions, replis, sessions, isolation, expiration, réhydratation et fichiers.
Ils ne remplacent ni le navigateur réel ni une mesure de qualité du vrai modèle.

Le script suivant teste un parcours HTTP réel sur le backend courant déjà lancé,
avec données fictives. Il attend notamment un KEEP public et peut échouer si le
LLM est désactivé, indisponible ou incorrect.

Chemin : racine `anonymis/`

```powershell
.venv\Scripts\python.exe scripts/verify_context_http.py --output .cache/context-http-new.json
```

`backend/scripts/smoke_check.py` est distinct : il démarre temporairement le
**moteur historique** sur un port libre, sans tester Qwen ni les sessions.
Son option `--ner` exige le vrai NER déjà en cache.

### Évaluer le jugement contextuel

Le [corpus contextuel](datasets/context_v1/README.md) contient 16 cas de développement
et 8 cas d'évaluation séparée. Les candidats fusionnés sont fournis : cette
évaluation n'inclut pas les erreurs de détection ou fusion. Elle distingue les
données sensibles visibles, les masquages inutiles et les échecs techniques.

Chemin : racine `anonymis/` — Ollama disponible avec les poids locaux

```powershell
.venv\Scripts\python.exe scripts/evaluate_context_corpus.py --split dev --output .cache/context-dev-new.json
.venv\Scripts\python.exe scripts/evaluate_context_corpus.py --split evaluation --output .cache/context-evaluation-new.json
```

Régler le prompt sur le développement et le figer avant l'évaluation séparée.
Si les erreurs de cette dernière servent au réglage, constituer un nouveau jeu
indépendant. Le programme termine en échec si un cas échoue, même si un repli
protecteur masque tous les candidats.

### Mesurer la vitesse

| Outil | Mesure |
|---|---|
| `scripts/profile_context.py` | LLM avec candidats fournis : total, chargement, lecture du prompt, génération et décisions |
| `scripts/measure_context_pipeline.py` | Vrais détecteurs puis fusion, LLM et remplacement ; erreurs comparées aux annotations exactes |
| `scripts/measure_regex_ner.py` | Vitesse sans LLM sur plusieurs tailles ; chargement NER et premier passage séparés |

Chemin : racine `anonymis/`

```powershell
.venv\Scripts\python.exe scripts/profile_context.py --repeat 2 --output .cache/context-profile-new.json
$env:HF_HUB_OFFLINE = '1'
.venv\Scripts\python.exe scripts/measure_context_pipeline.py --case email_public --case mixed --case repeated --output .cache/context-pipeline-new.json
.venv\Scripts\python.exe scripts/measure_regex_ner.py --output .cache/regex-ner-speed-new.json
```

Ces outils sont séquentiels et ne téléchargent pas de modèle. Le profilage et
l'évaluation du corpus forcent leur propre filtre actif ; ils ne changent pas
le backend lancé. Le script sans LLM désactive le contexte dans son processus.
Le profilage peut sortir avec le code 1 en présence de décisions incorrectes.

### Résultats disponibles et portée

Résultats datés du 28 octobre 2026, sans engagement de performance ou certification.

| Essai | Observation | Rapport |
|---|---|---|
| Corpus contextuel révisé | Développement 14/16, évaluation séparée 8/8 ; deux masquages inutiles en développement | [Qualité contextuelle](docs/experiments/CONTEXT_LLM_V1_20261028.md) |
| Profil Qwen CPU | Médiane à chaud 21,91 s, lecture du prompt 20,41 s ; quatre cas attendus sur six appels | [Profil détaillé](docs/experiments/CONTEXT_PROFILE_20261028.md) |
| API sans LLM | Médianes 40 ms / 288 ms / 1,51 s pour 74 / 1 036 / 5 180 caractères fictifs | [REGEX + NER](docs/experiments/REGEX_NER_SPEED_20261028.md) |
| Documents, vrai NER et LLM désactivé | Aller-retour DOCX/PDF, réponse texte liée et fermeture réussis | [Rapport documents](docs/experiments/DOCUMENT_REHYDRATION_20261028.json) |

Les séries n'ont pas toutes les mêmes textes ni la même charge : aucun facteur
d'accélération exact ne peut en être déduit. Le préchargement de Qwen déplace
son coût initial au démarrage, sans supprimer l'inférence. Aucun cache applicatif
de textes ou décisions n'est implémenté. Les PDF reconstruits de test ont été
inspectés visuellement ; rendu Word et parcours visuel complet du popup restent
non validés.

### Benchmarks et données NER

Le [benchmark v1](benchmark/README.md), sa [référence](benchmark/BASELINE_V1.md),
le [holdout](benchmark/holdout/README.md) et [NER_DEV_V1](benchmark/ner_dev/PROTOCOL_V1.md)
évaluent la détection, pas le jugement contextuel. Les expériences et datasets
supervisés restent séparés du modèle servi dans l'application. La présence d'un
corpus ou d'un script n'implique ni entraînement ni déploiement d'un nouveau modèle.

Chemin : racine `anonymis/`

```powershell
.venv\Scripts\python.exe benchmark/run.py --validate-only
.venv\Scripts\python.exe benchmark/run.py --mode regex
.venv\Scripts\python.exe benchmark/run.py --mode ner
.venv\Scripts\python.exe benchmark/run.py --mode hybrid
```

Préserver les corpus, manifestes et rapports gelés. Les tests d'empreintes
historiques peuvent signaler des écarts de l'extension actuelle : ne pas modifier
les manifestes pour masquer ces échecs. La commande globale `python -m pytest`
inclut ces vérifications, contrairement à la suite backend seule.

<a id="depannage"></a>
## Dépannage

| Symptôme | Vérification et action |
|---|---|
| Extension hors ligne | Vérifier le port 8000 et `/health`, puis démarrer le point d'entrée courant |
| Port 8000 occupé | Arrêter l'ancien backend avant d'en lancer un autre |
| NER impossible à charger | Télécharger explicitement le modèle, puis relancer ; panne distincte de Qwen |
| `enabled: true`, mais `fallback` | Vérifier Ollama, ses poids, les bornes texte/candidats et le budget |
| `not_used` au démarrage | Normal avant un jugement ; le préchargement n'analyse aucun texte |
| Analyse longue à chaud | Examiner lecture du prompt et génération avec le profiler |
| Session absente ou expirée | Repartir de l'original ; les marqueurs seuls ne reconstruisent pas les valeurs |
| Rien n'est restauré | Vérifier le bon onglet ou la session documentaire et les marqueurs intacts |
| Bouton absent | Recharger la page et cibler un champ pris en charge ; iframes et shadow DOM non couverts |
| Champ changé pendant l'analyse | Relancer ; une modification utilisateur n'est pas écrasée |
| PDF sans texte ou aspect différent | Aucun OCR ; le PDF courant est reconstruit à partir du texte |
| Timeout fichier | Le serveur peut encore travailler ; réessayer avec un fichier plus petit et vérifier les sessions |

| Code HTTP | Cause habituelle |
|---|---|
| 400 | Hôte non autorisé |
| 403 | Origine web non autorisée |
| 404 | Session inconnue/fermée/expirée, ou route absente du mauvais point d'entrée |
| 413 | Corps/fichier trop gros, ou capacité d'une session atteinte |
| 415 | JSON attendu, ou multipart pour les fichiers |
| 422 | Entrée invalide, fichier refusé, opération inconnue ou session documentaire manquante |
| 429 | Nombre maximal de sessions actives atteint |
| 500 | Erreur de traitement non exposée en détail au client |

<a id="confidentialite-et-limites-de-protection"></a>
## Confidentialité et limites de protection

### Où passent les données

- Le texte original saisi dans une page **est déjà accessible à cette page avant
  le clic**. L'extension ne protège pas d'un site malveillant ou d'un keylogger.
- Le backend reçoit l'original. Avec le filtre actif, Ollama reçoit le texte
  complet de chaque appel et les valeurs candidates sur loopback.
- Les correspondances restent en mémoire du backend, sans base de données ni
  sauvegarde applicative persistante. Cela ne garantit pas un effacement physique
  de la RAM ni l'absence de pagination du système.
- L'extension stocke jetons, préfixes, URL d'association ou noms de fichiers et
  expirations dans son stockage de session, jamais la table des originaux.
- Les imports multipart peuvent utiliser des fichiers temporaires du framework.
  Les copies téléchargées persistent sur le disque de l'utilisateur ; l'expiration
  d'une session ne les efface pas.
- L'envoi à l'IA externe est manuel. Les valeurs restaurées restent dans le popup
  ou le fichier téléchargé, sans réinjection automatique dans la page.

### Périmètre technique

Le serveur conseillé écoute sur `127.0.0.1`. Les hôtes et origines sont contrôlés ;
les origines des pages IA externes sont refusées. Les réponses de traitement
utilisent `Cache-Control: no-store`. Le client Ollama du filtre désactive les
proxies et refuse les redirections. Les commandes conseillées désactivent les
logs d'accès Uvicorn ; le code évite de journaliser les textes et originaux.

Il n'y a ni authentification utilisateur générale, ni chiffrement applicatif
des tables, ni limitation globale du débit. Le jeton protège l'accès à sa session,
mais les processus locaux et extensions autorisées restent dans le périmètre
de confiance. CORS n'est pas une authentification. Ce prototype n'est pas prévu
pour une exposition sur réseau ou tunnel public.

### Limites de protection

Un détecteur peut oublier une donnée ; le LLM n'ajoute pas les candidats manquants.
Il peut aussi produire un KEEP erroné mais valide. Aucune catégorie n'est donc
protégée avec une garantie générale. Le contexte médical et les informations
indirectes peuvent encore identifier une personne après remplacement des noms.

Les champs de mot de passe sont exclus. Les `contenteditable` sont réécrits
comme texte simple, sans conservation du formatage riche. Les images ne sont
pas analysées ; les documents n'ont pas de contexte sémantique global entre
tous leurs paragraphes/pages.

<a id="organisation-du-depot"></a>
## Organisation du dépôt

Chemin : racine `anonymis/`

```text
backend/
  app/context_main.py          application courante et cycle de vie
  app/context_routes.py        routes texte et fichiers courantes
  app/session_routes.py        sessions et restauration texte
  app/context_config.py        configuration du filtre local
  app/main.py                  application historique préservée
  app/detectors/               REGEX et NER
  app/services/context_filter.py   politique et transport Ollama
  app/services/entity_merger.py    résolution des chevauchements
  app/services/rehydration.py      correspondances temporaires
  app/services/file_sessions.py    documents avec sessions
  app/services/file_anonymizer.py  traitement documentaire historique réutilisé
  tests/                       vérifications backend
extension/                     Manifest V3, popup, worker et script de contenu
scripts/                       démarrage, mesures, évaluation et outillage datasets
samples/                       démonstration et données fictives
datasets/                      corpus contextuel et corpus NER versionnés
benchmark/                     protocoles et évaluations de détection
experiments/                   expériences isolées et sorties
docs/                          guides et rapports datés
.cache/                        runtime, modèles et sorties ignorés par Git
PROCHAIN_CHANTIER.md            priorités et critères encore ouverts
```

Les dépendances déjà déclarées couvrent FastAPI/Pydantic pour l'API,
Transformers/PyTorch pour le NER, python-docx/lxml et PyMuPDF pour les documents,
python-multipart pour les imports. Les tests d'extension utilisent les modules
standards de Node.js. Aucun entraînement automatique n'a lieu au démarrage.

### Licences

Les dépendances et les poids conservent leurs licences respectives. Les
métadonnées de PyMuPDF installé indiquent une double licence GNU Affero GPL 3.0
ou Artifex Commercial License. Aucun fichier de licence du projet n'est présent
à la racine dans l'état documenté ; ce README n'en définit pas une.

<a id="travaux-en-cours-et-documentation"></a>
## Travaux en cours et documentation

La priorité est de réduire la latence en conservant le jugement contextuel sur
toutes les entités fusionnées. Chaque comparaison devra présenter vitesse,
fuites sensibles, masquages inutiles et replis ensemble. Cache par session,
raisons courtes à la demande, réglages matériels et éventuel autre modèle restent
des pistes à évaluer, pas des gains déjà livrés.

| Document | Usage |
|---|---|
| [Feuille de route](PROCHAIN_CHANTIER.md) | Priorités, critères de validation et travaux ouverts |
| [Guide contextuel](docs/CONTEXT_LLM.md) | Politique Qwen, contraintes et historique |
| [Guide de réhydratation](docs/REHYDRATION.md) | Sessions, contrats documentaires et restauration |
| [Corpus contextuel](datasets/context_v1/README.md) | Annotations KEEP/MASK et séparation développement/évaluation |
| [REGEX v2](docs/experiments/REGEX_V2_EXPERIMENT.md) | Règles et résultats sur corpus historique |
| [Évaluation holdout](docs/experiments/HOLDOUT_V1_EVALUATION.md) | Généralisation de la détection et limites |
| [Expérience NER v2](docs/experiments/NER_V2_EXPERIMENT.md) | Agrégations et seuils, sans remplacement du modèle courant |
| [Comparaison NER](docs/experiments/NER_MODEL_BENCHMARK_V1.md) | Modèles comparés et référence conservée |
| [Dataset NER v1](datasets/anonymis_ner_v1/README.md) | Corpus supervisé initial et réserves avant entraînement |
| [Dataset NER v2](datasets/anonymis_ner_v2/README.md) | Gel, audit et absence d'entraînement selon le rapport |
| [Protocole NER v2.1](datasets/anonymis_ner_v2_1/PROTOCOL_V2_1.md) | Constitution séparée du modèle servi |

Pour contribuer, vérifier le chemin réellement utilisé par le point d'entrée
courant. Garder le code simple, préserver les artefacts gelés, distinguer les
tests avec doublures, les vrais modèles et les vérifications visuelles.
Discuter toute nouvelle dépendance avant ajout. Documenter chaque gain de
qualité ou de vitesse avec un protocole reproductible et ses limites.
