# Comparaison locale sur le test de 19 lignes

Test réel sur le texte fourni dans la conversation, sans conserver ce texte
dans le projet. Les échappements Markdown ont été retirés pour retrouver le texte
du champ. Même texte complet pour les deux modes, sans changement des regex.

Modèle : `cmarkea/distilcamembert-base-ner`, révision en cache
`e539d952f70088b450c300c28ba455da87f2dc4b`. Transformers 4.57.6,
PyTorch 2.14.0, SentencePiece 0.2.2, Protobuf 7.36.2, CPU.
NER activé explicitement, seuil 0,70, agrégation simple, `HF_HUB_OFFLINE=1`.

| Ligne / donnée | Regex seul | Regex + NER |
|---|---|---|
| 1 Nom | Non détecté | PERSONNE, score 0,9958 |
| 2 Téléphone mobile | TELEPHONE | Identique |
| 3 Téléphone fixe | TELEPHONE | Identique |
| 4 Carte espacée | CARTE_BANCAIRE | Identique |
| 5 Carte compacte | CARTE_BANCAIRE | Identique |
| 6 Adresse | Non détectée | Trois segments LIEU ; numéro de rue encore visible |
| 7 Email | EMAIL | Identique |
| 8 IBAN | IBAN | Identique |
| 9 BIC | Non détecté | Non détecté |
| 10 Identifiant utilisateur | Non détecté | Non détecté |
| 11 Nom d'utilisateur | Non détecté | Non détecté |
| 12 Mot de passe dans le texte | Non détecté | Valeur détectée comme AUTRE, score 0,9834 |
| 13 Sécurité sociale | Mauvaise catégorie CARTE_BANCAIRE | Même erreur |
| 14 Date de naissance | DATE_NAISSANCE | Identique |
| 15 Passeport avec libellé « fictif » | Non détecté | Non détecté |
| 16 Permis | Non détecté | Non détecté |
| 17 IPv4 | ADRESSE_IP | Identique |
| 18 Clé API | Non détectée | Non détectée |
| 19 UUID | Non détecté | Non détecté |

Le NER ajoute cinq entités : une personne, trois lieux, une entité AUTRE.
La sortie de l'adresse conserve le numéro de rue, suivi de trois pseudonymes.
Le score élevé pour le mot de passe ne prouve pas une capacité générale à détecter
les mots de passe : il est classé dans une catégorie générique, pas dans une
catégorie dédiée. L'extension continue d'ignorer les champs de type password ;
ce test porte sur une chaîne située dans un champ texte ordinaire.

Le passeport est manqué car la regex actuelle attend la valeur après « passeport »
et certains séparateurs ; le mot « fictif » intercalé n'est pas prévu. Il n'existe
pas de règle dédiée aux autres catégories non détectées de ce tableau.
La règle de carte accepte une séquence de 13 à 19 chiffres et capture donc le
numéro de sécurité sociale. Le NER ne corrige pas cette priorité regex.

Ces observations concernent ce seul exemple. Les 51 tests unitaires vérifient le
comportement implémenté, pas une couverture universelle des données sensibles.
Aucune correction des catégories manquantes n'a été introduite avant cette mesure.

## Reproduire sans stocker le texte

Depuis la racine du projet, le script `backend/scripts/compare_modes.py` lit le
texte sur l'entrée standard, compare les deux modes et retourne uniquement les
catégories, scores, positions et pseudonymes par ligne. Il n'enregistre aucun texte
et ne lance aucun serveur. Le modèle doit déjà être disponible dans le cache.

PowerShell, depuis la racine du projet :

```powershell
$env:PYTHONIOENCODING = "utf-8"
python backend\scripts\compare_modes.py
```

Saisir les lignes, puis terminer l'entrée par Ctrl+Z et Entrée sous Windows.
Pour l'extension, redémarrer soi-même le backend avec NER activé et vérifier que
le popup indique « Regex + NER ».
