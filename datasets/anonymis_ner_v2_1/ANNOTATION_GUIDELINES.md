# Annotation v2 — Task A

Les spans sont la source canonique : index Unicode Python, début inclus, fin
exclue, texte exact, spans triés sans chevauchement. Aucune décision de masquage
ou de sensibilité métier (Task B) n'est ajoutée.

- PERSONNE : prénom et nom complets, y compris apostrophe ou trait d'union.
- ORGANISATION : dénomination complète, incluant Institut/Association/etc.
- LIEU : ville ou pays nommé, sans préposition ni déterminant externe.
- AUTRE : titre d'une œuvre ou d'un document identifié comme tel, article
  lexical du titre inclus ; guillemets externes exclus. Ce n'est pas un panier
  pour les inconnus ni pour les technologies.
- O : commandes, formats, protocoles, références, versions, acronymes techniques,
  noms de variables, rubriques génériques, fonctions et mots ordinaires.

Exemples : `les notes d'[Ibrahim Camara]`, `au nom de l'[Association Almévane]`,
`le local du [Centre Coravane]`, `dans « [La Porte des attentes paisibles] »`.
Les crochets indiquent seulement les frontières dans ces exemples.

## Rendu linguistique pris en charge

Chaque valeur possède un label, un article lexical externe (`le`, `la`, `les`
ou aucun) et éventuellement un trait d'élision explicite. Les directives
`{P:de}`, `{ORG:def}`, `{ORG:a}` produisent le raccord AVANT le calcul des spans.
`bare` n'ajoute rien ; `def` réalise le/la/l'/les ; `de` réalise de/d'/du/de la/
de l'/des ; `a` réalise à/au/à la/à l'/aux. Les personnes et villes du lexique
sont sans article ; les têtes d'organisation ont un article déclaré.
L'élision par défaut reconnaît les voyelles accentuées et non accentuées ; les
h muets/aspirés demandent un trait explicite. Les exemples effectivement générés
n'utilisent pas de noms à article ambigu. Les titres sont cités entre guillemets,
sans contraction de leur article lexical interne.

Ce sous-ensemble ne règle pas toute la grammaire française : pas d'inférence
du genre d'une personne, pas d'accord automatique d'adjectifs, pas de règles
générales `en/au/aux` devant tous les pays, pas de segmentation linguistique
universelle. La cohérence des deux phrases exige une revue éditoriale.

## BIO dérivé

Tokenisation de référence v1 (`\w+|[^\w\s]`), pas celle d'un futur modèle.
Chaque début de span donne B-label, ses tokens suivants I-label, le reste O.
Reconversion exacte des tokens/offsets/BIO vers les spans obligatoire. Une
future tokenisation en sous-mots nécessitera un alignement distinct et testé.
