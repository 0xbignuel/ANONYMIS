# ANONYMIS_NER_DATASET_V1 — règles d'annotation

Task A uniquement. Une mention publique, fictive ou privée relève des mêmes règles
NER. Aucun champ de sensibilité, décision KEEP/MASK/BLOCK ou score de confidentialité.
Le texte original et ses spans sont canoniques ; ne jamais normaliser leurs offsets.
Offsets Python Unicode, début inclus, fin exclue. Les mentions répétées reçoivent
chacune leur span. Pas de spans imbriqués ou chevauchants dans cette version.

## Classes

- PERSONNE : nom explicitement employé pour désigner une personne. Inclure prénom,
  nom, particules, apostrophes et traits d'union internes. Exclure Dr, Mme, M.,
  professeur, fonction, déterminant et ponctuation externe. Deux personnes
  adjacentes restent deux mentions, même sans virgule.
- ORGANISATION : nom propre d'une entreprise, banque, association, ONG, institution,
  administration, université, opérateur ou service financier agissant comme entité.
  Inclure les prépositions et les noms de personnes/lieux intégrés au nom officiel
  dans la fiction. Annoter le nom entier, sans PERSONNE/LIEU imbriqué. Une désignation
  générique (« la commission », « une banque ») est O. Un acronyme peut être ORG si
  le contexte désigne clairement l'organisation. Marques comme organisations : ORG.
- LIEU : nom géographique explicite de pays, ville, quartier ou région. Exclure
  prépositions, article de phrase et mots génériques « ville », « quartier »,
  « région », sauf s'ils appartiennent au nom propre. Un lieu dans le nom d'une
  organisation n'est pas annoté séparément. Ne pas inférer un lieu à partir d'un
  adjectif de nationalité ou d'un nom de logiciel.
- AUTRE : exclusivement titres nommés de livres ou films, y compris œuvres
  fictives et titres courts. Inclure l'article initial s'il appartient au titre ;
  exclure guillemets, backticks et ponctuation de phrase. Un titre technique ou
  constitué d'un acronyme reste AUTRE lorsque l'œuvre est explicitement désignée.
  Cette classe ne regroupe pas tous les MISC de WikiNER.
- O : tout token hors de ces spans. Langages, frameworks, logiciels, formats,
  protocoles, commandes, options, versions, codes et variables employés comme tels
  sont O. Les dates, montants, identifiants et secrets sont hors de cette ontologie
  NER à quatre classes ; leur présence ne crée pas AUTRE. Les noms communs cités
  comme mots sont O, même capitalisés ou homographes de prénoms.

## Ambiguïtés et frontières

Annoter l'usage dans le scénario, pas un dictionnaire de valeurs. La même marque
peut être ORGANISATION lorsque son équipe signe un contrat et O lorsqu'un logiciel
est installé. Le nom d'un film dans un paramètre reste AUTRE si la phrase désigne
explicitement ce titre. Les noms de personne dans un nom d'organisation restent
inclus dans ORG ; hors de ce nom, ils sont PERSONNE. Les surnoms purement descriptifs
et fonctions ne sont pas annotés. Un cas impossible à trancher doit être signalé
dans l'audit, pas résolu par une prédiction du modèle.

## BIO dérivé

Tokenisation documentaire déterministe avec `\w+|[^\w\s]` (Unicode, Python),
ponctuation séparée, espaces non tokenisés. Ce sont des tokens de référence,
pas les sous-mots CamemBERT. Premier token de chaque span : B-LABEL ; suivants :
I-LABEL ; hors span : O. Une apostrophe ou un tiret à l'intérieur d'un nom reçoit
I-LABEL. Une frontière de span qui coupe un token est une erreur bloquante.
Les fichiers BIO gardent tokens, bornes et tags. La reconstruction BIO → spans
doit rendre exactement les annotations canoniques, y compris mentions adjacentes.
Un futur entraînement devra aligner ces annotations sur son propre tokenizer et
documenter le traitement des sous-mots ; cette phase ne le réalise pas.

## Contextes et provenance

Les personnes et organisations générées sont fictives ; une coïncidence avec un
nom réel est possible. Les groupes african_context/other_context décrivent le
cadre éditorial, jamais une nationalité ou une origine ethnique inférée du nom.
Les pays/villes mentionnés servent d'ancrages géographiques publics. Les rapports
de personnes/organisations à ces lieux sont fictifs, sans prétention factuelle.
