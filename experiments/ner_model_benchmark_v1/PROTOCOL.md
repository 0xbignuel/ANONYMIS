# NER MODEL BENCHMARK v1 — protocole avant mesure

Objectif : comparer quatre modèles locaux sur NER_DEV_V1 exclusivement. Cette
nouvelle expérience autorise les modèles supplémentaires demandés, sans modifier
le protocole ni les artefacts de NER Experiment v2. Aucun modèle n'est entraîné.

## Corpus et périmètre

NER_DEV_V1 : 265 scénarios, 221 annotations dont 30 AUTRE, 60 négatifs.
SHA-256 : `23d9cfa26433c0c739d3c6dc2296bc177597541c34602ad9d397c857bb15ba13`.
Toutes les annotations, y compris les contrôles difficiles, restent inchangées.
La vérification des anciens corpus est une opération d'intégrité seulement :
aucune inférence ni sélection de paramètres sur Benchmark v1 ou Holdout v1.
Pas de nouvelle annotation, de Task B, de fine-tuning ou de holdout final.

## Modèles et mapping

Quatre dépôts/révisions figés dans `models.json`, sélectionnés avant leurs scores :
DistilCamemBERT actuel, CamemBERT NER, mBERT NER et XLM-R NER. Tous utilisent
Transformers/Torch déjà installés, sans nouvelle bibliothèque ni code distant.
Poids safetensors seulement ; modèle et tokenizer chargés localement après
téléchargement séparé. Aucun texte du DEV envoyé à un service d'inférence.
Les licences déclarées par les auteurs sont archivées avec les fiches et configs ;
elles ne constituent pas une analyse juridique des corpus d'entraînement.

PER → PERSONNE, ORG → ORGANISATION, LOC → LIEU, MISC → AUTRE.
Les préfixes B-/I- expriment la segmentation et sont traités par le pipeline.
O ne produit aucune entité. Tout label inconnu provoque un arrêt, jamais une
conversion automatique en AUTRE. Pour mBERT et XLM-R, AUTRE est non supporté :
aucun faux mapping n'est inventé pour compenser cette absence.
Inspection avant gel : contrairement aux fiches qui décrivent trois classes,
les configurations Davlan épinglées exposent aussi B-DATE/I-DATE. DATE est
explicitement exclu des métriques de cette ontologie (pas un nom propre ni un
synonyme de DATE_NAISSANCE). Toutes les sorties natives, y compris DATE et leurs
scores, sont archivées ; le nombre de groupes DATE est rapporté séparément.

## Comparaison contrôlée

Mesure principale : agrégation simple, seuil global 0.70, stride 64, CPU float32,
batch 1, un thread Torch, seed 0, algorithmes déterministes. Même normalisation des
espaces de bord, mêmes offsets Unicode et même fusion NER existante pour tous.
Pas de règle contextuelle, de blacklist ou de correction spécifique à un modèle.
Le modèle courant doit reproduire exactement les prédictions baseline archivées.

Les scores de confiance ne sont pas calibrés entre modèles. Pour rendre visible
ce facteur, présenter aussi la grille commune 0.00/0.50/0.60/0.70/0.80/0.90 à partir
des mêmes sorties brutes, sans sélectionner un seuil différent par modèle. Le
classement principal reste à 0.70 ; aucune recherche d'agrégation ou de seuil par label.

Vue complète : 4 labels, 221 annotations ; tout AUTRE manqué reste FN, même si
le modèle ne peut pas le produire. Vue commune complémentaire : filtrer les
annotations ET prédictions sur PERSONNE/ORGANISATION/LIEU, sur les mêmes 265 textes
(191 annotations). Ne jamais présenter ce second score comme couverture complète.
Le FPR négatif reste calculé sur les 60 négatifs originaux, et non sur des titres
d'œuvres devenus artificiellement des négatifs après projection trois labels.

## Mesures et lecture

Exact match (label,start,end), micro P/R/F1, macro F1 sur les labels du périmètre,
TP/FP/FN par label/catégorie, diagnostics absence/label/frontière/mixte et FP sans
annotation. BER et LCR reprennent les définitions de NER Experiment v2 : nombre
de FN concernés / nombre d'annotations, erreurs mixtes incluses dans les deux.
FPR hard negatives = scénarios négatifs avec au moins un FP /60 ; conserver aussi
le nombre de FP et leur label. Résultats descriptifs des groupes africains/autres
avec supports ; aucune conclusion de biais ou de causalité.

Mesures opérationnelles : paramètres comptés, taille des poids, architecture,
temps de chargement, latence médiane/p95 et total sur un passage chronométré
après cinq échauffements (mêmes premiers textes DEV), mémoire du processus si
disponible. Chaque modèle est exécuté dans un processus séparé. Ce passage unique
est indicatif : pas de benchmark de charge, pas d'inférence GPU ni de quantification.

La recommandation distingue performance complète, performance sur les trois labels
et coût local. Un candidat couvrant toute l'ontologie doit améliorer le rappel ORG,
maintenir le rappel PERSONNE, réduire les FP, ne pas augmenter les frontières,
maintenir F1 et ne pas perdre plus de 2 points de rappel LIEU/AUTRE ou de précision
PERSONNE/ORG par rapport à la référence. Les modèles sans AUTRE ne sont pas des
remplaçants complets. Si aucun ne satisfait ces critères, le rapport l'indique.
Toute préférence reste une hypothèse DEV à évaluer plus tard sur un holdout neuf.

## Traçabilité

Avant inférence, figer ce protocole, les scripts, le registre, le SHA DEV et les
hashes des poids/configurations/tokenizers dans `manifest.json`. Conserver sorties
brutes, prédictions, inventaires, grilles et métadonnées. Vérifier les sources de
production, corpus et anciens artefacts avant/après ; aucun écrasement des résultats.
