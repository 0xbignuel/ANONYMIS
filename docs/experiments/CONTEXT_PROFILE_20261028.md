# Profilage du LLM réactivé le 28 octobre 2026

Le moteur courant utilise à nouveau REGEX + NER → fusion → LLM KEEP/MASK
sur tous les candidats → remplacement. Les sessions et la réhydratation texte,
DOCX et PDF restent disponibles. Même Qwen3.5:4b et même politique qu'à la fin
de l'évaluation précédente ; aucune nouvelle règle forçant des décisions.

## Mesures

Six appels locaux : trois cas fictifs de développement, deux répétitions,
candidats fusionnés fournis directement pour isoler le filtre contextuel.
Les durées internes sont celles renvoyées par Ollama, pas une estimation
du temps à partir des logs. Aucun texte ou valeur originale dans le rapport.

| Mesure | Premier appel après déchargement précédent | Médiane des cinq appels suivants |
|---|---:|---:|
| Temps total côté client | 33,80 s | 21,91 s |
| Chargement Ollama | 15,13 s | 0,013 s |
| Lecture du prompt | 16,76 s | 20,41 s |
| Génération | 1,87 s | 1,69 s |

Les médianes de composantes calculées séparément ne s'additionnent pas
nécessairement à la médiane totale. Les prompts font 417 à 461 tokens et les
sorties 4 à 14 tokens. Le modèle est exécuté sans mémoire GPU utilisée
(`size_vram: 0` dans `/api/ps`), avec quatre threads selon les logs locaux.
Cela ne prouve pas l'absence de GPU sur la machine.

Poids : `d8b0f5e9760cd1682034f292d7ef72ec46f432149be0df7574bf2d6e92e38c04`.
Ollama 0.40.11 ; Q4_K_M ; contexte de ces appels : 4 096 tokens.
Applications de bureau actives ; tests ponctuels pendant la série : charge non
contrôlée. Il s'agit d'un diagnostic de coût, pas d'un benchmark matériel isolé.

Le coût dominant reste la lecture du prompt, même à chaud. Optimiser seulement
le format de sortie ou précharger le modèle ne suffit donc pas à rendre
l'analyse quasi instantanée sur cette configuration.

## Qualité et limites

Quatre appels sur six donnent les actions attendues. Les deux échecs sont les
répétitions du cas `mixed` : email public masqué à tort dans un passage contenant
un patient. L'identité privée reste masquée. Aucun repli technique dans cette
série ; aucun candidat attendu MASK n'a été laissé visible sur ces cas.
Le script conserve un code de sortie 1 pour signaler les erreurs.
Ces cas étaient déjà connus et ne constituent pas une nouvelle évaluation
indépendante. Rapport par appel : `CONTEXT_PROFILE_20261028.json`.

## Changement immédiat et suite

`scripts/start_backend.ps1` active le LLM par défaut et tente son préchargement
local sans texte utilisateur avant de démarrer le backend. Il demande un maintien
en mémoire de 30 minutes ; les appels normaux le demandaient déjà. Si le modèle
est déchargé ultérieurement, le coût de chargement pourra réapparaître.
Ce changement améliore la préparation du moteur, sans gain d'inférence revendiqué.
`-WithoutContext` et l'ancien script de test restent disponibles pour comparaison.

Avant toute nouvelle optimisation, utiliser ce profil et le même corpus pour
comparer les variantes de prompt puis les réglages d'exécution, avec décisions,
fuites, masquages inutiles et replis à côté des durées. Ne pas tronquer le texte
et ne pas contourner le jugement de certaines catégories. Un éventuel cache ne
traiterait que les répétitions strictement identiques, pas la première analyse.

## Vérifications

328 tests backend passent. Un test devenu déterministe a révélé une ligature
`ff` dans les préfixes aléatoires des marqueurs PDF ; les PDF reconstruits utilisent
désormais une police monospace. Le test multipage force un préfixe contenant
`ffff` et vérifie 105 marqueurs puis leurs restaurations. Rendu PDF monospace
inspecté visuellement sur un exemple fictif.

Le backend a été redémarré avec le filtre actif ; le script de démarrage a
terminé le préchargement local. Les corpus et manifestes historiques sont conservés.
Un parcours HTTP réel après ce redémarrage confirme un email public KEEP
(inspection : 20,59 s), deux emails privés masqués (session : 23,43 s), restauration
exacte, marqueur inconnu conservé, fermeture puis refus de la session fermée.
Le refus de l'origine de la page IA est également vérifié. Rapport :
`CONTEXT_HTTP_REACTIVATED_20261028.json`.
