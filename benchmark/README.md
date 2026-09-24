# Anonymis Benchmark v1

Baseline locale de **détection d'entités** du moteur existant. Aucun entraînement,
nouveau modèle, changement de regex ou modification du backend. L'adaptateur
appelle `RegexDetector.detect`, `NerDetector.detect` et `merge_entities`, comme
`backend/app/main.py`. La fusion s'applique aussi à chaque mode isolé, pour
évaluer des sorties finales sans doublons plutôt que les candidats bruts.

## Organisation

`benchmark/` reste indépendant de l'API et de l'extension :

- `data/benchmark_v1.jsonl` : test set figé, 300 scénarios, 307 entités ;
- `data/scenarios.txt` et `build_dataset.py` : source éditoriale et calcul des offsets ;
- `data/manifest_v1.json` : empreinte SHA-256 du test set ;
- `data/ANNOTATION_AUDIT.md` : traçabilité de la correction avant publication ;
- `dataset.py` : validation stricte ; `engine.py` : adaptateur du moteur ;
- `metrics.py` : appariement exact et métriques ; `report.py` : exports ;
- `run.py` : CLI ; `tests/` : tests sans téléchargement ;
- `results/<mode>/` : rapports locaux ignorés par Git.
- `baseline_v1.json` et `BASELINE_V1.md` : résultats de référence conservés,
  distincts des sorties temporaires des runs ultérieurs.

Les trois petits modules supplémentaires isolent la validation, la construction
du corpus et l'appel du moteur. Aucune dépendance tierce supplémentaire.

## Exécution depuis la racine du projet

Fichier : `benchmark/run.py`

```powershell
.venv\Scripts\python.exe benchmark\run.py --validate-only
.venv\Scripts\python.exe benchmark\run.py --mode regex
$env:ANONYMIS_NER_ENABLED = "true"
.venv\Scripts\python.exe benchmark\run.py --mode ner
.venv\Scripts\python.exe benchmark\run.py --mode hybrid
```

Avec l'environnement activé, `python benchmark/run.py --mode regex` convient
aussi. Les chemins par défaut sont relatifs au projet, pas au terminal courant.
`--dataset chemin.jsonl` évalue un autre corpus synthétique conforme au schéma ;
ses scores ne constituent pas la baseline v1. `--output chemin` choisit le
dossier de sortie. Une nouvelle exécution écrase les rapports de ce dossier :
choisir un autre dossier pour conserver une expérience.

Le mode regex n'importe ni Transformers ni PyTorch et n'exige aucun modèle.
Les modes NER/hybride échouent explicitement si le NER est désactivé ou si le
cache est indisponible. Aucun repli silencieux vers regex. La validation du
dataset précède le chargement du modèle et toute écriture de rapport.

Fichier : `pytest.ini`

```powershell
.venv\Scripts\python.exe -m pytest -q
.venv\Scripts\python.exe -m pytest benchmark\tests -q
node --test extension\tests\background.test.cjs
```

## Provenance et répartition

Scénarios rédigés synthétiquement pour ce benchmark avec assistance IA ; aucune
collecte de personnes réelles, aucun corpus externe, aucune prédiction du moteur
utilisée pour générer les annotations initiales. Les personnes et entreprises
privées sont fictives ; les noms de lieux et de services publics contextualisent
les situations. Emails et URLs utilisent les domaines d'exemple. Numéros,
documents d'identité et secrets sont inventés ou des valeurs de simulation,
sans garantie d'absence de collision avec une valeur existante.

| Catégorie | Scénarios |
|---|---:|
| identity | 50 |
| contact | 40 |
| african_context | 50 |
| mobile_money | 35 |
| technical | 35 |
| ai_prompt | 30 |
| hard_negative | 60 |

Phrases rédigées individuellement : dossiers, messages courts, emails, requêtes
à une IA, configurations, fragments de logs, formulations informelles et fautes
légères. Le contexte africain est présent aussi dans les contacts, paiements et
prompts. Quelques personnes reviennent dans plusieurs contextes : les exemples
ne sont pas tous statistiquement indépendants.

Aucun texte de `samples/test_cases.json` n'est recopié ; un test vérifie
l'absence de doublons après normalisation de casse et des espaces. Cela ne
prouve pas l'absence de proximité sémantique avec toutes les anciennes données.

## Schéma et convention d'annotation

Chaque ligne JSONL UTF-8 contient exactement `id`, `language` (`fr`), `category`,
`source` (`synthetic`), `text`, `entities`. Une entité contient exactement
`text`, `label`, `start`, `end`, `sensitive` (booléen).

Les offsets sont des indices de caractères **Unicode Python**, début inclus et
fin exclue. Aucune conversion UTF-16/octets, aucune normalisation Unicode du texte.
`text[start:end] == entity["text"]` est obligatoire. Les annotations sont
ordonnées, non vides, non chevauchantes ; IDs et textes sont uniques. Schéma,
labels, bornes, doublons, lignes vides et JSON invalides entraînent un échec.

Dans `scenarios.txt`, `[[PERSONNE|Éléa N'Davo]]` signifie sensible ;
`[[LIEU?|Lomé]]` signifie non sensible. Le compilateur supprime les marqueurs
et calcule les offsets par accumulation, y compris pour les valeurs répétées.
Les séquences `\n` permettent des textes multilignes. `build_dataset.py` peut
reconstruire les mêmes octets, mais refuse d'écraser une version différente.
Git conserve les fins de ligne LF du JSONL pour préserver son empreinte.

Conventions v1 :

- Annoter chaque occurrence pertinente, même publique, indépendamment de sa détection.
- Noms : inclure prénom/nom et particules, exclure civilité et ponctuation finale.
- Valeurs structurées : exclure libellés, guillemets et séparateurs de configuration.
- Noms géographiques : `LIEU`, y compris quartiers ; les indications génériques
  comme « derrière le manguier » restent hors ontologie (aucun label ADRESSE).
- Entreprises, associations et marques de services nommées (Flooz/Mixx) :
  `ORGANISATION`. Il s'agit d'une convention de benchmark, pas d'une vérité
  universelle sur le classement des marques dans les corpus NER.
- Mots techniques génériques (HTTP, UUID, PDF, VPN), versions, montants et ports
  ne sont pas des entités cibles. `AUTRE` est accepté dans les prédictions mais
  n'a aucun exemple positif annoté dans v1 : sa qualité générale n'est pas mesurée.
- `sensitive=true` décrit une information privée dans le scénario, même si
  sa valeur est synthétique. Lieux de résidence, employeur privé et nom individuel
  sont sensibles ; géographie générale, marque citée, BIC explicitement public,
  hotline et valeurs pédagogiques publiques sont non sensibles.

## Labels et moteurs

Les labels sont validés contre `EntityType` du backend, sans table de renommage
alternative. Le NER mappe PER/PERSON vers PERSONNE, ORG vers ORGANISATION,
LOC/LOCATION vers LIEU et MISC vers AUTRE.

| Source | Labels |
|---|---|
| NER | PERSONNE, ORGANISATION, LIEU, AUTRE |
| REGEX | EMAIL, TELEPHONE, URL, ADRESSE_IP, ADRESSE_MAC, UUID |
| REGEX | CLE_API, TOKEN_SECRET, IDENTIFIANT_UTILISATEUR, IDENTIFIANT |
| REGEX | IBAN, BIC, CARTE_BANCAIRE, NUMERO_COMPTE |
| REGEX | DATE_NAISSANCE, DATE_EXPIRATION, NUMERO_CNI, NUMERO_PASSEPORT |
| REGEX | NUMERO_PERMIS, NUMERO_SECURITE_SOCIALE, PLAQUE_IMMATRICULATION, CODE_POSTAL |

Les trois modes sont évalués contre **tous** les labels attendus. Un nom absent
de regex ou un téléphone absent de NER est donc un FN : les scores globaux
mesurent la couverture du même objectif, pas seulement le domaine natif du mode.

## Tasks A et B

**Task A — Entity Detection** : toutes les annotations sont attendues, y compris
`sensitive=false`. Détecter un numéro public comme TELEPHONE est un TP si sa
frontière est exacte. Les hard negatives comprennent 30 phrases sans entité et
30 avec uniquement des entités non sensibles (35 occurrences) : « hard negative »
ne signifie donc pas automatiquement « zéro entité ».

**Task B — Sensitivity Decision** : `not_evaluated` dans tous les rapports.
Le moteur fournit type, positions, score et source, mais aucune décision de
sensibilité. Son score NER n'est pas une probabilité de sensibilité. Le benchmark
ne transforme pas implicitement toutes les détections en décisions sensibles.
Les annotations booléennes sont prêtes pour un futur adaptateur renvoyant une
véritable décision. Il faudra alors définir séparément l'évaluation conditionnée
aux entités correctement détectées et celle du pipeline complet.

## Métriques

Appariement un-à-un sur **(label, start, end)** dans chaque scénario :

- TP : prédiction correspondant exactement à une annotation encore non appariée ;
- FP : prédiction sans correspondance exacte ;
- FN : annotation sans prédiction exacte ;
- mauvais label ou frontière partielle : un FP et un FN, aucun crédit partiel ;
- prédiction dupliquée : la deuxième occurrence est un FP.

Precision = TP / (TP + FP) ; Recall = TP / (TP + FN) ;
F1 = 2 × Precision × Recall / (Precision + Recall).
Un dénominateur nul donne 0, y compris un scénario vide correctement prédit vide.
Ce choix explicite n'ajoute aucune erreur aux comptes. Les métriques globales,
par label et par catégorie sont des **micro-moyennes** obtenues en additionnant
les comptes avant de calculer les ratios. Aucune accuracy/TN : l'espace des
segments non-entités n'a pas de définition utile ici.

L'attribution par source donne TP, FP et précision **après fusion**. Aucun rappel
par source n'est inventé : une entité manquée n'a pas de source prédite. Comparer
les modes isolés pour mesurer leur rappel.

## Rapports

Chaque mode produit `summary.json`, `errors.json`, `predictions.json` et
`report.md`. Le résumé contient les métriques, paramètres, empreintes, versions
et erreurs récurrentes. Le détail contient ID, catégorie, texte intégral,
annotations, prédictions, FP/FN et chevauchements pour examiner les confusions.
Ces diagnostics de chevauchement ne modifient jamais le score strict et peuvent
contenir plusieurs paires pour une même erreur.

Les rapports persistent explicitement le **corpus synthétique du benchmark**.
Ils sont ignorés par Git ; la politique de non-persistance de l'API reste intacte.
Ne pas charger des données réelles dans cet outil de rapport synthétique.

## Reproductibilité et gel

Modèle actuel : `cmarkea/distilcamembert-base-ner`, seuil **0,70**, CPU,
agrégation `simple`, recouvrement de 64 tokens, fusion de production inchangée.
Révision locale de la baseline : `e539d952f70088b450c300c28ba455da87f2dc4b`.
Le benchmark conserve `ANONYMIS_MODEL` et `ANONYMIS_MIN_SCORE` configurés, les
enregistre dans le résumé, impose `allow_download=False`, `HF_HUB_OFFLINE=1`,
`TRANSFORMERS_OFFLINE=1` et désactive la télémétrie. Aucun téléchargement.

Les runs NER fixent la graine PyTorch à 0, un thread CPU et les algorithmes
déterministes. Le résumé enregistre Python, OS, versions des dépendances,
révision du modèle, empreintes des fichiers du snapshot local et du code,
commit Git et état modifié. Reproduire exactement exige les mêmes fichiers de
modèle, paramètres et dépendances ; aucune identité numérique intermatérielle
n'est garantie. La révision est constatée dans le cache, pas téléchargée ni
changée automatiquement.

L'empreinte dans `data/manifest_v1.json` est vérifiée avant chaque run du corpus
par défaut. Conserver le test set hors de tout entraînement/fine-tuning,
construction de règles ou choix de seuil sur ses résultats. Utiliser un autre
jeu de développement pour ces décisions et garder v1 intact pour les évaluations
futures. Une exposition répétée des erreurs peut malgré tout induire un surajustement.
La correction éditoriale unique de prépublication est décrite dans l'audit.

## Limites

Ce petit corpus synthétique, majoritairement composé de textes courts et rédigé
par un seul processus éditorial, n'est pas représentatif de tout le trafic réel.
Il n'a pas fait l'objet d'une double annotation humaine ni d'une mesure d'accord
interannotateurs. Certains labels ont très peu d'exemples, AUTRE aucun positif ;
aucun intervalle de confiance ni test de significativité n'est fourni.
Les scores ne mesurent pas les pertes d'extraction DOCX/PDF, l'OCR, la qualité de
remplacement, la latence ou la sécurité globale. Une excellente Task A ne prouve
ni une bonne décision de sensibilité ni l'absence de données privées résiduelles.

Voir [la baseline exécutée](BASELINE_V1.md) pour les résultats et limites observés.
L'[analyse automatique des erreurs](ERROR_ANALYSIS_V1.md) regroupe les 22 FP et
26 FN hybrides et distingue les sources des prédictions des composants attendus
pour les entités manquées ; les candidats avant fusion ont été vérifiés hors ligne.
