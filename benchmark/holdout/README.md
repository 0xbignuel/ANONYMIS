# Anonymis Holdout v1

**200 scénarios synthétiques, 217 annotations, 25 labels positifs**, dont 40
hard negatives et 8 textes multilignes. Les annotations et le protocole sont
figés avant la première inférence sur ce corpus.

- [Protocole préenregistré](PROTOCOL_V1.md) : périmètre, conventions, séparation,
  analyse prévue et limites scientifiques.
- [JSONL figé](holdout_v1.jsonl) et [source annotée](scenarios.txt).
- [Manifeste de gel](manifest_v1.json) : SHA-256, horodatage UTC, audit et fichiers protégés.
- [Résultats de v2](../../docs/experiments/HOLDOUT_V1_EVALUATION.md).

Les sept catégories couvrent identité (30), contacts (30), contexte africain (30),
banque/Mobile Money (25), technique (25), prompts IA (20), hard negatives (40).
Même schéma et même ontologie que Benchmark v1 ; les offsets sont calculés avec
le compilateur existant et validés par le chargeur existant. Aucun détecteur
n'est importé par les actions de construction, audit, gel et vérification.

## Construire et figer

Ces commandes ont été utilisées **avant** toute inférence. Elles ne doivent pas
servir à refaire ou écraser v1 ; une correction ultérieure exige une nouvelle version.

Fichier : `benchmark/holdout/manage.py`

```powershell
.venv\Scripts\python.exe benchmark/holdout/manage.py build
.venv\Scripts\python.exe benchmark/holdout/manage.py audit
.venv\Scripts\python.exe benchmark/holdout/manage.py freeze
```

Le gel bloque les doublons textuels avec 320 anciens scénarios et les constantes
textuelles des tests backend ; il bloque aussi les squelettes de phrases trop
similaires à Benchmark v1 (seuil 0,85). Il refuse un moteur différent de celui
mesuré dans l'expérience REGEX v2. Le manifeste existant ne peut pas être écrasé.

## Vérifier et reproduire l'évaluation v2

Fichier : `benchmark/holdout/manage.py`

```powershell
.venv\Scripts\python.exe benchmark/holdout/manage.py verify
.venv\Scripts\python.exe benchmark/holdout/manage.py run --mode regex
$env:ANONYMIS_NER_ENABLED = "true"
.venv\Scripts\python.exe benchmark/holdout/manage.py run --mode hybrid
```

Les premières sorties sont dans `benchmark/results/holdout_v1/<mode>/` et sont
ignorées par Git. Un dossier existant est refusé : utiliser `--output` avec un
**nouveau dossier** pour une répétition. `execution.json` précède le chargement
du modèle ; `completed.json` confirme un run achevé. Un run interrompu conserve
son journal de début et n'est pas présenté comme une mesure complète.

Les appels réutilisent les composants de benchmark existants pour le calcul et
les rapports ; le runner ne contient aucune règle de détection. Il vérifie les
empreintes avant et après chaque run, y compris celles du moteur. Modèle NER,
poids et seuil sont vérifiés contre l'expérience v2 avant l'inférence hybride.
Pas de téléchargement ni de dépendance supplémentaire.

## Limites et utilisation ultérieure

Ce jeu prospectif n'a pas servi à modifier v2. Il a toutefois été rédigé par un
assistant qui connaissait déjà Benchmark v1 et ses erreurs, et reste synthétique,
court, francophone, avec une seule source éditoriale. Les contrôles lexicaux ne
prouvent pas une indépendance sémantique complète. Les tests de garde-fous ne
mesurent pas la qualité des annotations ; une relecture humaine indépendante
reste souhaitable. AUTRE n'a pas d'exemple positif. Task B n'est pas évaluée.

**Après cette évaluation, le holdout est exposé.** Garder v1 intact pour les
comparaisons futures ; ne pas utiliser ses erreurs pour régler le NER puis
prétendre évaluer sur un jeu inédit. Une future expérience NER nécessite un jeu
de développement distinct et un nouveau contrôle aveugle. Le runner présent
est volontairement lié au moteur v2 gelé ; l'évaluation d'un autre moteur doit
être une expérience distincte, sans réécriture de ce manifeste.
