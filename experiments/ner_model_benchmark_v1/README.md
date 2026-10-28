# NER MODEL BENCHMARK v1

Quatre modèles locaux sur le seul NER_DEV_V1 gelé. Aucun changement moteur,
dépendance supplémentaire, entraînement ou nouveau holdout. Les poids ne sont pas
versionnés : trois modèles téléchargés dans `.cache/ner_model_benchmark_v1/` et
référence DistilCamemBERT réutilisée depuis le cache existant.

Fichiers de commande : `experiments/ner_model_benchmark_v1/prepare.py` et `run.py`.
Depuis la racine, avec les dépendances du projet :

```powershell
# Première préparation seulement, réseau nécessaire pour les poids publics épinglés.
.\.venv\Scripts\python.exe experiments/ner_model_benchmark_v1/prepare.py
# Gel avant toute inférence (déjà effectué pour l'exécution livrée).
.\.venv\Scripts\python.exe experiments/ner_model_benchmark_v1/run.py freeze
# Vérification et reproduction locale dans un NOUVEAU dossier.
.\.venv\Scripts\python.exe experiments/ner_model_benchmark_v1/run.py verify
.\.venv\Scripts\python.exe experiments/ner_model_benchmark_v1/run.py run --output experiments/ner_model_benchmark_v1/results/reproduction_01
.\.venv\Scripts\python.exe experiments/ner_model_benchmark_v1/report.py --input experiments/ner_model_benchmark_v1/results/reproduction_01 --output experiments/ner_model_benchmark_v1/results/reproduction_01/report.md
```

L'inventaire `downloads.json` consigne les chemins de cette machine et tous les SHA
des fichiers exécutés. La reproduction ci-dessus concerne ce checkout et ses caches.
Sur une autre machine, recréer les caches avec les mêmes révisions et adapter les
chemins dans une copie de l'expérience, avec un nouveau manifeste ; ne pas modifier
les artefacts gelés de l'exécution livrée.

Les modèles sont évalués dans des processus séparés, avec chargement hors ligne,
`trust_remote_code=False` et safetensors. Le runner refuse les sorties existantes.
La commande `evaluate --model <clé> --output <dossier>` permet une reprise modèle par
modèle, sans écraser un modèle déjà exécuté. Le rapport requiert les quatre sorties
complètes et contrôle leur manifeste. Les prédictions concernent des textes
synthétiques ; aucun texte utilisateur n'est utilisé ou envoyé à Hugging Face.

Résultats à lire dans deux périmètres : quatre labels complets (AUTRE manqué = FN)
et trois labels communs (PERSONNE/ORGANISATION/LIEU). Le score commun ne démontre
jamais une couverture AUTRE. Le seuil principal est toujours 0.70.
