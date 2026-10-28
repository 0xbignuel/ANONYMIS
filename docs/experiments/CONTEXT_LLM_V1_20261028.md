# Évaluation contextuelle du 28 octobre 2026

## Résultat

Une clarification du prompt réduit les masquages inutiles sur le développement.
Le modèle continue de juger toutes les entités fusionnées, sans règle de code
forçant KEEP pour les contacts publics. Aucun cache ni changement de modèle.

| Mesure | Développement initial | Développement révisé | Évaluation séparée révisée |
|---|---:|---:|---:|
| Cas réussis | 11/16 | 14/16 | 8/8 |
| Entités annotées | 18 | 18 | 10 |
| Sensibles laissées visibles | 0/12 | 0/12 | 0/6 |
| Masquages inutiles | 5/6 | 2/6 | 0/4 |
| Replis ou échecs techniques | 0 | 0 | 0 |
| Médiane par appel | 19,19 s | 25,06 s | 23,76 s |

Ces taux décrivent uniquement ces exemples fictifs et candidats fournis.
Les 8 cas d'évaluation n'ont pas servi à régler le prompt pendant cette session.
Le prompt n'a pas été modifié après leur exécution. Le jeu reste petit, visible,
déséquilibré et proche des formulations du développement ; aucune garantie de
confidentialité ou de généralisation n'en découle.

## Erreurs conservées

Deux cas de développement restent en échec, avec réponse structurellement valide :

- `organization_public` : organisation annonçant un événement public, MASK au
  lieu de KEEP ;
- `mixed` : email de contact public dans le même passage qu'un patient, MASK au
  lieu de KEEP. La personne privée reste correctement masquée.

Le code de sortie du développement reste 1, afin de signaler ces erreurs.
Les rapports détaillent chaque action, sa catégorie, sa source et ses positions,
sans contenir le texte ni les valeurs originales. Les statistiques par catégorie
figurent dans les fichiers JSON associés.

## Protocole et environnement

- Ollama local 0.40.11, cloud désactivé, adresse `127.0.0.1:11434`.
- Qwen `qwen3.5:4b`, 4.2B, Q4_K_M, CPU.
- Empreinte des poids distribués :
  `d8b0f5e9760cd1682034f292d7ef72ec46f432149be0df7574bf2d6e92e38c04`.
- Prompt initial :
  `86220678c8da0b89f5c1a0e431151af1c8a9ecaef103bb386a49b4f71f0af080`.
- Prompt révisé :
  `3cf00a63e4cce35771b95132e6fb2afe2a8dbe9979f024f70a5cf786445a94fd`.
- Corpus : `datasets/context_v1/cases.jsonl` ; empreinte dans chaque rapport.
- Développement initial, une révision du prompt, développement rejoué, puis
  évaluation séparée. Appels séquentiels, température 0, contexte intégral.
- Applications de bureau actives et chargements NER pendant la session : la
  charge n'est pas contrôlée. Les variations de durée ne prouvent ni gain ni
  ralentissement causal du prompt. Le premier appel initial a pris 32,97 s ;
  cette mesure ne sépare pas chargement du modèle et inférence.

La révision précise le traitement individuel de chaque candidat, l'absence de
preuve externe à rechercher pour un contexte explicitement public, et les cas
de fonction publique, organisation, tourisme et coordonnées publiques. Elle
maintient MASK pour vie privée, données sensibles, secrets, doute et injections.

## Mesure du pipeline réel

Trois passages de développement : `email_public`, `repeated`, `mixed`, avec
REGEX, vrai NER `cmarkea/distilcamembert-base-ner`, fusion, Qwen et remplacement.
Un appel par passage, après les évaluations précédentes, sans requête concurrente
volontaire de nos scripts. Aucun oubli de détection ou retrait par fusion observé
sur les positions/types annotés de ces trois passages ; aucun candidat supplémentaire.
Le masquage inutile de l'email de `mixed` est attribué à la décision contextuelle.

| Étape | Médiane sur les trois passages |
|---|---:|
| REGEX | 0,135 ms |
| NER | 51,299 ms |
| Fusion | 0,024 ms |
| Appel contextuel complet | 24,864 s |
| Remplacement | 0,104 ms |

Le premier traitement NER prend 0,786 s, les suivants 0,051 et 0,042 s.
Le temps de chargement initial NER est consigné séparément dans le JSON.
`context_wall` comprend verrou, préparation, transport et inférence : ce n'est
pas une mesure de l'inférence seule. Textes longs, concurrence, attente de verrou
et chargement froid de Qwen restent à mesurer. Aucun gain de vitesse annoncé.

## Reproduction

Chemin : racine `anonymis/`, Ollama démarré avec les poids locaux disponibles.

```powershell
.venv/Scripts/python.exe scripts/evaluate_context_corpus.py --split dev --output .cache/context-dev-new.json
.venv/Scripts/python.exe scripts/evaluate_context_corpus.py --split evaluation --output .cache/context-evaluation-new.json
$env:HF_HUB_OFFLINE = '1'
.venv/Scripts/python.exe scripts/measure_context_pipeline.py --case email_public --case mixed --case repeated --output .cache/context-pipeline-new.json
.venv/Scripts/python.exe scripts/verify_context_http.py --output .cache/context-http-new.json
```

Les mesures par cas sont archivées dans
`docs/experiments/context_llm_20261028/`. Les corpus NER et manifestes historiques
ne sont pas modifiés. Le programme de mesure du pipeline termine avec le code 1
pour l'erreur contextuelle observée, sans la compter comme un succès.

## Vérifications automatisées et navigateur

Essai HTTP avec le vrai NER, Qwen et le backend courant réussi : inspection
d'un email public (KEEP, statut `ok`, sans valeur originale dans la réponse),
refus d'une requête provenant de la page IA (403), masquage de deux emails
privés dans une session, restauration exacte avec marqueur inconnu conservé,
fermeture de session puis refus de réhydratation (404).
L'inspection prend 27,15 s et la création de session 24,69 s dans cet essai.
Les valeurs et le jeton ne figurent pas dans le rapport archivé.

320 tests backend et 19 tests extension passent. Les tests du popup couvrent
KEEP/MASK, statuts, affichage Unicode par `textContent` et modification du texte
pendant une requête. Ils utilisent des doublures et ne valident pas son rendu.

Le navigateur observé est Brave avec l'extension déjà chargée. L'arbre
d'accessibilité expose la nouvelle section du popup, mais le contrôle natif
renvoie une capture occultée et les actions ne produisent pas de changement
vérifiable. Le connecteur navigateur est indisponible. Le parcours visuel réel
reste donc non validé ; aucune installation ni modification des permissions du
navigateur n'a été effectuée pour contourner ce blocage.
