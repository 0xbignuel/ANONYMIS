# Réhydrater une réponse IA

Le serveur `app.context_main:app` propose un parcours local en quatre étapes.
Il ne contacte pas d'IA externe : l'utilisateur envoie lui-même le texte
pseudonymisé. L'extension peut récupérer une réponse sélectionnée ou collée,
puis afficher sa réhydratation dans sa propre fenêtre.

## 1. Pseudonymiser et créer la session

Depuis http://127.0.0.1:8000/docs, ouvrir `POST /api/sessions`.

Chemin API : `/api/sessions`
```json
{"text": "Écris un email à Afi Dossou : afi@example.com."}
```

La réponse contient `session_id`, `anonymized_text`, `expires_in_seconds`,
`entity_count`, `marker_prefix` et `ner_enabled`.
Les marqueurs comportent une partie aléatoire propre à la session, par exemple
`[EMAIL_12ab34cd56ef7890_1]`. Les valeurs originales ne sont pas retournées.
Le pipeline détecte par REGEX + NER, fusionne les candidats et résout leurs
chevauchements, puis Qwen décide KEEP/MASK pour chaque entité fusionnée.
Toutes les catégories REGEX et NER sont présentées au modèle. Seules les
entités décidées MASK entrent dans la correspondance de réhydratation.
Sans filtre activé ou en cas d'échec technique, tous les candidats fusionnés
restent à masquer. La session ne restaure que les entités effectivement remplacées.

**Envoyer uniquement `anonymized_text` à l'IA**, jamais `session_id` ni les
correspondances. Demander à l'IA de conserver les marqueurs exactement.
Le jeton `session_id` est secret : sa possession permet de restaurer les valeurs
de cette session. Le conserver côté client local, pas dans une URL ou des logs.

## 2. Réutiliser la session pour un autre message

Chemin API : `/api/sessions/anonymize`
```json
{"session_id": "REMPLACER_PAR_LE_JETON_RECU", "text": "Relance afi@example.com."}
```

Une valeur identique et du même type garde son marqueur dans la conversation.
Les différences de casse ou d'accents gardent des marqueurs distincts afin de
restaurer la valeur exacte. Fournir du texte original, pas un texte déjà pseudonymisé.

## 3. Restaurer la réponse de l'IA

Chemin API : `/api/rehydrate`
```json
{"session_id": "REMPLACER_PAR_LE_JETON_RECU", "text": "Bonjour [EMAIL_12ab34cd56ef7890_1], voici votre message."}
```

Utiliser le vrai marqueur reçu à l'étape 1. La réponse contient `rehydrated_text`.
Les marqueurs inconnus, modifiés ou provenant d'une autre session restent inchangés.
Le remplacement s'effectue en un seul passage, sans interpréter les valeurs restaurées.
Une réponse IA peut contenir des erreurs : restaurer les noms ne valide pas ses affirmations.

## 4. Fermer la session

Chemin API : `/api/sessions/close`
```json
{"session_id": "REMPLACER_PAR_LE_JETON_RECU"}
```

La table est supprimée du stockage applicatif. Une réhydratation ultérieure
retourne 404. L'expiration est fixe : 30 minutes après création, sans prolongation
par les messages. Une session expirée est refusée immédiatement ; une tâche purge
les tables expirées toutes les 30 secondes, même sans nouvelle requête.
L'arrêt normal du serveur vide aussi les tables. Un redémarrage perd les sessions.

## Documents DOCX et PDF

Le point d'entrée courant `app.context_main:app` crée désormais une session pour
chaque fichier pseudonymisé via `POST /api/files/anonymize`. Le moteur historique
`app.main:app` est inchangé et ne propose pas cette réhydratation documentaire.
Le mode courant REGEX + NER sans LLM fonctionne aussi avec les documents.

Dans le popup :

1. Choisir le document original, puis **Anonymiser et télécharger**.
2. La session apparaît dans **Session pour restaurer un document ou sa réponse IA**.
   Seuls le jeton, le nom du fichier, le préfixe et l'expiration sont conservés
   dans `chrome.storage.session`, jamais les valeurs originales.
3. Envoyer uniquement la copie pseudonymisée à l'IA. Demander des marqueurs intacts.
4. Pour une réponse texte : la coller dans la zone de réhydratation, sélectionner
   la session du document et cliquer sur **Réhydrater la réponse**.
5. Pour une réponse fichier : choisir ce DOCX/PDF puis cliquer sur
   **Réhydrater et télécharger le fichier choisi**, avec la même session sélectionnée.
6. **Effacer la session de document sélectionnée** ferme la session dans le moteur
   puis oublie son jeton dans l'extension. Sans moteur disponible, réessayer ou
   attendre l'expiration fixe, au plus tard 30 minutes après création.

Chaque document crée une session distincte. Une session provenant d'un autre
document ne restaure pas les marqueurs inconnus. Une réponse mêlant plusieurs
sessions doit être traitée séparément ; ne pas choisir une session au hasard.
La fermeture du popup n'efface pas les sessions stockées ; un redémarrage du
moteur les perd. Les noms de fichiers affichés restent locaux dans l'extension.

### Contrat API

Les deux opérations utilisent le même endpoint multipart, limité à 10 Mo :

| Champ | Pseudonymisation | Réhydratation |
|---|---|---|
| `file` | fichier DOCX/PDF original | fichier DOCX/PDF avec marqueurs |
| `operation` | `anonymize` (défaut) | `rehydrate` |
| `session_id` | non fourni, nouvelle session | jeton de la session d'origine |

La réponse binaire contient `Content-Disposition`, `X-Anonymis-Entity-Count`,
`X-Anonymis-Warnings`, `X-Anonymis-Session-Id`, `X-Anonymis-Marker-Prefix` et
`X-Anonymis-Expires-In`. Ces en-têtes sont accessibles à l'extension autorisée.
Ne pas copier le jeton dans l'IA ou le document. Un échec de traitement supprime
la nouvelle session partiellement constituée. La restauration n'appelle ni
détecteur ni LLM : elle remplace seulement les marqueurs reconnus de la session.

### Formats et limites

- DOCX : texte des paragraphes, tableaux, en-têtes, pieds de page et notes,
  y compris un marqueur réparti entre plusieurs runs. La structure du document
  est conservée ; des remplacements longs peuvent modifier les retours à la ligne.
- PDF : reconstruction du texte paginé, avec marqueurs lisibles. La mise en page
  d'origine, les images, annotations et formulaires ne sont pas conservés.
  Les scans sans couche texte restent refusés ; aucun OCR n'est ajouté.
- La réhydratation restitue les valeurs remplacées, pas les métadonnées supprimées
  ni une copie binaire de l'original. Conserver les originaux séparément.
- Les marqueurs valides mais inconnus sont conservés avec un avertissement.
  Un marqueur malformé n'est pas interprété. Aucun nom ni contact n'est deviné.
- Les fichiers créés avant cette fonction, sans session et avec `[EMAIL_1]`,
  ne peuvent pas être restaurés après coup.
- Téléchargement local uniquement ; aucune valeur restaurée n'est renvoyée au
  script de la page IA.

### Vérifications documentaires du 28 octobre 2026

328 tests backend et 22 tests extension réussis. Couverture : aller-retour DOCX,
paragraphes répétés, tableaux, en-têtes, absence de récursion, fermeture/isolation
des sessions, PDF multipage avec 105 marqueurs, enregistrement de session dans
le popup, restauration de fichier et réponse texte sans onglet IA.

Essais HTTP avec vrai NER et LLM désactivé : DOCX et PDF pseudonymisés puis
réhydratés ; une réponse texte liée à chacun est restaurée ; sessions fermées.
Rapport sans données originales : `docs/experiments/DOCUMENT_REHYDRATION_20261028.json`.
Les PDF de test reconstruits ont été rendus et inspectés visuellement.
Le rendu Word n'a pas pu être exécuté (`pdf2image` absent) : validation DOCX
structurelle et textuelle seulement. Le parcours visuel du popup reste non vérifié.

## Limites

- Stockage en mémoire du processus uniquement, sans fichier ni base de données.
  Cela ne garantit pas un effacement physique de la RAM ou l'absence de pagination Windows.
- Lancer un seul processus Uvicorn ; les tables ne sont pas partagées entre workers.
- Maximum : 128 sessions, 1 000 correspondances et 200 000 caractères originaux
  cumulés par session. Les erreurs de capacité ne suppriment pas les correspondances existantes.
- Ces routes sont destinées au serveur local sur `127.0.0.1` ; elles ne constituent
  pas un service multiutilisateur exposable sur Internet.
- `/api/anonymize` ne crée pas de table de réhydratation. Les fichiers utilisent
  le parcours avec session uniquement dans `app.context_main:app`.
- Aucune garantie d'anonymat : les informations non détectées et le contexte
  peuvent encore identifier une personne.

## Vérification

Les tests vérifient le parcours API avec une réponse IA simulée, l'isolation,
l'expiration, la fermeture, les limites, les marqueurs inconnus et la restauration exacte.
Ils n'évaluent pas la fidélité des marqueurs chez un fournisseur d'IA externe.

Vérification initiale, avant la correction de l'ordre du pipeline : 250 tests backend réussis. Un parcours HTTP réel avec
REGEX + NER + Qwen a remplacé un nom et un email, puis restauré exactement le
texte d'une réponse IA simulée, accents compris. La fermeture puis le refus
d'accès à la session (404) ont également été vérifiés.

Après correction, les 314 tests backend passent. Un test API vérifie qu'un
email KEEP reste visible et n'entre pas dans la table, tandis qu'un email MASK
est remplacé et réhydraté exactement. Le serveur redémarré a aussi passé les
parcours HTTP réels correspondants avec Qwen. Un redémarrage efface les tables :
dans l'extension, effacer les sessions de l'onglet avant de recommencer un essai.

Chemin : racine `anonymis/`
```powershell
.venv\Scripts\python.exe -m pytest backend/tests -q
```
