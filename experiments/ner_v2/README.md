# NER Experiment v2

Expériences locales isolées, sans modification du moteur. Dépendances du projet
uniquement ; modèle déjà présent en cache, aucun téléchargement.

Depuis la racine, sous PowerShell :

```powershell
.\.venv\Scripts\python.exe benchmark/ner_dev/manage.py verify
.\.venv\Scripts\python.exe experiments/ner_v2/run.py --output experiments/ner_v2/results/reproduction_01
.\.venv\Scripts\python.exe experiments/ner_v2/report.py --input experiments/ner_v2/results/reproduction_01 --output experiments/ner_v2/results/reproduction_01/report.md
.\.venv\Scripts\python.exe -m pytest benchmark/tests/test_ner_experiment.py -q
```

Un dossier de résultats existant ne peut pas être écrasé. Le corpus DEV est gelé :
`manage.py freeze` vérifie le gel s'il existe déjà ; aucune reconstruction permise.
Les prédictions, scores, avertissements d'agrégation, diagnostics tokens et décisions
de sélection sont conservés sous `results/`. Seuls des textes synthétiques y figurent.
Les seuils sont appliqués avant la fusion existante. La baseline appelle réellement
le détecteur de production ; l'égalité exacte de son résultat avec le cache simple
filtré à 0.70 est obligatoire. Le modèle local doit avoir la révision prévue.

Les annotations expriment une ontologie Task A explicitée dans
`benchmark/ner_dev/PROTOCOL_V1.md`, sans champ ni décision de sensibilité.
Le filtre C utilise des contextes syntaxiques, aucune liste de noms techniques.
Un candidat éventuel reste expérimental et nécessite un nouveau holdout indépendant.
