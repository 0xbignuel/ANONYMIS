# NER_DEV_V1 — protocole avant inférence

Corpus de développement synthétique français, Task A uniquement. Aucune décision
de sensibilité. Les champs sont id, text, category, entities ; offsets Python
Unicode, fin exclusive. Titres et ponctuation externe exclus des spans.

PERSONNE : noms de personnes, même publiques ou fictives. ORGANISATION : entreprises,
associations, institutions et services nommés opérant comme organisations.
LIEU : pays, villes et quartiers explicitement géographiques.
AUTRE : titres nommés de livres et films. Cette opérationnalisation restreinte de
MISC est motivée par la [fiche du modèle](https://huggingface.co/cmarkea/distilcamembert-base-ner),
qui cite ces œuvres. Le mapping de production MISC → AUTRE est conservé.
Langages, formats, protocoles, outils logiciels et mots ordinaires employés comme
noms communs sont hors de cette ontologie cible. Ce choix est une convention
applicative ; il ne démontre pas une erreur dans l'ontologie d'entraînement WikiNER.
Les marques utilisées comme organisations restent annotées. Aucune suppression
globale de AUTRE. Les titres synthétiques ne sont pas des extraits d'œuvres.

Les groupes african/other sont des contextes éditoriaux construits, pas une
inférence d'origine ethnique. Des supports inégaux et des formulations différentes
interdisent toute conclusion causale de biais. Les scénarios techniques positifs
et les titres en code protègent contre un filtrage excessif.

Gel : compiler les marqueurs, valider les spans, exclure les doublons normalisés
avec les deux anciens corpus, consigner les similarités textuelles, puis écrire un
manifest SHA-256 avant toute inférence. Aucun ajustement des annotations après les
scores. Le corpus est un DEV observé, pas un test indépendant.

Baseline : détecteur de production intact, simple, seuil 0.70, CPU, seed 0,
révision e539d952f70088b450c300c28ba455da87f2dc4b, hors ligne.
A : first, average, max au seuil 0.70, sans filtre.
B : simple aux seuils 0.50, 0.60, 0.70, 0.80, 0.90, sans filtre.
Après cette grille, un seuil par label sera étudié si les optima diffèrent :
maximiser F1 par label sous rappel >= baseline, départager par précision puis
proximité de 0.70. C'est un ajustement DEV explicite, non une validation finale.
C : simple, 0.70 ; retirer uniquement AUTRE entièrement dans des backticks et
introduit immédiatement par variable/champ/paramètre/option/format/protocole/type/
commande. Pas de liste de valeurs interdites. Risque : un titre d'œuvre utilisé
dans cette construction peut être supprimé ; mesurer aussi les positifs.

Combinaisons : seulement entre facteurs ayant séparément amélioré F1 sans perte
de rappel PERSONNE/ORGANISATION et sans perte de rappel LIEU/AUTRE > 2 points.
Exécuter toutes les combinaisons de ces facteurs admissibles, sans autres recherches.
Sélection finale exige rappel PERSONNE >= baseline, rappel ORGANISATION supérieur,
FP et erreurs de frontière inférieurs, rappel LIEU/AUTRE et précision PERSONNE/ORG
au plus 2 points sous baseline, F1 global >= baseline. Si aucun résultat ne remplit
ces critères, aucune variante suffisamment meilleure n'est retenue.

Mesures : exact match label + span, micro P/R/F1 ; macro F1 moyenne des quatre
labels (zéro si dénominateur nul). Pour chaque FN, choisir la prédiction erronée
avec intersection maximale, puis distance des bornes minimale, puis ordre des
spans. Ce diagnostic n'est pas un second appariement : une prédiction fusionnée
peut expliquer plusieurs FN. Classer absence, label, frontière, frontière+label.
BER = FN avec frontière différente / annotations ; LCR = FN avec label différent /
annotations (les erreurs mixtes contribuent aux deux). Un FP sans aucune intersection
avec une annotation est une détection sans annotation. FPR hard negatives = scénarios
sans annotation avec au moins un FP / scénarios sans annotation ; ce n'est pas un
taux tokenique. Conserver toutes les prédictions et les inventaires.

Pas de changement production, de réévaluation des anciens corpus pour choisir des
paramètres, de fine-tuning, de nouveau modèle, de Task B ou de NER_HOLDOUT_V2.
