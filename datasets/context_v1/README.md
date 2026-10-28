# Corpus contextuel initial v1

24 cas entièrement fictifs : 16 de développement et 8 d'évaluation séparée.
Les actions sont des annotations manuelles de départ à relire, pas un consensus
d'experts. Les noms, coordonnées et secrets sont synthétiques.

Chaque entité porte des positions Unicode `[start, end[`, un type, une source et
une action attendue KEEP/MASK. Les candidats sont fournis après fusion : ce corpus
évalue uniquement la décision contextuelle. Il ne mesure ni les oublis de
détection, ni les erreurs de fusion. Une bonne décision ne prouve donc pas la
confidentialité du pipeline complet.

Les cas couvrent les personnes togolaises, organisations, lieux, coordonnées,
identifiants, secrets, affirmations médicales, négations, citations, pronoms,
répétitions, textes avec plusieurs candidats et injections. Certaines valeurs
identiques apparaissent dans des contextes publics et privés pour tester le contexte.
La couverture par catégorie reste petite et déséquilibrée.

Utiliser exclusivement `dev` pour régler le prompt. Réserver `evaluation` à la
comparaison finale ; si ses erreurs servent au réglage, constituer une nouvelle
partition indépendante avant la prochaine mesure finale. Ce n'est pas un jeu
secret : ne pas présenter son indépendance comme une garantie statistique.

Depuis la racine `anonymis/` :

```powershell
.venv/Scripts/python.exe scripts/evaluate_context_corpus.py --split dev --output .cache/context-dev.json
.venv/Scripts/python.exe scripts/evaluate_context_corpus.py --split evaluation --output .cache/context-evaluation.json
```

Pour mesurer les étapes du pipeline avec les vrais détecteurs locaux :

Chemin : racine `anonymis/`

```powershell
$env:HF_HUB_OFFLINE = '1'
.venv/Scripts/python.exe scripts/measure_context_pipeline.py --case email_public --case mixed --case repeated --output .cache/context-pipeline-timing.json
```

Ce second outil mesure le chargement initial du NER, REGEX, NER, fusion,
appel contextuel et remplacement. Il compare les positions/types exacts aux
annotations pour séparer absence de détection, suppression à la fusion,
échec technique et décision erronée. Les candidats supplémentaires sont
signalés comme non annotés, sans être arbitrairement considérés corrects.
Le code de sortie est 1 en présence d'erreurs ou de candidats non annotés.
Les durées `context_wall` ne séparent pas verrou, transport et inférence.
Les textes et valeurs originales ne sont pas inclus dans le rapport.

Le modèle local doit déjà être disponible. Aucun téléchargement n'est lancé.
Le rapport contient les empreintes du corpus et du prompt, le modèle configuré,
chaque décision et statut technique, les comptes par catégorie et les durées.
Il ne contient ni texte, ni valeur originale. Il compte séparément :

- `leaks` : attendu MASK, obtenu KEEP ;
- `unnecessary_masks` : attendu KEEP, obtenu MASK ;
- `technical_failures` : repli, désactivation ou absence de décision du modèle.

Un repli qui masque tout protège les candidats mais ne valide pas le modèle.
Le programme termine avec le code 1 si un cas échoue, y compris techniquement.
Les dénominateurs `sensitive` et `public` permettent de calculer les taux par
catégorie ; ne pas interpréter ces petits nombres comme des estimations robustes.

Les durées englobent l'attente du verrou et l'appel local. L'état initial du modèle
n'est pas connu : aucune distinction froid/chaud ni mesure d'inférence seule
n'est revendiquée. Pour une comparaison, conserver les rapports, relever la
version Ollama, l'empreinte des poids et la charge matérielle ; le nom du modèle
seul ne garantit pas des poids identiques. Les essais de charge, tailles longues,
concurrence et séparation verrou/inférence restent nécessaires avant optimisation.

Aucun fichier des corpus historiques NER n'est modifié par cet évaluateur.
