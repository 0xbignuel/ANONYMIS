# Revue de livraison — NER DATASET v1

**NOT_READY_FOR_FINE_TUNING**. Cette note explique les constats du
[rapport figé](NER_DATASET_V1_REPORT.md), sans changer les données ni le manifeste.

Les contrôles structurels passent : spans et BIO valides, partition complète,
reproduction des quatre JSONL en mémoire, absence de fuite lexicale détectée aux
seuils fixés, empreintes historiques intactes. La revue de 72 scénarios révèle
néanmoins deux défauts de qualité qui bloquent l'usage pour un entraînement.

- **Raccords linguistiques artificiels** : des substitutions produisent « de Ibrahim »,
  « au nom de Association » ou « environnement de Institut ». Les articles et
  élisions doivent être assemblés hors des spans, puis les phrases relues.
- **Raccourcis dans les négatifs** : 360/420 négatifs ne varient que par le code
  injecté. Un slot de code apparaît dans 366/420 négatifs (87,14 %), contre seulement
  12/1 980 positifs (0,61 %). Le motif d'absence explicite défini dans la revue est
  présent dans 96 négatifs. Ces indices peuvent faciliter artificiellement la
  prédiction O, même lorsque les templates sont correctement séparés entre splits.

Les 6 000 paires proches sont toutes intragroupe, donc ne constituent pas des
fuites détectées. Leur faible proportion parmi toutes les paires possibles ne
prouve toutefois pas une grande diversité : les 2 400 scénarios dérivent de
400 structures, et chacun possède des variantes proches.

Dans une v2, il faudra remplacer les négatifs variant uniquement par un code par
des messages réellement différents, réduire les formulations expliquant l'absence
d'entité, répartir les références techniques dans des contextes positifs aussi,
corriger les raccords linguistiques et arbitrer les titres elliptiques. Une revue
indépendante serait utile : la présente revue a le même auteur que les ressources.
Les données de v1 ne sont pas corrigées après audit pour changer le verdict.

**Validation de l'outillage : 302 tests réussis, dont 17 nouveaux cas** couvrant
Unicode, apostrophes, mentions adjacentes, chevauchements, frontières coupant un
token, BIO illégal, champs Task B interdits et regroupement transitif. Les résultats
sont archivés dans `datasets/anonymis_ner_v1/processed/test_results.json`.

Fichiers ajoutés : le dossier `datasets/anonymis_ner_v1/`, six scripts sous `scripts/`,
`benchmark/tests/test_ner_dataset.py` et les deux rapports de cette phase.
README racine et `.gitattributes` complétés. Les sources de production, les corpus
historiques et les expériences précédentes restent inchangés. Aucun modèle n'a été
entraîné, aucun NER_HOLDOUT_V2 créé. La phase s'arrête à cette livraison.
