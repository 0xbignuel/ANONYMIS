# Audit éditorial avant publication de v1

Corpus rédigé synthétiquement pour cette tâche, sans annotation générée par le
moteur. Les scénarios et valeurs ont été écrits avant la première inférence.

La première exécution de contrôle utilisait 306 annotations (SHA-256
`b812bf0bce68dc784ec1127325ab5bd20a3d3717fa56c1bddfdcb2fb02f6a929`).
La lecture des erreurs a révélé une omission objective : `Sénégal` dans
`contact_013` était présent dans le texte, sans annotation de lieu.

Avant publication, cette occurrence a été annotée `LIEU`, `sensitive=true`
(localisation d'un contact personnel), portant le total à 307 annotations.
Le texte, les autres annotations, le seuil et le moteur sont inchangés.
Les trois modes ont été réexécutés sur le corpus corrigé. Seuls ces derniers
résultats constituent la baseline livrée. Cette correction n'est pas un
ajustement des frontières pour suivre une prédiction du modèle.

Le manifeste livré fige cette version finale. Aucune autre correction silencieuse
n'est permise : documenter les errata futurs et créer une version distincte,
en conservant v1 pour les comparaisons historiques.

Cette relecture n'est pas une double annotation indépendante. Une validation
humaine indépendante reste souhaitable, notamment pour les choix de sensibilité
et la convention de classement des marques/services sous ORGANISATION.
