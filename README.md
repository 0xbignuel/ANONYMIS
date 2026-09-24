# Anonymis

MVP d'anonymisation locale : une extension Chrome/Edge remplace les informations
détectées dans un champ, après un clic explicite. Aucun formulaire n'est envoyé.
Sans cloud d'analyse, base de données, entraînement ou stockage des textes.

## Structure

```text
backend/app/         API FastAPI, regex, NER, fusion et remplacement
backend/tests/       tests indépendants du téléchargement du modèle
extension/           extension Manifest V3 sans framework
samples/             phrases fictives et page de démonstration
benchmark/           test set synthétique figé et évaluation REGEX / NER / hybride
```

## Installation — Windows PowerShell

Prérequis : Python 3.11+ 64 bits, Chrome ou Edge, Internet pour l'installation
et le téléchargement initial du modèle. Plusieurs centaines de Mo de disque
sont nécessaires pour PyTorch, le modèle et leurs dépendances. Le CPU suffit.
Node.js est facultatif, utilisé uniquement pour vérifier le JavaScript.

### État vérifié dans ce workspace

- Python 3.14.6 : 263 tests Python réussis (217 backend et 46 benchmark), sans télécharger le modèle.
- Extension : 6 tests Node réussis ; syntaxe des trois scripts et manifest vérifiés.
- Véritable serveur Uvicorn : `/health` et anonymisation HTTP vérifiés en mode regex.
- Dépendances principales installées dans `.venv` ; `pip check` réussi.
- SentencePiece et Protobuf installés après autorisation ; modèle NER téléchargé
  et comparaison locale exécutée avec `HF_HUB_OFFLINE=1`, seuil 0,70.
  Voir le [bilan de comparaison](docs/comparaison-ner.md) : plusieurs données
  restent visibles malgré le NER.
- Le parcours regex de l'extension a été testé par l'utilisateur ; le parcours
  navigateur avec NER reste à essayer.

Pour tester le NER dans l'extension, arrêter le backend existant, définir
`$env:ANONYMIS_NER_ENABLED = "true"` dans le terminal puis suivre la commande
de démarrage hors ligne ci-dessous.

Depuis le dossier `anonymis/` :

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements.txt
```

Si PowerShell refuse l'activation, utiliser directement
`.venv\Scripts\python.exe` à la place de `python` dans les commandes suivantes.
Cela évite de changer la politique d'exécution.

### Premier démarrage : télécharger le modèle

Le téléchargement est explicite. Aucun texte utilisateur n'est transmis pour cela.
Les fichiers du modèle sont conservés dans le cache Hugging Face du compte Windows.

Téléchargement seul, sans laisser un serveur ouvert :

```powershell
python backend\scripts\download_model.py
```

Ou téléchargement au premier démarrage de l'API :

```powershell
$env:ANONYMIS_ALLOW_DOWNLOAD = "true"
$env:HF_HUB_DISABLE_TELEMETRY = "1"
python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000 --no-access-log
```

Attendre `Application startup complete`. Le téléchargement peut prendre plusieurs
minutes. Arrêter ensuite avec Ctrl+C. Les exécutions suivantes utilisent uniquement
le cache local ; aucun accès distant n'est nécessaire pour l'analyse :

```powershell
$env:ANONYMIS_ALLOW_DOWNLOAD = "false"
$env:HF_HUB_OFFLINE = "1"
python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000 --no-access-log
```

Pour télécharger ultérieurement un autre modèle, remettre `HF_HUB_OFFLINE` à `0`
et `ANONYMIS_ALLOW_DOWNLOAD` à `true`. Le modèle choisi doit fournir un tokenizer
rapide, des poids safetensors et des catégories compatibles avec le détecteur.

### Démarrage sans modèle, pour vérifier les regex

```powershell
$env:ANONYMIS_NER_ENABLED = "false"
python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000 --no-access-log
```

Dans ce mode, les noms, organisations et lieux ne sont pas reconnus par NER.
Pour réactiver : `$env:ANONYMIS_NER_ENABLED = "true"`, puis redémarrer.
Si l'installation de PyTorch est bloquée, le parcours regex/tests fonctionne avec :

```powershell
python -m pip install fastapi uvicorn pydantic pytest
python -m pytest backend\tests -v
```

### Configuration

| Variable | Défaut | Rôle |
|---|---|---|
| `ANONYMIS_MODEL` | `cmarkea/distilcamembert-base-ner` | modèle NER |
| `ANONYMIS_MIN_SCORE` | `0.70` | confiance minimale entre 0 et 1 |
| `ANONYMIS_NER_ENABLED` | `true` | activer le NER |
| `ANONYMIS_ALLOW_DOWNLOAD` | `false` | autoriser le téléchargement initial |
| `ANONYMIS_DEMO_MODE` | `true` | renvoyer `original_text` et `value` |

En dehors d'une démonstration, définir `ANONYMIS_DEMO_MODE=false` pour retirer
les valeurs originales des réponses. Le moteur ne conserve jamais la table de
correspondance entre deux requêtes. Des portions non détectées peuvent néanmoins
rester dans `anonymized_text`.

## Installer l'extension

1. Ouvrir `chrome://extensions` ou `edge://extensions`.
2. Activer le **Mode développeur**.
3. Choisir **Charger l'extension non empaquetée** et sélectionner `extension/`.
4. Épingler Anonymis puis ouvrir son popup et cliquer **Tester la connexion**.
5. Recharger les pages déjà ouvertes après l'installation ou une modification.

### Anonymiser un fichier depuis l'extension

1. Démarrer le backend local.
2. Ouvrir le popup Anonymis depuis la barre d'extensions.
3. Dans **Anonymiser un fichier**, choisir ou déposer un `.docx` ou `.pdf`.
4. Cliquer sur **Anonymiser et télécharger**.
5. Ouvrir la copie `_anonymise.docx` ou `_anonymise.pdf`, la relire puis la
   sélectionner sur le site destinataire.

Le navigateur ne remplace jamais silencieusement le fichier choisi dans un
formulaire : il télécharge une nouvelle copie que l'utilisateur doit contrôler.
Le fichier est envoyé uniquement à `127.0.0.1`, traité en mémoire et n'est pas
conservé par le backend. La taille maximale est de 10 Mo.

L'extension autorise seulement l'API `http://127.0.0.1:8000/*` pour les appels
réseau. Son script de contenu fonctionne sur les pages HTTP/HTTPS pour couvrir
les formulaires web. Aucun accès à `chrome.storage`, aux cookies ou à l'historique.
Le service worker effectue l'appel local ; la page n'a pas à contourner CORS.
Chrome peut demander une autorisation d'accès au réseau local : l'autoriser pour
le moteur local si cette demande apparaît.

## Démonstration complète

1. Démarrer l'API avec NER activé et le modèle disponible.
2. Dans un second terminal, servir la page de démonstration :

```powershell
python -m http.server 8080 --bind 127.0.0.1 --directory samples
```

3. Ouvrir `http://127.0.0.1:8080/demo.html`.
4. Cliquer dans le textarea et saisir cette phrase synthétique :

```text
Bonjour, je suis Emmanuel Ahiabor. Mon numéro est +228 92 34 56 78 et mon email est emmanuel@example.com.
```

5. Cliquer sur **Anonymiser**. L'email et le téléphone deviennent `[EMAIL_1]` et
`[TELEPHONE_1]`. Le nom devient `[PERSONNE_1]` si le modèle le reconnaît au seuil
choisi ; la détection NER est probabiliste. Le nombre de remplacements s'affiche.
6. Tester également le champ texte et l'éditeur contenteditable. Le champ mot
de passe est ignoré. Vérifier que les compteurs `input` et `change` augmentent.
7. Ouvrir `http://127.0.0.1:8000/docs`, puis **Try it out** sur
`POST /api/detect` ou `POST /api/anonymize`. Utiliser `{"text": "..."}`.
8. Vérifier `/health` : `status=ok`, `model_loaded=true`, `ner_enabled=true`.

La documentation interactive FastAPI charge ses ressources Swagger depuis un
CDN : elle peut nécessiter Internet. L'API et l'extension restent autonomes.
Alternative entièrement locale à Swagger, depuis PowerShell :

```powershell
$body = @{ text = "Contact test@example.com, +228 92 34 56 78." } | ConvertTo-Json
Invoke-RestMethod http://127.0.0.1:8000/api/anonymize -Method Post -ContentType "application/json; charset=utf-8" -Body ([System.Text.Encoding]::UTF8.GetBytes($body))
```

`samples/test_cases.json` propose au moins quinze phrases fabriquées, dont des
contrôles sans données sensibles. Les numéros sont synthétiques, sans garantie
qu'ils ne correspondent à aucun abonné : ne pas les appeler.

## API et algorithmes

- `GET /health` : disponibilité, état réel du modèle, mode NER.
- `POST /api/detect` : entités sans modification du texte.
- `POST /api/anonymize` : texte remplacé et entités avec pseudonymes.
- `POST /api/files/anonymize` : fichier multipart `.docx` ou `.pdf`, puis copie
  anonymisée renvoyée en téléchargement.

**Regex** : reconnaissent les formats structurés et catégories suivantes :

- coordonnées : `EMAIL`, `TELEPHONE`, `URL`, `ADRESSE_IP` ;
- identité : `DATE_NAISSANCE`, `NUMERO_CNI`, `NUMERO_PASSEPORT`,
  `NUMERO_PERMIS`, `NUMERO_SECURITE_SOCIALE` ;
- banque : `IBAN`, `BIC`, `CARTE_BANCAIRE`, `NUMERO_COMPTE` ;
- secrets et identifiants techniques : `CLE_API`, `TOKEN_SECRET`, `UUID`,
  `ADRESSE_MAC`, `IDENTIFIANT_UTILISATEUR` ;
- autres références : `PLAQUE_IMMATRICULATION`, `CODE_POSTAL`,
  `DATE_EXPIRATION`, `IDENTIFIANT`.

Les formats ambigus exigent un libellé explicite, par exemple `passeport`,
`permis`, `BIC`, `clé API` ou `code postal`. Les clés possédant un préfixe connu,
les UUID et les adresses MAC peuvent être détectés directement. Les préfixes
locaux 2/7/9 limitent les candidats téléphoniques togolais.

**NER** : modèle français sur CPU, chargé une seule fois au démarrage. Agrégation
`simple` des tokens, normalisation PER/PERSON, ORG, LOC/LOCATION et MISC.
Des fenêtres avec recouvrement de 64 tokens couvrent les textes longs.

**Fusion** : regex avant NER ; formats structurés englobants avant séquences
numériques ; puis longueur, confiance et ordre déterministe. Les chevauchements
et doublons sont supprimés. Les positions sont des indices Unicode Python,
`start` inclus et `end` exclus, pas des indices UTF-16 JavaScript.

**Remplacement** : indépendant de la détection, de droite à gauche. Compteurs par
type et par requête. Une valeur identique reçoit le même pseudonyme. Les espaces
et tirets des téléphones/cartes/IBAN sont ignorés pour comparer ces valeurs ; les
autres valeurs sont comparées après normalisation Unicode NFC. Ni réécriture ni
normalisation du texte environnant.

**Fichiers Word** : analyse des paragraphes, tableaux, en-têtes, pieds de page,
notes de bas de page et notes de fin. Les métadonnées personnelles, commentaires,
identifiants de révision et relations externes sont retirés. Les macros et objets
incorporés sont refusés. Le texte présent dans une image n'est pas analysé.

**Fichiers PDF** : traitement des PDF possédant une couche texte, redaction réelle
du contenu détecté, insertion des pseudonymes et suppression des métadonnées,
scripts, pièces jointes et contenus masqués. Les PDF chiffrés sont refusés. Un PDF
entièrement scanné nécessite un futur module OCR.

## Tests et vérifications

### Anonymis Benchmark v1

Le [benchmark](benchmark/README.md) mesure la détection exacte des entités sur
300 scénarios synthétiques (307 annotations), avec résultats globaux, par label
et par catégorie. Il réutilise les détecteurs et la fusion sans modifier le moteur.
La décision contextuelle de sensibilité reste explicitement non évaluée.

Fichier : `benchmark/run.py`

```powershell
.venv\Scripts\python.exe benchmark\run.py --validate-only
.venv\Scripts\python.exe benchmark\run.py --mode regex
$env:ANONYMIS_NER_ENABLED = "true"
.venv\Scripts\python.exe benchmark\run.py --mode ner
.venv\Scripts\python.exe benchmark\run.py --mode hybrid
.venv\Scripts\python.exe -m pytest -q
```

Les rapports sont écrits dans `benchmark/results/<mode>/`, ignoré par Git.
Le modèle doit déjà être disponible localement : aucun téléchargement automatique.
Le corpus est réservé aux tests, jamais à l'entraînement ou au réglage des règles.
Voir la [baseline réellement exécutée](benchmark/BASELINE_V1.md).
L'[analyse des 22 FP et 26 FN](benchmark/ERROR_ANALYSIS_V1.md) détaille les erreurs
par label, catégorie et origine, avec vérification des candidats avant fusion.

L'[expérience REGEX v2](docs/experiments/REGEX_V2_EXPERIMENT.md) étend les formats
de téléphone, comptes, BIC, secrets, dates de naissance, CNI et identifiants.
Sur le même corpus gelé, elle corrige les 13 FN structurés et le FP REGEX :
F1 REGEX **69,08 %**, F1 hybride **94,99 %**, sans nouveau FP/FN sur ce corpus.
Les erreurs v1 ont guidé les modifications : ces résultats ne constituent pas
une validation indépendante. Le rapport documente aussi les restrictions hors
benchmark (BIC en minuscules et numéros ambigus au format de plage d'années).
Les résultats v1 restent conservés ; les nouvelles mesures sont dans
`benchmark/results/regex_v2/` et leur archive figure dans le rapport.

### Anonymis Holdout v1

Le [holdout prospectif](benchmark/holdout/README.md) contient 200 nouveaux
scénarios et 217 annotations, gelés avant inférence par un manifeste SHA-256.
Il évalue REGEX v2 en modes REGEX et hybride, sans modification du moteur.
Le protocole, les contrôles de séparation et la chronologie du gel sont conservés.
Voir le [rapport d'évaluation](docs/experiments/HOLDOUT_V1_EVALUATION.md).
Ce corpus est synthétique et son rédacteur connaissait les erreurs v1 : il ne
remplace pas une validation indépendante en aveugle. Après lecture des résultats,
il ne peut plus être présenté comme inédit pour une future expérience NER.

### Vérifications du backend et de l'extension

```powershell
python -m pytest backend\tests -v
python backend\scripts\smoke_check.py
python backend\scripts\smoke_check.py --ner
node --check extension\background.js
node --check extension\content.js
node --check extension\popup.js
node --test extension\tests\background.test.cjs
python -m json.tool extension\manifest.json
```

Les tests du backend désactivent ou simulent le NER : aucun téléchargement.
Ils vérifient chaque famille regex, la fusion, les accents, la ponctuation,
la réutilisation des pseudonymes, les erreurs et le parcours API avec un faux NER.
Les tests JavaScript utilisent uniquement les modules de test fournis par Node.
La vérification manuelle de la page de démonstration reste nécessaire pour le DOM
du navigateur et les éditeurs de chaque site.
`smoke_check.py` lance temporairement Uvicorn sur un port local libre et vérifie
un véritable échange HTTP, puis arrête le serveur. L'option `--ner` exige le vrai
modèle déjà en cache et interdit le téléchargement pendant la vérification.

## Limites et sécurité du prototype

- Anonymis est une aide manuelle. Aucun blocage d'envoi : il faut cliquer et relire.
- Faux positifs et faux négatifs possibles, notamment les noms africains moins
  présents dans l'entraînement. Aucun score ne garantit l'absence de données.
- Les cartes sont validées avec l'algorithme de Luhn. Cela réduit les faux
  positifs sans garantir que la carte existe. Les IBAN restent des candidats de
  format sans validation bancaire complète ; ceux des pays non répertoriés sont
  reconnus de façon heuristique. Les dates explicites ne sont pas validées comme
  dates de calendrier.
- Les pseudonymes constituent une pseudonymisation du texte, pas une garantie
  juridique ou statistique d'anonymat. Le contexte peut identifier une personne.
- L'extension couvre textarea, input text et contenteditable classiques. Les
  éditeurs complexes peuvent rétablir leur état ; les iframes et shadow DOM ne
  sont pas couverts. Le formatage riche du contenteditable est aplati en texte.
  Compatibilité avec chaque version de ChatGPT/Claude/Gemini/Copilot à vérifier.
- Le texte existe déjà dans la page avant le clic : le site peut l'avoir lu ou
  enregistré. L'extension ne protège pas d'un site malveillant ou d'un keylogger.
- Un texte modifié pendant l'analyse n'est pas écrasé. Aucun mot de passe n'est
  traité ; les champs vides, masqués et non éditables sont ignorés.
- API liée à `127.0.0.1`, CORS limité aux origines localhost et extensions
  Chromium. Les origines web externes sont aussi refusées côté serveur, et les
  POST exigent JSON. Les hôtes sont vérifiés pour limiter le DNS rebinding.
- Pas d'authentification pour ce MVP : les autres processus locaux et extensions
  restent dans le périmètre de confiance. Ne pas exposer avec un tunnel ou sur LAN.
  CORS n'est pas une authentification. Pas de quotas ni limitation de débit.
- Maximum 20 000 caractères et 256 000 octets pour le corps HTTP. Aucune donnée
  utilisateur dans les logs applicatifs, la console ou un stockage persistant.
  Les logs d'accès sont désactivés dans les commandes conseillées.
- Les fichiers sont limités à 10 Mo. Une archive DOCX anormalement compressée,
  contenant des macros ou des objets incorporés est refusée. Les images présentes
  dans Word ou PDF peuvent contenir du texte non détecté sans OCR.

### Dépendances et licence PDF

- `python-docx` et `python-multipart` gèrent les documents Word et les imports HTTP.
- `pdfplumber` participe à l'outillage PDF local.
- `PyMuPDF` réalise la redaction PDF. Cette dépendance est distribuée sous licence
  AGPL ou licence commerciale : vérifier sa compatibilité avant toute distribution
  du produit en dehors de ce prototype local.

Références techniques : [modèle](https://huggingface.co/cmarkea/distilcamembert-base-ner),
[pipelines Transformers](https://huggingface.co/docs/transformers/main_classes/pipelines),
[appels réseau des extensions](https://developer.chrome.com/docs/extensions/develop/concepts/network-requests).
