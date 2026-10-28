# Mesures REGEX + NER sans LLM — 28 octobre 2026

Le backend courant a été redémarré avec `ANONYMIS_CONTEXT_ENABLED=false` et
`ANONYMIS_NER_ENABLED=true`. Le statut HTTP confirme `enabled: false`,
`last_result: disabled`, et `/health` confirme le NER chargé. Qwen a été déchargé
de la mémoire après les mesures ; Ollama peut rester lancé, mais n'est plus
appelé par les traitements. Le code et les poids du LLM sont préservés.

## Résultats

| Taille du texte fictif | Pipeline Python, médiane de 5 appels | API HTTP, médiane de 3 appels |
|---|---:|---:|
| 74 caractères | 40 ms | 40 ms |
| 1 036 caractères | 250 ms | 288 ms |
| 5 180 caractères | 1,74 s | 1,51 s |

Le pipeline Python inclut REGEX, NER, fusion et remplacement. L'API inclut
également le transport HTTP local et la sérialisation. Les deux séries sont
distinctes, successives, avec variations de charge ; leurs différences ne
mesurent pas le coût HTTP isolé.

Le chargement initial du NER prend **8,13 s** dans le processus de mesure.
Il est exclu des médianes. Le premier passage de chaque taille est conservé
dans le rapport mais exclu des médianes : 0,071 s, 0,247 s et 1,511 s dans la
série Python. Le modèle NER reste chargé entre requêtes.

Les textes moyens et longs répètent une phrase fictive contenant nom, ville
et email. Ce protocole mesure la vitesse sur ces textes ; il n'évalue pas la
qualité de détection ni tous les documents. Exécution CPU, séquentielle,
applications de bureau actives, sans charge matérielle contrôlée.
Les anciennes mesures avec LLM utilisaient d'autres passages courts : aucune
comparaison appariée ni facteur d'accélération exact n'est revendiqué.
Le chronométrage ne couvre pas l'interface du navigateur.

## Comportement et validation

- Aucune décision KEEP/MASK du LLM : tous les candidats fusionnés sont masqués.
  Un contact public est donc masqué lui aussi. Une entité manquée par les
  détecteurs ne peut pas être protégée par ce mode.
- Essai HTTP réel : email public et email privé masqués dans une session,
  restauration exactement égale au texte initial, puis fermeture réussie.
  Création de cette session : 44 ms.
- 97 tests contextuels et de réhydratation passent, notamment le contrôle
  qu'aucun appel LLM n'est effectué lorsque le filtre est désactivé.
- Les corpus et manifestes historiques restent inchangés. Rapports sans texte
  original ni jeton dans `docs/experiments/regex_ner_20261028/`.

## Reproduction

Chemin : racine `anonymis/`, avec NER déjà disponible localement.

```powershell
powershell -ExecutionPolicy Bypass -File scripts/start_regex_ner.ps1
```

Dans un autre terminal, chemin : racine `anonymis/`.

```powershell
$env:HF_HUB_OFFLINE = '1'
.venv/Scripts/python.exe scripts/measure_regex_ner.py --output .cache/regex-ner-speed-new.json
```

Pour réactiver le LLM, arrêter ce backend et suivre le démarrage avec
`ANONYMIS_CONTEXT_ENABLED=true` dans le README. Le script de test force `false`
uniquement dans son processus ; les valeurs par défaut du moteur sont préservées.
