# ANONYMIS_NER_DATASET_V1

Dataset Task A supervisé, spans canoniques et BIO dérivé. **Aucun entraînement.**
Lire d'abord [l'audit](DATASET_AUDIT.md) et ses critères ; un format valide ne suffit
pas à déclarer les exemples prêts. Les défauts éditoriaux de v1 sont conservés et
doivent être corrigés dans une nouvelle version, pas dans ces artefacts gelés.

## Organisation

- `raw/templates.txt` : 400 structures originales, au plus six variantes chacune.
- `raw/lexicon.json` : pools éditoriaux, noms fictifs et références géographiques.
- `raw/protection_before.json` : empreintes des anciens artefacts avant construction.
- `processed/canonical.jsonl` : texte et spans, source de vérité (2 400 scénarios).
- `train.jsonl`, `validation.jsonl`, `test_internal.jsonl` : partition par groupes.
- `processed/*.bio.jsonl` : tokens documentaires, bornes Unicode et tags BIO.
- `processed/groups.json`, `split_assignment.json` : composantes et affectations.
- `processed/*similarity*.json`, `*overlap.json` : détails des contrôles de fuite.
- `processed/editorial_sample.json`, `editorial_review.json` : revue de 72 exemples.
- `processed/audit.json`, `entity_frequencies.json` : statistiques exhaustives.
- `MANIFEST.json` : verdict, seed, versions et SHA-256 des fichiers gelés.

Les tokens BIO utilisent une segmentation Unicode documentaire, pas les sous-mots
du futur modèle. Aligner les spans sur le tokenizer choisi sera une autre étape.
`test_internal` n'est pas un holdout aveugle et n'est pas NER_HOLDOUT_V2.

## Vérification et reproduction

Fichier : `scripts/validate_ner_dataset.py`, depuis la racine du projet.

```powershell
.\.venv\Scripts\python.exe scripts/validate_ner_dataset.py --reproduce
.\.venv\Scripts\python.exe -m pytest -q
```

La reproduction reconstruit en mémoire le corpus et l'affectation aux splits et
compare exactement leurs octets, sans écraser les fichiers gelés. Les étapes de
construction déjà exécutées sont documentées ci-dessous ; elles refusent une v1
existante. Pour changer les données, créer une v2 avec de nouveaux chemins.

Fichiers : `scripts/build_ner_dataset.py`, `split_ner_dataset.py`,
`audit_ner_dataset.py` et `freeze_ner_dataset.py`.

```powershell
.\.venv\Scripts\python.exe scripts/build_ner_dataset.py
.\.venv\Scripts\python.exe scripts/split_ner_dataset.py
# Revue éditoriale obligatoire avant l'audit, conservée dans processed/.
.\.venv\Scripts\python.exe scripts/audit_ner_dataset.py
.\.venv\Scripts\python.exe scripts/freeze_ner_dataset.py
```

La revue est éditoriale et non automatiquement reproductible comme jugement :
l'échantillon et ses IDs sont archivés. Seed de sélection 20260925, deux exemples
par catégorie et split, sans remplacement. Même auteur que les templates,
aucune revendication de revue humaine indépendante.

Les scripts n'importent ni Trainer ni pipeline d'inférence et ne téléchargent rien.
Ils utilisent la bibliothèque standard et le vérificateur historique déjà présent.
Les corpus Benchmark v1, Holdout v1 et NER_DEV_V1 sont en lecture seule, pour
empreintes et détection de similarités seulement.
