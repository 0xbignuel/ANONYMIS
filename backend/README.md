# Backend Anonymis

Voir le [guide principal](../README.md) pour l'installation PowerShell et la démonstration.

- `app/main.py` : API, démarrage unique du modèle, limites et erreurs sans données utilisateur.
- `app/config.py` : configuration par variables d'environnement.
- `app/detectors/` : regex et NER local CPU.
- `app/services/entity_merger.py` : priorité regex, précision, longueur, dédoublonnage.
- `app/services/anonymizer.py` : remplacement indépendant des détecteurs.
- `app/models/schemas.py` : contrats Pydantic, indices Unicode Python, fin exclusive.
- `tests/` : tests sans téléchargement, client ASGI utilisant la bibliothèque standard.

Les détecteurs couvrent les coordonnées, données bancaires, documents d'identité,
identifiants techniques, secrets, comptes utilisateurs et références explicitement
libellées. Les formats ambigus exigent un contexte (`passeport`, `permis`, `BIC`,
`clé API`, etc.) afin de limiter les faux positifs.

Le modèle est requis au démarrage si NER est activé. Son échec arrête le démarrage :
pas de dégradation silencieuse. `ANONYMIS_NER_ENABLED=false` active explicitement
le mode regex seul ; `/health` et les réponses d'analyse le signalent.

Les requêtes restent en mémoire pendant leur traitement, sans persistance.
Le verrou NER sérialise l'inférence CPU. Lancer un seul processus Uvicorn pour le MVP.
