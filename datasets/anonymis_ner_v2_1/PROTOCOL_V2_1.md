# NER DATASET v2.1 — protocole fixé avant génération

Task A uniquement. v1 et v2 sont lus pour contrôle puis protégés par SHA-256.
Cette version ne corrige que les défauts enregistrés dans la revue v2 : élision
devant certains Y, raccourci AUTRE/guillemets, déséquilibre technique et suites
répétitives ou sans lien contextuel. Aucun entraînement, holdout v2 ou moteur
de production n’est concerné.

## Construction

Les articles et élisions sont réalisés avant les offsets. Le lexique restreint
contient un trait phonétique explicite lorsque la première lettre ne suffit pas :
Yasmina, Yaovi, Yawa et Yérim imposent `elide=false`. Les h ne sont élidés que
si le trait lexical le dit. Aucun comportement phonétique n’est inféré pour un
nom inconnu.

Les anciennes suites systématiques sont retirées. Un complément O cité est
ajouté à la variante 0 de chaque base, dans les deux signes, pour offrir des
contre-exemples naturels. Les AUTRE à titre sont présentés par six formes
prédéfinies : guillemets français, guillemets droits, aucune marque, œuvre +
titre, titre + titre. Le style est choisi avant le rendu ; les spans restent le
titre seul. Des compléments techniques ciblés n’apparaissent que dans les neuf
registres où ils sont plausibles et sont définis avant génération.

## Critères bloquants

| Contrôle | Seuil fixé |
|---|---|
| Taille | 2 000–3 000 scénarios |
| Schéma, spans, labels, BIO, provenance et textes uniques | 100 % valides |
| Labels | >=200 mentions par label ; ORGANISATION 20–50 % |
| Négatifs | 20–35 %, >=100 bases, <=4 variantes/base, >=95 % textes/squelettes uniques, <=25 % impliqués dans une paire proche |
| Splits | 65–75/10–20/10–20 ; couverture catégories/labels/négatifs ; groupes et paires proches disjoints |
| Entités non vues | >=60 % PERSONNE/ORGANISATION, >=50 % AUTRE dans validation et test ; LIEU mesuré seulement |
| Contextes | african_context 35–65 % ; huit pays africains >=50 scénarios |
| Fuite | zéro exact, normalisé, squelette, base-squelette, proximité ou template brut avec splits, v1, v2, Benchmark, Holdout, DEV |
| Élisions | zéro `d'Yasmina`, `d'Yaovi`, `d'Yawa`, `d'Yérim` ; tests explicites Y, voyelles et h déclarés |
| Matrice AUTRE/O | chaque cellule AUTRE quoted, AUTRE unquoted, O quoted, O unquoted >=50 occurrences ; P(quoted|AUTRE) et P(AUTRE|quoted) <0,90 |
| Autres marqueurs AUTRE | aucun marqueur typographique ou lexical audité avec support >=30 n’a P(marker|AUTRE) >=0,90 et P(AUTRE|marker) >=0,90, sauf justification éditoriale consignée sans prédiction parfaite |
| Technique | marqueur agrégé >=15 % dans chaque signe et écart <=0,20 ; chaque marqueur à support >=30 a un écart <=0,20, ou est justifié comme naturellement contextuel et non exclusif |
| Revue | >=200 textes, strates demandées, aucune anomalie bloquante ; auteur unique déclaré |
| Reproduction | octets canoniques/BIO/splits identiques et SHA v1/v2 identiques avant/après ; tests historiques et v2.1 passent |

Les critères sont fixés avant la construction, dans DATA_FREEZE.json. Aucun
changement de données après gel pour obtenir un PASS. Une erreur ultérieure
entraîne v2.2/v3.

## Audit

Normalisation NFKC/casse/espaces et apostrophes/tirets ; squelette par
remplacement des spans par ENTITE. Proximité : SequenceMatcher tokens >=0,90 ou
Jaccard des trigrammes >=0,75. Les comparaisons couvrent v1, v2, Benchmark v1,
Holdout v1 et NER_DEV_V1. Elles détectent les paraphrases lexicalement proches,
pas toute équivalence sémantique éloignée.

Pour chaque marqueur, mesurer les comptes et probabilités conditionnelles dans
AUTRE, PERSONNE, ORGANISATION, LIEU et O. La différence de vocabulaire naturelle
reste interprétée : le but est un prédicteur artificiel parfait, pas une égalité
de toutes les distributions.
