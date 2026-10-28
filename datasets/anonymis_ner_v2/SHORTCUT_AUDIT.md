# Audit de shortcuts v2

| Marqueur | count_positive | count_negative | P(marker / positive) | P(marker / negative) | Écart |
| --- | --- | --- | --- | --- | --- |
| JSON | 60 | 40 | 0.0417 | 0.0694 | 0.0278 |
| HTTP | 54 | 36 | 0.0375 | 0.0625 | 0.0250 |
| JWT | 24 | 20 | 0.0167 | 0.0347 | 0.0181 |
| UUID | 24 | 20 | 0.0167 | 0.0347 | 0.0181 |
| SQL | 42 | 16 | 0.0292 | 0.0278 | 0.0014 |
| CSV | 84 | 40 | 0.0583 | 0.0694 | 0.0111 |
| XML | 42 | 24 | 0.0292 | 0.0417 | 0.0125 |
| YAML | 6 | 12 | 0.0042 | 0.0208 | 0.0167 |
| API | 42 | 12 | 0.0292 | 0.0208 | 0.0083 |
| UTF-8 | 6 | 12 | 0.0042 | 0.0208 | 0.0167 |
| CLI | 12 | 12 | 0.0083 | 0.0208 | 0.0125 |
| codes | 90 | 48 | 0.0625 | 0.0833 | 0.0208 |
| versions | 18 | 40 | 0.0125 | 0.0694 | 0.0569 |
| technical_acronyms | 420 | 260 | 0.2917 | 0.4514 | 0.1597 |
| any_technical | 522 | 348 | 0.3625 | 0.6042 | 0.2417 |

Les dénominateurs sont 1 440 positifs et 576 négatifs. Présence par scénario, sans compte multiple.

## Indices artificiels

{
  "absence_cue_ids": [],
  "imbalanced_frequent_markers": [
    "any_technical"
  ]
}

Le raccourci CODE → scénario négatif de v1 est remplacé par des marqueurs dans les deux signes ; il faut lire leurs taux mesurés, pas conclure que tout shortcut a disparu.

BLOCAGE SHORTCUT POSITIF : 294/294 mentions AUTRE sont exactement les contenus des 294 segments entre guillemets ; 0 segment cité reste O. Les guillemets deviennent un prédicteur parfait dans ce corpus, sans contre-exemples de citations ordinaires ou de commandes entre guillemets. Cette conclusion porte sur un artefact de construction observable, pas sur un modèle entraîné.

Les 48 suites sont partagées entre les trois splits et entre les signes : chacune appartient à plusieurs bases, sans constituer à elle seule une paraphrase complète. Cette réutilisation est autorisée et exposée par le protocole, mais limite fortement l’indépendance éditoriale. Détail par suite dans processed/review_diagnostics.json.

Les 8 têtes d’organisations et les titres composés restreignent les formes apprises. Les mots comme « lecture » liés à AUTRE sont des associations naturelles ; leur suppression systématique ne serait pas justifiée. Le problème bloquant est ici l’équivalence parfaite guillemets/AUTRE, imposée par toutes les bases positives correspondantes.

Les motifs je m’appelle et travaille chez ne sont pas employés. Les probabilités des motifs par chaque label, et non seulement par signe, figurent dans processed/review_diagnostics.json. Ce diagnostic complémentaire est post-gel et descriptif : aucun seuil du protocole n’a été modifié.

## Tokens hors spans associés à negative

| Token | Support | P / cible | P / complément | Écart |
| --- | --- | --- | --- | --- |
| l | 1059 | 0.4271 | 0.5646 | -0.1375 |
| à | 983 | 0.4097 | 0.5188 | -0.1090 |
| par | 277 | 0.0625 | 0.1674 | -0.1049 |
| avec | 242 | 0.0694 | 0.1403 | -0.0708 |
| le | 1521 | 0.7951 | 0.7382 | 0.0569 |
| un | 897 | 0.4062 | 0.4604 | -0.0542 |
| de | 1728 | 0.8194 | 0.8722 | -0.0528 |
| 4 | 38 | 0.0556 | 0.0042 | 0.0514 |
| v2 | 38 | 0.0556 | 0.0042 | 0.0514 |
| d | 550 | 0.2361 | 0.2875 | -0.0514 |
| sont | 93 | 0.0816 | 0.0319 | 0.0497 |
| version | 70 | 0.0694 | 0.0208 | 0.0486 |
| pour | 951 | 0.4375 | 0.4854 | -0.0479 |
| fichier | 66 | 0.0625 | 0.0208 | 0.0417 |
| sur | 397 | 0.1684 | 0.2083 | -0.0399 |
| encore | 218 | 0.0799 | 0.1194 | -0.0396 |
| est | 266 | 0.1597 | 0.1208 | 0.0389 |
| du | 537 | 0.2396 | 0.2771 | -0.0375 |
| nous | 313 | 0.1285 | 0.1660 | -0.0375 |
| son | 180 | 0.0625 | 0.1000 | -0.0375 |

## Tokens hors spans associés à positive

| Token | Support | P / cible | P / complément | Écart |
| --- | --- | --- | --- | --- |
| l | 1059 | 0.5646 | 0.4271 | 0.1375 |
| à | 983 | 0.5188 | 0.4097 | 0.1090 |
| par | 277 | 0.1674 | 0.0625 | 0.1049 |
| avec | 242 | 0.1403 | 0.0694 | 0.0708 |
| le | 1521 | 0.7382 | 0.7951 | -0.0569 |
| un | 897 | 0.4604 | 0.4062 | 0.0542 |
| de | 1728 | 0.8722 | 0.8194 | 0.0528 |
| 4 | 38 | 0.0042 | 0.0556 | -0.0514 |
| v2 | 38 | 0.0042 | 0.0556 | -0.0514 |
| d | 550 | 0.2875 | 0.2361 | 0.0514 |
| sont | 93 | 0.0319 | 0.0816 | -0.0497 |
| version | 70 | 0.0208 | 0.0694 | -0.0486 |
| pour | 951 | 0.4854 | 0.4375 | 0.0479 |
| fichier | 66 | 0.0208 | 0.0625 | -0.0417 |
| sur | 397 | 0.2083 | 0.1684 | 0.0399 |
| encore | 218 | 0.1194 | 0.0799 | 0.0396 |
| est | 266 | 0.1208 | 0.1597 | -0.0389 |
| du | 537 | 0.2771 | 0.2396 | 0.0375 |
| nous | 313 | 0.1660 | 0.1285 | 0.0375 |
| son | 180 | 0.1000 | 0.0625 | 0.0375 |

## Tokens hors spans associés à PERSONNE

| Token | Support | P / cible | P / complément | Écart |
| --- | --- | --- | --- | --- |
| par | 277 | 0.2373 | 0.1036 | 0.1337 |
| l | 1059 | 0.4275 | 0.5584 | -0.1310 |
| a | 204 | 0.1686 | 0.0784 | 0.0903 |
| d | 550 | 0.3373 | 0.2510 | 0.0863 |
| du | 537 | 0.2078 | 0.2862 | -0.0783 |
| les | 1399 | 0.6471 | 0.7098 | -0.0628 |
| json | 100 | 0.0941 | 0.0345 | 0.0596 |
| si | 321 | 0.2020 | 0.1448 | 0.0572 |
| une | 1041 | 0.4745 | 0.5305 | -0.0560 |
| encore | 218 | 0.1490 | 0.0943 | 0.0547 |
| le | 1521 | 0.7157 | 0.7676 | -0.0519 |
| en | 595 | 0.2569 | 0.3081 | -0.0512 |
| à | 983 | 0.5255 | 0.4748 | 0.0507 |
| vide | 46 | 0.0588 | 0.0106 | 0.0482 |
| il | 267 | 0.1667 | 0.1208 | 0.0458 |
| dans | 443 | 0.2529 | 0.2085 | 0.0444 |
| au | 304 | 0.1176 | 0.1620 | -0.0444 |
| référence | 66 | 0.0000 | 0.0438 | -0.0438 |
| question | 124 | 0.0941 | 0.0505 | 0.0437 |
| requête | 54 | 0.0588 | 0.0159 | 0.0429 |

## Tokens hors spans associés à ORGANISATION

| Token | Support | P / cible | P / complément | Écart |
| --- | --- | --- | --- | --- |
| l | 1059 | 0.7339 | 0.4109 | 0.3230 |
| du | 537 | 0.3347 | 0.2289 | 0.1059 |
| dans | 443 | 0.1667 | 0.2488 | -0.0822 |
| pour | 951 | 0.5224 | 0.4439 | 0.0785 |
| de | 1728 | 0.9076 | 0.8295 | 0.0781 |
| à | 983 | 0.5294 | 0.4647 | 0.0647 |
| équipe | 125 | 0.0994 | 0.0415 | 0.0580 |
| au | 304 | 0.1863 | 0.1313 | 0.0549 |
| nous | 313 | 0.1891 | 0.1367 | 0.0524 |
| json | 100 | 0.0168 | 0.0676 | -0.0508 |
| fichier | 66 | 0.0000 | 0.0507 | -0.0507 |
| mais | 114 | 0.0266 | 0.0730 | -0.0464 |
| requête | 54 | 0.0000 | 0.0415 | -0.0415 |
| reçu | 54 | 0.0000 | 0.0415 | -0.0415 |
| par | 277 | 0.1639 | 0.1229 | 0.0410 |
| un | 897 | 0.4706 | 0.4309 | 0.0397 |
| a | 204 | 0.0756 | 0.1152 | -0.0396 |
| pourra | 126 | 0.0868 | 0.0492 | 0.0377 |
| api | 54 | 0.0504 | 0.0138 | 0.0366 |
| d | 550 | 0.2493 | 0.2857 | -0.0364 |

## Tokens hors spans associés à LIEU

| Token | Support | P / cible | P / complément | Écart |
| --- | --- | --- | --- | --- |
| à | 983 | 0.8021 | 0.4352 | 0.3669 |
| l | 1059 | 0.6250 | 0.5087 | 0.1163 |
| salle | 84 | 0.1389 | 0.0255 | 0.1134 |
| déplacement | 30 | 0.1042 | 0.0000 | 0.1042 |
| et | 906 | 0.3715 | 0.4624 | -0.0909 |
| a | 204 | 0.1736 | 0.0891 | 0.0845 |
| équipe | 125 | 0.1250 | 0.0515 | 0.0735 |
| de | 1728 | 0.9201 | 0.8466 | 0.0735 |
| csv | 124 | 0.0000 | 0.0718 | -0.0718 |
| le | 1521 | 0.6979 | 0.7639 | -0.0660 |
| dans | 443 | 0.1667 | 0.2286 | -0.0619 |
| json | 100 | 0.0000 | 0.0579 | -0.0579 |
| permanence | 81 | 0.0868 | 0.0324 | 0.0544 |
| avec | 242 | 0.1667 | 0.1123 | 0.0544 |
| que | 358 | 0.1319 | 0.1852 | -0.0532 |
| en | 595 | 0.3403 | 0.2876 | 0.0527 |
| http | 90 | 0.0000 | 0.0521 | -0.0521 |
| pas | 280 | 0.0972 | 0.1458 | -0.0486 |
| depuis | 71 | 0.0764 | 0.0284 | 0.0480 |
| confirmation | 99 | 0.0903 | 0.0422 | 0.0480 |

## Tokens hors spans associés à AUTRE

| Token | Support | P / cible | P / complément | Écart |
| --- | --- | --- | --- | --- |
| dans | 443 | 0.3435 | 0.1986 | 0.1449 |
| l | 1059 | 0.4388 | 0.5401 | -0.1013 |
| exemplaire | 24 | 0.0816 | 0.0000 | 0.0816 |
| couverture | 28 | 0.0816 | 0.0023 | 0.0793 |
| titre | 28 | 0.0816 | 0.0023 | 0.0793 |
| csv | 124 | 0.0000 | 0.0720 | -0.0720 |
| du | 537 | 0.2075 | 0.2764 | -0.0689 |
| à | 983 | 0.4320 | 0.4971 | -0.0651 |
| json | 100 | 0.0000 | 0.0581 | -0.0581 |
| route | 24 | 0.0612 | 0.0035 | 0.0577 |
| texte | 26 | 0.0612 | 0.0046 | 0.0566 |
| catalogue | 32 | 0.0612 | 0.0081 | 0.0531 |
| lecture | 32 | 0.0612 | 0.0081 | 0.0531 |
| http | 90 | 0.0000 | 0.0523 | -0.0523 |
| est | 266 | 0.0884 | 0.1394 | -0.0509 |
| deux | 78 | 0.0816 | 0.0314 | 0.0503 |
| au | 304 | 0.1088 | 0.1580 | -0.0491 |
| son | 180 | 0.1293 | 0.0825 | 0.0468 |
| impression | 72 | 0.0748 | 0.0290 | 0.0458 |
| réponse | 105 | 0.0136 | 0.0587 | -0.0450 |

Les différences de contexte lexical ne prouvent pas un shortcut. Les titres impliquent naturellement un vocabulaire de lecture ; les en-têtes et suites synthétiques appellent en revanche un examen de leur réutilisation. Aucun modèle n’a été entraîné pour tester leur exploitabilité.
