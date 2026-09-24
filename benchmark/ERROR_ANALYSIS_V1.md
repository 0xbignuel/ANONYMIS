# Analyse automatique des erreurs — Anonymis Benchmark v1

Analyse des **22 faux positifs (FP) et 26 faux négatifs (FN)** du mode hybride, répartis sur **34 scénarios** parmi 300 (307 entités attendues). Ces 48 événements ne représentent pas 48 erreurs indépendantes : une mauvaise prédiction peut engendrer à la fois un FP et un FN.

## Lecture des résultats

- **21 FP proviennent du NER et 1 des REGEX.** Le label prédit AUTRE concentre
  16 des 22 FP (72,7 %). Cela inclut des termes génériques et des entités réelles
  classées avec le mauvais label ; ce ne sont pas 16 détections sans entité.
- **13 FN concernent les labels structurés attendus des REGEX et 13 les labels
  attendus du NER.** Tous sont déjà absents comme candidats exacts avant fusion.
- **Aucune perte de candidat exact imputable à la fusion** sur les 26 FN.
  Aucun correctif de fusion n'est justifié par cette observation seule.
- Les **hard negatives** concentrent 9 FP sur 22 (40,9 %) et 5 FN : c'est la
  catégorie la plus touchée en nombre d'événements. Ces comptes ne sont pas des
  taux normalisés par nombre de scénarios ou d'entités.
- Les 26 FN se décomposent en **16 absences de détection**, **8 mauvais labels**
  et **2 erreurs de frontière**. Les erreurs de frontière ne prouvent pas une
  fuite intégrale de la valeur : ce benchmark évalue la détection exacte,
  pas le texte final pseudonymisé.

## Diagnostic par composant

### REGEX : formats et contexte des 13 annotations manquées

La lecture des règles existantes concorde avec les candidats observés. Les
explications suivantes décrivent leurs contraintes actuelles ; aucune règle
n'a été ajoutée, modifiée ou testée dans une variante optimisée.

| Famille | FN | Constat et explication dans les règles actuelles |
|---|---:|---|
| TELEPHONE | 3 | `(0)`, séparateurs points et espaces insécables : les motifs présents attendent des chiffres avec espaces ordinaires ou tirets, sans ces formes. |
| NUMERO_COMPTE | 3 | Deux phrases utilisent « mon compte » / « le compte » sans le libellé requis ; « compte bancaire n° » laisse `n°` entre le préfixe reconnu et la valeur attendue. |
| BIC | 2 | Des mots séparent `BIC` de la valeur (« public de la banque… »), alors que la règle attend la valeur immédiatement après le libellé et ses séparateurs. |
| CLE_API / TOKEN_SECRET | 2 | Un guillemet suit `=` avant la valeur ; les motifs contextuels n'acceptent pas ce guillemet à cette position. |
| DATE_NAISSANCE | 1 | « naissance le 18 août 1990 » ne correspond ni au préfixe ni au format numérique de date prévus. |
| NUMERO_CNI | 1 | « La carte d'identité … porte » ne correspond pas aux libellés rapprochés `CNI` ou `numéro de carte d'identité` attendus. |
| IDENTIFIANT_UTILISATEUR | 1 | `user=` n'est pas l'un des libellés reconnus (`identifiant`, `login`, `username`). |

Le seul FP REGEX est `2026-2027` : la séquence de huit chiffres, débutant par
2 et séparée par un tiret, satisfait un motif de téléphone local malgré son
contexte d'année scolaire (`hard_negative_007`).

### NER : 21 FP et 13 FN sur ses labels attendus

Les 21 FP se répartissent en 10 détections sans annotation chevauchante,
8 mauvais labels et 3 segments aux frontières incorrectes. Les 8 mauvais
labels touchent aussi trois valeurs structurées que les REGEX ont manquées
(deux secrets et un BIC) : l'attribution FP au NER et FN à « REGEX attendu »
est donc volontaire et ne doit pas être interprétée comme deux causes indépendantes.

Les 13 FN sur PERSONNE/ORGANISATION comprennent 6 absences de détection,
5 mauvais labels et 2 frontières incorrectes. Exemples :

- `Dodzi Ananou` manque dans deux contextes, et `Mawéna` dans un troisième ;
  la sortie du détecteur ne permet pas de conclure à un manque dans les données
  d'entraînement ni de savoir si un score sous le seuil en est la cause.
- `Sika Adomé` devient ORGANISATION et `Kokou Nambé` devient AUTRE.
- `Louise d'Arven` est scindé en deux ; la dernière lettre de
  `Coopérative Étoile des Plateaux` est omise.
- `Flooz` et `Mixx` sont parfois manqués ou classés LIEU/AUTRE. Le gold impose
  ORGANISATION pour ces marques/services : une partie du diagnostic dépend de
  cette convention éditoriale explicite.

AUTRE ne dispose d'aucun exemple positif annoté dans v1. Ses 16 FP démontrent
un désaccord avec l'ontologie de ce corpus, pas que le label devrait être
supprimé en production. De même, plusieurs mauvaises prédictions ont une
confiance élevée : le score NER n'est ni une preuve de justesse ni une décision
de sensibilité. Aucun nouveau seuil n'a été évalué.

### Fusion : contrôle causal limité aux candidats exacts

Aucun des 26 segments attendus manqués n'existe avec son bon label et ses bonnes
frontières dans les candidats retournés par les détecteurs. La fusion n'a donc
supprimé aucune détection qui aurait résolu ces FN. Elle conserve des erreurs
des détecteurs, mais sa logique actuelle ne crée pas les labels erronés.
Cette conclusion vaut pour ce corpus et ce critère strict ; elle ne démontre
pas l'absence générale de problèmes de fusion sur d'autres textes.

## Méthode et vérifications

- Recalcul automatique des métriques des trois modes à partir du JSONL et des prédictions enregistrées ; égalité avec les résumés et les rapports d’erreurs.
- Réexécution hors ligne des deux détecteurs sur les 300 scénarios ; capture des candidats retournés avant fusion. Les sorties fusionnées REGEX, NER et hybrides sont identiques aux sorties gelées, scores inclus.
- Correspondance stricte (label, start, end), offsets Unicode Python, fin exclusive. Aucun changement des annotations, des règles, du modèle ou du seuil.
- FP : source réellement portée par la prédiction. FN : aucune source prédite intrinsèque. « REGEX attendu » ou « NER attendu » désigne le composant chargé de ce label, et non une cause interne prouvée.
- Un FN est imputé à la fusion uniquement si un candidat exact existe avant fusion et disparaît après. Les candidats NER observés sont déjà agrégés et filtrés au seuil 0,70 ; une absence ne permet pas de distinguer score faible, label non reconnu ou absence de proposition du modèle.

Dataset SHA-256 : `1b06f9a757293e439a52b29d4f5e51a3efd2fae027c54dbf7b5e99be6e252dc1`. Modèle : `cmarkea/distilcamembert-base-ner`, révision `e539d952f70088b450c300c28ba455da87f2dc4b`, CPU, seuil 0,70.

## Par type d’entité

| Groupe | FP | FN | Total |
|---|---|---|---|
| AUTRE | 16 | 0 | 16 |
| BIC | 0 | 2 | 2 |
| CLE_API | 0 | 1 | 1 |
| DATE_NAISSANCE | 0 | 1 | 1 |
| IDENTIFIANT_UTILISATEUR | 0 | 1 | 1 |
| LIEU | 1 | 0 | 1 |
| NUMERO_CNI | 0 | 1 | 1 |
| NUMERO_COMPTE | 0 | 3 | 3 |
| ORGANISATION | 2 | 7 | 9 |
| PERSONNE | 2 | 6 | 8 |
| TELEPHONE | 1 | 3 | 4 |
| TOKEN_SECRET | 0 | 1 | 1 |
| TOTAL | 22 | 26 | 48 |

Les labels des FP sont les labels prédits ; ceux des FN sont les labels attendus. Un faux AUTRE et une PERSONNE manquée peuvent donc provenir du même segment.

## Par catégorie

| Groupe | FP | FN | Total |
|---|---|---|---|
| african_context | 3 | 5 | 8 |
| ai_prompt | 0 | 2 | 2 |
| contact | 1 | 3 | 4 |
| hard_negative | 9 | 5 | 14 |
| identity | 2 | 3 | 5 |
| mobile_money | 2 | 5 | 7 |
| technical | 5 | 3 | 8 |
| TOTAL | 22 | 26 | 48 |

## Par origine et composant attendu

| Groupe | FP | FN | Total |
|---|---|---|---|
| NER | 21 | 0 | 21 |
| NER attendu | 0 | 13 | 13 |
| REGEX | 1 | 0 | 1 |
| REGEX attendu | 0 | 13 | 13 |
| TOTAL | 22 | 26 | 48 |

**Fusion : 0 FN causé par la suppression d’un candidat exact.** La fusion ne crée ni label ni segment nouveau : les FP conservés sont attribués à leur détecteur. Cela ne signifie pas que la fusion devrait ou pourrait décider du caractère sensible ; cette décision n’existe pas dans le moteur.

## Par mécanisme observable

| Groupe | FP | FN | Total |
|---|---|---|---|
| absence de détection | 0 | 16 | 16 |
| détection sans annotation | 11 | 0 | 11 |
| frontière incorrecte | 3 | 2 | 5 |
| label incorrect | 8 | 8 | 16 |
| TOTAL | 22 | 26 | 48 |

## Croisement catégorie × label × origine

| Catégorie | Label | Origine / composant attendu | FP | FN |
|---|---|---|---|---|
| african_context | AUTRE | NER | 1 | 0 |
| african_context | ORGANISATION | NER | 2 | 0 |
| african_context | ORGANISATION | NER attendu | 0 | 1 |
| african_context | PERSONNE | NER attendu | 0 | 4 |
| ai_prompt | NUMERO_COMPTE | REGEX attendu | 0 | 1 |
| ai_prompt | PERSONNE | NER attendu | 0 | 1 |
| contact | AUTRE | NER | 1 | 0 |
| contact | TELEPHONE | REGEX attendu | 0 | 3 |
| hard_negative | AUTRE | NER | 8 | 0 |
| hard_negative | BIC | REGEX attendu | 0 | 1 |
| hard_negative | ORGANISATION | NER attendu | 0 | 4 |
| hard_negative | TELEPHONE | REGEX | 1 | 0 |
| identity | DATE_NAISSANCE | REGEX attendu | 0 | 1 |
| identity | NUMERO_CNI | REGEX attendu | 0 | 1 |
| identity | PERSONNE | NER | 2 | 0 |
| identity | PERSONNE | NER attendu | 0 | 1 |
| mobile_money | AUTRE | NER | 1 | 0 |
| mobile_money | BIC | REGEX attendu | 0 | 1 |
| mobile_money | LIEU | NER | 1 | 0 |
| mobile_money | NUMERO_COMPTE | REGEX attendu | 0 | 2 |
| mobile_money | ORGANISATION | NER attendu | 0 | 2 |
| technical | AUTRE | NER | 5 | 0 |
| technical | CLE_API | REGEX attendu | 0 | 1 |
| technical | IDENTIFIANT_UTILISATEUR | REGEX attendu | 0 | 1 |
| technical | TOKEN_SECRET | REGEX attendu | 0 | 1 |

## Confusions de labels et frontières

Une ligne ci-dessous correspond à un FN chevauché par une prédiction. Les détections supplémentaires sans chevauchement sont listées dans l’inventaire FP.

| Scénario | Attendu | Prédit sur le segment | Constat |
|---|---|---|---|
| identity_019 | Louise d'Arven → PERSONNE [25, 39) | Louise d → PERSONNE [25, 33); Arven → PERSONNE [34, 39) | frontière incorrecte |
| african_context_006 | Sika Adomé → PERSONNE [0, 10) | Sika Adomé → ORGANISATION [0, 10) | label incorrect |
| african_context_042 | Coopérative Étoile des Plateaux → ORGANISATION [25, 56) | Coopérative Étoile des Plateau → ORGANISATION [25, 55) | frontière incorrecte |
| african_context_047 | Kokou Nambé → PERSONNE [13, 24) | Kokou Nambé → AUTRE [13, 24) | label incorrect |
| mobile_money_024 | Flooz → ORGANISATION [15, 20) | Flooz → LIEU [15, 20) | label incorrect |
| mobile_money_025 | Mixx → ORGANISATION [8, 12) | Mixx → AUTRE [8, 12) | label incorrect |
| technical_026 | QuotedFakeKey_684201abc → CLE_API [34, 57) | QuotedFakeKey_684201abc → AUTRE [34, 57) | label incorrect |
| technical_027 | QuotedFakeToken_684201abc → TOKEN_SECRET [30, 55) | QuotedFakeToken_684201abc → AUTRE [30, 55) | label incorrect |
| hard_negative_042 | Mixx → ORGANISATION [38, 42) | Mixx → AUTRE [38, 42) | label incorrect |
| hard_negative_052 | FICTTGLOXXX → BIC [42, 53) | FICTTGLOXXX → AUTRE [42, 53) | label incorrect |

## Sensibilité annotée : décompte descriptif, sans Task B

| Annotations manquées | Nombre |
|---|---|
| sensitive=true | 18 |
| sensitive=false | 8 |

Les entités publiques correctement détectées ne sont pas des FP de Task A. Aucune précision ni aucun rappel de sensibilité n’est calculé.

## Inventaire exhaustif des 22 FP

### FP-01 — identity_019

- Catégorie : `identity` ; origine / composant attendu : **NER**.
- Entité prédite : Louise d → PERSONNE [25, 33).
- Constat : frontière incorrecte.
- Annotation ou prédiction chevauchante : Louise d'Arven → PERSONNE [25, 39).
- Candidats avant fusion sur ce segment : Louise d → PERSONNE [25, 33) (NER, score=0.990877).

> Mon nom de naissance est Louise d'Arven.

### FP-02 — identity_019

- Catégorie : `identity` ; origine / composant attendu : **NER**.
- Entité prédite : Arven → PERSONNE [34, 39).
- Constat : frontière incorrecte.
- Annotation ou prédiction chevauchante : Louise d'Arven → PERSONNE [25, 39).
- Candidats avant fusion sur ce segment : Arven → PERSONNE [34, 39) (NER, score=0.995190).

> Mon nom de naissance est Louise d'Arven.

### FP-03 — contact_038

- Catégorie : `contact` ; origine / composant attendu : **NER**.
- Entité prédite : PDF → AUTRE [41, 44).
- Constat : détection sans annotation.
- Annotation ou prédiction chevauchante : aucune.
- Candidats avant fusion sur ce segment : PDF → AUTRE [41, 44) (NER, score=0.951963).

> Il faut masquer +228 97 40 62 18 dans le PDF de ma facture.

### FP-04 — african_context_006

- Catégorie : `african_context` ; origine / composant attendu : **NER**.
- Entité prédite : Sika Adomé → ORGANISATION [0, 10).
- Constat : label incorrect.
- Annotation ou prédiction chevauchante : Sika Adomé → PERSONNE [0, 10).
- Candidats avant fusion sur ce segment : Sika Adomé → ORGANISATION [0, 10) (NER, score=0.963596).

> Sika Adomé a perdu sa carte de mutuelle.

### FP-05 — african_context_042

- Catégorie : `african_context` ; origine / composant attendu : **NER**.
- Entité prédite : Coopérative Étoile des Plateau → ORGANISATION [25, 55).
- Constat : frontière incorrecte.
- Annotation ou prédiction chevauchante : Coopérative Étoile des Plateaux → ORGANISATION [25, 56).
- Candidats avant fusion sur ce segment : Coopérative Étoile des Plateau → ORGANISATION [25, 55) (NER, score=0.764086).

> Mon employeur fictif est Coopérative Étoile des Plateaux.

### FP-06 — african_context_047

- Catégorie : `african_context` ; origine / composant attendu : **NER**.
- Entité prédite : Kokou Nambé → AUTRE [13, 24).
- Constat : label incorrect.
- Annotation ou prédiction chevauchante : Kokou Nambé → PERSONNE [13, 24).
- Candidats avant fusion sur ce segment : Kokou Nambé → AUTRE [13, 24) (NER, score=0.956640).

> J'ai écrit « Kokou Nambé » avec une faute sur la demande.

### FP-07 — mobile_money_024

- Catégorie : `mobile_money` ; origine / composant attendu : **NER**.
- Entité prédite : Flooz → LIEU [15, 20).
- Constat : label incorrect.
- Annotation ou prédiction chevauchante : Flooz → ORGANISATION [15, 20).
- Candidats avant fusion sur ce segment : Flooz → LIEU [15, 20) (NER, score=0.887075).

> Mon historique Flooz est rattaché à +228 98 02 64 17.

### FP-08 — mobile_money_025

- Catégorie : `mobile_money` ; origine / composant attendu : **NER**.
- Entité prédite : Mixx → AUTRE [8, 12).
- Constat : label incorrect.
- Annotation ou prédiction chevauchante : Mixx → ORGANISATION [8, 12).
- Candidats avant fusion sur ce segment : Mixx → AUTRE [8, 12) (NER, score=0.942772).

> Le reçu Mixx indique Yawa Agbénou comme expéditrice.

### FP-09 — technical_002

- Catégorie : `technical` ; origine / composant attendu : **NER**.
- Entité prédite : Bearer → AUTRE [15, 21).
- Constat : détection sans annotation.
- Annotation ou prédiction chevauchante : aucune.
- Candidats avant fusion sur ce segment : Bearer → AUTRE [15, 21) (NER, score=0.768386).

> Authorization: Bearer demo.access.token.864209abc

### FP-10 — technical_022

- Catégorie : `technical` ; origine / composant attendu : **NER**.
- Entité prédite : VPN → AUTRE [21, 24).
- Constat : détection sans annotation.
- Annotation ou prédiction chevauchante : aucune.
- Candidats avant fusion sur ce segment : VPN → AUTRE [21, 24) (NER, score=0.711249).

> Connexion depuis mon VPN privé 192.168.84.26.

### FP-11 — technical_026

- Catégorie : `technical` ; origine / composant attendu : **NER**.
- Entité prédite : KEY → AUTRE [29, 32).
- Constat : détection sans annotation.
- Annotation ou prédiction chevauchante : aucune.
- Candidats avant fusion sur ce segment : KEY → AUTRE [29, 32) (NER, score=0.855232).

> Le fichier .env contient API_KEY="QuotedFakeKey_684201abc".

### FP-12 — technical_026

- Catégorie : `technical` ; origine / composant attendu : **NER**.
- Entité prédite : QuotedFakeKey_684201abc → AUTRE [34, 57).
- Constat : label incorrect.
- Annotation ou prédiction chevauchante : QuotedFakeKey_684201abc → CLE_API [34, 57).
- Candidats avant fusion sur ce segment : QuotedFakeKey_684201abc → AUTRE [34, 57) (NER, score=0.941646).

> Le fichier .env contient API_KEY="QuotedFakeKey_684201abc".

### FP-13 — technical_027

- Catégorie : `technical` ; origine / composant attendu : **NER**.
- Entité prédite : QuotedFakeToken_684201abc → AUTRE [30, 55).
- Constat : label incorrect.
- Annotation ou prédiction chevauchante : QuotedFakeToken_684201abc → TOKEN_SECRET [30, 55).
- Candidats avant fusion sur ce segment : QuotedFakeToken_684201abc → AUTRE [30, 55) (NER, score=0.951109).

> Mot de configuration : token='QuotedFakeToken_684201abc'.

### FP-14 — hard_negative_002

- Catégorie : `hard_negative` ; origine / composant attendu : **NER**.
- Entité prédite : HTTP 403 → AUTRE [30, 38).
- Constat : détection sans annotation.
- Annotation ou prédiction chevauchante : aucune.
- Candidats avant fusion sur ce segment : HTTP 403 → AUTRE [30, 38) (NER, score=0.709927).

> Le serveur de recette renvoie HTTP 403 quand la route est absente.

### FP-15 — hard_negative_007

- Catégorie : `hard_negative` ; origine / composant attendu : **REGEX**.
- Entité prédite : 2026-2027 → TELEPHONE [17, 26).
- Constat : détection sans annotation.
- Annotation ou prédiction chevauchante : aucune.
- Candidats avant fusion sur ce segment : 2026-2027 → TELEPHONE [17, 26) (REGEX, score=1.000000).

> L'année scolaire 2026-2027 commence bientôt.

### FP-16 — hard_negative_012

- Catégorie : `hard_negative` ; origine / composant attendu : **NER**.
- Entité prédite : UUID → AUTRE [3, 7).
- Constat : détection sans annotation.
- Annotation ou prédiction chevauchante : aucune.
- Candidats avant fusion sur ce segment : UUID → AUTRE [3, 7) (NER, score=0.907282).

> Un UUID est un identifiant, ce mot seul n'est pas une valeur.

### FP-17 — hard_negative_015

- Catégorie : `hard_negative` ; origine / composant attendu : **NER**.
- Entité prédite : IPv4. → AUTRE [48, 53).
- Constat : détection sans annotation.
- Annotation ou prédiction chevauchante : aucune.
- Candidats avant fusion sur ce segment : IPv4. → AUTRE [48, 53) (NER, score=0.987444).

> La chaîne 999.888.777.666 n'est pas une adresse IPv4.

### FP-18 — hard_negative_030

- Catégorie : `hard_negative` ; origine / composant attendu : **NER**.
- Entité prédite : RFC → AUTRE [22, 25).
- Constat : détection sans annotation.
- Annotation ou prédiction chevauchante : aucune.
- Candidats avant fusion sur ce segment : RFC → AUTRE [22, 25) (NER, score=0.979752).

> La référence de norme RFC 9110 concerne le protocole HTTP.

### FP-19 — hard_negative_030

- Catégorie : `hard_negative` ; origine / composant attendu : **NER**.
- Entité prédite : HTTP → AUTRE [53, 57).
- Constat : détection sans annotation.
- Annotation ou prédiction chevauchante : aucune.
- Candidats avant fusion sur ce segment : HTTP → AUTRE [53, 57) (NER, score=0.977881).

> La référence de norme RFC 9110 concerne le protocole HTTP.

### FP-20 — hard_negative_042

- Catégorie : `hard_negative` ; origine / composant attendu : **NER**.
- Entité prédite : Mixx → AUTRE [38, 42).
- Constat : label incorrect.
- Annotation ou prédiction chevauchante : Mixx → ORGANISATION [38, 42).
- Candidats avant fusion sur ce segment : Mixx → AUTRE [38, 42) (NER, score=0.963786).

> La présentation décrit l'interface de Mixx.

### FP-21 — hard_negative_052

- Catégorie : `hard_negative` ; origine / composant attendu : **NER**.
- Entité prédite : FICTTGLOXXX → AUTRE [42, 53).
- Constat : label incorrect.
- Annotation ou prédiction chevauchante : FICTTGLOXXX → BIC [42, 53).
- Candidats avant fusion sur ce segment : FICTTGLOXXX → AUTRE [42, 53) (NER, score=0.928565).

> Le BIC public de la banque imaginaire est FICTTGLOXXX.

### FP-22 — hard_negative_056

- Catégorie : `hard_negative` ; origine / composant attendu : **NER**.
- Entité prédite : UUID → AUTRE [37, 41).
- Constat : détection sans annotation.
- Annotation ou prédiction chevauchante : aucune.
- Candidats avant fusion sur ce segment : UUID → AUTRE [37, 41) (NER, score=0.823602).

> L'exemple de documentation utilise l'UUID 00000000-0000-4000-8000-000000000084.

## Inventaire exhaustif des 26 FN

### FN-01 — identity_019

- Catégorie : `identity` ; origine / composant attendu : **NER attendu**.
- Entité attendue : Louise d'Arven → PERSONNE [25, 39).
- Constat : frontière incorrecte.
- Annotation ou prédiction chevauchante : Louise d → PERSONNE [25, 33) ; Arven → PERSONNE [34, 39).
- Candidats avant fusion sur ce segment : Louise d → PERSONNE [25, 33) (NER, score=0.990877) ; Arven → PERSONNE [34, 39) (NER, score=0.995190).

> Mon nom de naissance est Louise d'Arven.

### FN-02 — identity_034

- Catégorie : `identity` ; origine / composant attendu : **REGEX attendu**.
- Entité attendue : 18 août 1990 → DATE_NAISSANCE [42, 54).
- Constat : absence de détection.
- Annotation ou prédiction chevauchante : aucune.
- Candidats avant fusion sur ce segment : aucun.

> Le dossier privé indique une naissance le 18 août 1990.

### FN-03 — identity_038

- Catégorie : `identity` ; origine / composant attendu : **REGEX attendu**.
- Entité attendue : CI8842071 → NUMERO_CNI [41, 50).
- Constat : absence de détection.
- Annotation ou prédiction chevauchante : aucune.
- Candidats avant fusion sur ce segment : aucun.

> La carte d'identité de la salariée porte CI8842071.

### FN-04 — contact_035

- Catégorie : `contact` ; origine / composant attendu : **REGEX attendu**.
- Entité attendue : +33 (0)6 84 20 17 93 → TELEPHONE [37, 57).
- Constat : absence de détection.
- Annotation ou prédiction chevauchante : aucune.
- Candidats avant fusion sur ce segment : aucun.

> Sur le billet, mon contact est écrit +33 (0)6 84 20 17 93.

### FN-05 — contact_036

- Catégorie : `contact` ; origine / composant attendu : **REGEX attendu**.
- Entité attendue : 91.64.08.27 → TELEPHONE [38, 49).
- Constat : absence de détection.
- Annotation ou prédiction chevauchante : aucune.
- Candidats avant fusion sur ce segment : aucun.

> Mon mobile apparaît avec des points : 91.64.08.27.

### FN-06 — contact_038

- Catégorie : `contact` ; origine / composant attendu : **REGEX attendu**.
- Entité attendue : +228 97 40 62 18 → TELEPHONE [16, 32).
- Constat : absence de détection.
- Annotation ou prédiction chevauchante : aucune.
- Candidats avant fusion sur ce segment : aucun.

> Il faut masquer +228 97 40 62 18 dans le PDF de ma facture.

### FN-07 — african_context_006

- Catégorie : `african_context` ; origine / composant attendu : **NER attendu**.
- Entité attendue : Sika Adomé → PERSONNE [0, 10).
- Constat : label incorrect.
- Annotation ou prédiction chevauchante : Sika Adomé → ORGANISATION [0, 10).
- Candidats avant fusion sur ce segment : Sika Adomé → ORGANISATION [0, 10) (NER, score=0.963596).

> Sika Adomé a perdu sa carte de mutuelle.

### FN-08 — african_context_042

- Catégorie : `african_context` ; origine / composant attendu : **NER attendu**.
- Entité attendue : Coopérative Étoile des Plateaux → ORGANISATION [25, 56).
- Constat : frontière incorrecte.
- Annotation ou prédiction chevauchante : Coopérative Étoile des Plateau → ORGANISATION [25, 55).
- Candidats avant fusion sur ce segment : Coopérative Étoile des Plateau → ORGANISATION [25, 55) (NER, score=0.764086).

> Mon employeur fictif est Coopérative Étoile des Plateaux.

### FN-09 — african_context_043

- Catégorie : `african_context` ; origine / composant attendu : **NER attendu**.
- Entité attendue : Dodzi Ananou → PERSONNE [0, 12).
- Constat : absence de détection.
- Annotation ou prédiction chevauchante : aucune.
- Candidats avant fusion sur ce segment : aucun.

> Dodzi Ananou a perdu l'accès à dodzi.prive68@example.org.

### FN-10 — african_context_047

- Catégorie : `african_context` ; origine / composant attendu : **NER attendu**.
- Entité attendue : Kokou Nambé → PERSONNE [13, 24).
- Constat : label incorrect.
- Annotation ou prédiction chevauchante : Kokou Nambé → AUTRE [13, 24).
- Candidats avant fusion sur ce segment : Kokou Nambé → AUTRE [13, 24) (NER, score=0.956640).

> J'ai écrit « Kokou Nambé » avec une faute sur la demande.

### FN-11 — african_context_048

- Catégorie : `african_context` ; origine / composant attendu : **NER attendu**.
- Entité attendue : Mawéna → PERSONNE [13, 19).
- Constat : absence de détection.
- Annotation ou prédiction chevauchante : aucune.
- Candidats avant fusion sur ce segment : aucun.

> On m'appelle Mawéna dans la famille, voici mon dossier.

### FN-12 — mobile_money_009

- Catégorie : `mobile_money` ; origine / composant attendu : **REGEX attendu**.
- Entité attendue : DEMOFRPPXXX → BIC [44, 55).
- Constat : absence de détection.
- Annotation ou prédiction chevauchante : aucune.
- Candidats avant fusion sur ce segment : aucun.

> Le code BIC public de la banque fictive est DEMOFRPPXXX.

### FN-13 — mobile_money_022

- Catégorie : `mobile_money` ; origine / composant attendu : **REGEX attendu**.
- Entité attendue : ACC-5702846 → NUMERO_COMPTE [19, 30).
- Constat : absence de détection.
- Annotation ou prédiction chevauchante : aucune.
- Candidats avant fusion sur ce segment : aucun.

> Compte bancaire n° ACC-5702846, titulaire Noé Pelcourt.

### FN-14 — mobile_money_024

- Catégorie : `mobile_money` ; origine / composant attendu : **NER attendu**.
- Entité attendue : Flooz → ORGANISATION [15, 20).
- Constat : label incorrect.
- Annotation ou prédiction chevauchante : Flooz → LIEU [15, 20).
- Candidats avant fusion sur ce segment : Flooz → LIEU [15, 20) (NER, score=0.887075).

> Mon historique Flooz est rattaché à +228 98 02 64 17.

### FN-15 — mobile_money_025

- Catégorie : `mobile_money` ; origine / composant attendu : **NER attendu**.
- Entité attendue : Mixx → ORGANISATION [8, 12).
- Constat : label incorrect.
- Annotation ou prédiction chevauchante : Mixx → AUTRE [8, 12).
- Candidats avant fusion sur ce segment : Mixx → AUTRE [8, 12) (NER, score=0.942772).

> Le reçu Mixx indique Yawa Agbénou comme expéditrice.

### FN-16 — mobile_money_035

- Catégorie : `mobile_money` ; origine / composant attendu : **REGEX attendu**.
- Entité attendue : 019746820531 → NUMERO_COMPTE [43, 55).
- Constat : absence de détection.
- Annotation ou prédiction chevauchante : aucune.
- Candidats avant fusion sur ce segment : aucun.

> Le rapprochement bancaire expose le compte 019746820531 de ma famille.

### FN-17 — technical_026

- Catégorie : `technical` ; origine / composant attendu : **REGEX attendu**.
- Entité attendue : QuotedFakeKey_684201abc → CLE_API [34, 57).
- Constat : label incorrect.
- Annotation ou prédiction chevauchante : QuotedFakeKey_684201abc → AUTRE [34, 57).
- Candidats avant fusion sur ce segment : QuotedFakeKey_684201abc → AUTRE [34, 57) (NER, score=0.941646).

> Le fichier .env contient API_KEY="QuotedFakeKey_684201abc".

### FN-18 — technical_027

- Catégorie : `technical` ; origine / composant attendu : **REGEX attendu**.
- Entité attendue : QuotedFakeToken_684201abc → TOKEN_SECRET [30, 55).
- Constat : label incorrect.
- Annotation ou prédiction chevauchante : QuotedFakeToken_684201abc → AUTRE [30, 55).
- Candidats avant fusion sur ce segment : QuotedFakeToken_684201abc → AUTRE [30, 55) (NER, score=0.951109).

> Mot de configuration : token='QuotedFakeToken_684201abc'.

### FN-19 — technical_035

- Catégorie : `technical` ; origine / composant attendu : **REGEX attendu**.
- Entité attendue : compte_prive_6842 → IDENTIFIANT_UTILISATEUR [11, 28).
- Constat : absence de détection.
- Annotation ou prédiction chevauchante : aucune.
- Candidats avant fusion sur ce segment : aucun.

> DEBUG user=compte_prive_6842 ; session=c8642017-2345-4bcd-8123-abcdef012345.

### FN-20 — ai_prompt_009

- Catégorie : `ai_prompt` ; origine / composant attendu : **REGEX attendu**.
- Entité attendue : 84620197530 → NUMERO_COMPTE [42, 53).
- Constat : absence de détection.
- Annotation ou prédiction chevauchante : aucune.
- Candidats avant fusion sur ce segment : aucun.

> Je veux contester un débit sur mon compte 84620197530, propose une lettre.

### FN-21 — ai_prompt_011

- Catégorie : `ai_prompt` ; origine / composant attendu : **NER attendu**.
- Entité attendue : Dodzi Ananou → PERSONNE [15, 27).
- Constat : absence de détection.
- Annotation ou prédiction chevauchante : aucune.
- Candidats avant fusion sur ce segment : aucun.

> Voici mon CV : Dodzi Ananou, dodzi.cv68@example.org. Corrige l'orthographe.

### FN-22 — hard_negative_041

- Catégorie : `hard_negative` ; origine / composant attendu : **NER attendu**.
- Entité attendue : Flooz → ORGANISATION [0, 5).
- Constat : absence de détection.
- Annotation ou prédiction chevauchante : aucune.
- Candidats avant fusion sur ce segment : aucun.

> Flooz est cité comme service dans cette fiche pédagogique.

### FN-23 — hard_negative_042

- Catégorie : `hard_negative` ; origine / composant attendu : **NER attendu**.
- Entité attendue : Mixx → ORGANISATION [38, 42).
- Constat : label incorrect.
- Annotation ou prédiction chevauchante : Mixx → AUTRE [38, 42).
- Candidats avant fusion sur ce segment : Mixx → AUTRE [38, 42) (NER, score=0.963786).

> La présentation décrit l'interface de Mixx.

### FN-24 — hard_negative_043

- Catégorie : `hard_negative` ; origine / composant attendu : **NER attendu**.
- Entité attendue : Atelier Nuage Vert → ORGANISATION [19, 37).
- Constat : absence de détection.
- Annotation ou prédiction chevauchante : aucune.
- Candidats avant fusion sur ce segment : aucun.

> La société fictive Atelier Nuage Vert publie son catalogue.

### FN-25 — hard_negative_044

- Catégorie : `hard_negative` ; origine / composant attendu : **NER attendu**.
- Entité attendue : Collectif Rivage Clair → ORGANISATION [33, 55).
- Constat : absence de détection.
- Annotation ou prédiction chevauchante : aucune.
- Candidats avant fusion sur ce segment : aucun.

> Le logo de l'association fictive Collectif Rivage Clair est public.

### FN-26 — hard_negative_052

- Catégorie : `hard_negative` ; origine / composant attendu : **REGEX attendu**.
- Entité attendue : FICTTGLOXXX → BIC [42, 53).
- Constat : label incorrect.
- Annotation ou prédiction chevauchante : FICTTGLOXXX → AUTRE [42, 53).
- Candidats avant fusion sur ce segment : FICTTGLOXXX → AUTRE [42, 53) (NER, score=0.928565).

> Le BIC public de la banque imaginaire est FICTTGLOXXX.

## Traçabilité des fichiers analysés

Empreintes SHA-256 des entrées pour identifier exactement les sorties utilisées.

| Fichier | SHA-256 |
|---|---|
| results/regex/summary.json | 5846d6bf1e8a655fee37eaab86fb7978bf587fc34cb6251aae73eebdff11a9b5 |
| results/regex/predictions.json | ce603f72cb115fda47c660c65ed5d17bbcb4c7d2e10af7ac6a0c5ca449ed9ab1 |
| results/regex/errors.json | 817198c53215a457d63c1533006f164c59f49a06898a06738b60617645a44554 |
| results/ner/summary.json | 6af284614385f98b713633426e0a9ad606908c6cd3f893d5e0514d5f3e6985c9 |
| results/ner/predictions.json | c8fb4ad8c4a035e9329810559099a30cdf45e45b043b13bcc6ff2312554d5aee |
| results/ner/errors.json | c26c7b085c8a667f0601720b8279245fe9f14bf1b0753f8d48ad8351644d7ebd |
| results/hybrid/summary.json | 5bafbf486a3769681c1fa26fe095a26f6b4bfa2ebb998439d7ce9b4905d05958 |
| results/hybrid/predictions.json | d4ad3f52d83caed9920af4df6d70cfcb9edfb2b6047b0d1e9620cb533ee596be |
| results/hybrid/errors.json | 7c4728c5ea9dab707a83f37e4ba736e7f57abb10b798e01c85b3bf99c776c360 |

Les empreintes des fichiers Python du backend ont été vérifiées contre la baseline et sont identiques avant/après cette analyse. **Aucune ligne du moteur modifiée.**
