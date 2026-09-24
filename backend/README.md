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

## Expérience REGEX v2

Seul `app/detectors/regex_detector.py` change côté moteur : séparateurs de téléphone
Unicode/points et notation internationale `(0)` bornée, contextes de compte et
de CNI, BIC à distance limitée, secrets entre guillemets, mois français pour les
naissances et alias `user=`. Les offsets restent ceux du texte original ; NER,
fusion et pseudonymisation sont inchangés.

`tests/test_regex_v2.py` ajoute 142 cas de développement indépendants des phrases
du benchmark. Les limites et pertes de couverture connues sont détaillées dans
le [rapport avant/après](../docs/experiments/REGEX_V2_EXPERIMENT.md).
