# Anonymis REGEX v2 — expérience ciblée

## Objectif et statut scientifique

Améliorer les formats et contextes structurés des règles déterministes, sans changer le NER, son seuil, la fusion, la pseudonymisation, les labels, FastAPI ou l’extension.

**Les erreurs de Benchmark v1 ont guidé ces modifications.** Cette expérience mesure une amélioration ciblée sur un jeu déjà observé ; ce n’est pas une estimation impartiale de généralisation sur des données nouvelles. Un holdout indépendant reste à créer.

## Baseline et intégrité

Les modes REGEX et HYBRID ont été réexécutés avant modification et leurs métriques par label et catégorie sont identiques à la baseline conservée. Les exécutions après modification utilisent le même corpus, le même modèle local, les mêmes versions de dépendances et le seuil 0,70.

- SHA-256 avant : `1b06f9a757293e439a52b29d4f5e51a3efd2fae027c54dbf7b5e99be6e252dc1`.
- SHA-256 après : `1b06f9a757293e439a52b29d4f5e51a3efd2fae027c54dbf7b5e99be6e252dc1`.
- Corpus : 300 scénarios, 307 annotations ; aucune annotation modifiée.
- Les empreintes de tous les fichiers de production autres que `regex_detector.py` sont inchangées.
- Les empreintes des fichiers du modèle NER sont identiques avant/après ; exécution CPU hors ligne.

## Hypothèses et règles modifiées

| Famille | Modification générale | Garde-fous / justification |
|---|---|---|
| TELEPHONE | Espaces ordinaires, NBSP, NNBSP, points, tirets ; notation `(0)` après +33/+44/+49 | Préfixes locaux 2/7/9 conservés ; borne de 8–15 chiffres pour international ; refus des correspondances tronquées et des plages 1xxx–2xxx au format quatre chiffres-tiret-quatre chiffres ; une IPv4 valide reste une IP. |
| NUMERO_COMPTE | Libellés explicites avec n°, no ou numéro ; `compte` suivi directement d’une valeur numérique longue | Contexte obligatoire ; 10–34 chiffres pour `compte` seul, rejet des devises FCFA/EUR/USD/euro immédiatement après ; format 5–34 caractères conservé pour les contextes explicites. |
| BIC | Jusqu’à six mots entre BIC/SWIFT et le code | Mots de 1–24 lettres, aucune traversée de phrase/ligne ; code en majuscules, six lettres puis deux caractères alphanumériques et trois facultatifs (8 ou 11 caractères). Validation syntaxique uniquement, pas de registre bancaire ni de table de pays. |
| CLE_API / TOKEN_SECRET | Valeurs nues ou entre guillemets simples/doubles appariés | Guillemets exclus du span, longueurs minimales et alphabets existants conservés. |
| DATE_NAISSANCE | Douze mois français, accents usuels, `1er`, et contexte `naissance le` | Contexte de naissance obligatoire ; dates génériques non promues ; la validation complète du calendrier reste absente comme dans le MVP. |
| NUMERO_CNI | Carte d’identité, carte nationale d’identité, numéro CNI ; quelques mots avant est/porte | Jusqu’à quatre mots intermédiaires ; identifiant de 5–20 caractères avec chiffre ; aucun identifiant isolé classé CNI. |
| IDENTIFIANT_UTILISATEUR | Alias technique `user` | Clé entière suivie de `=` ou `:` ; seule la valeur est capturée. |

La normalisation Unicode existante intervient dans la clé de pseudonymisation. Elle reste intacte. Les regex lisent le texte original avec des classes de séparateurs explicites : aucune transformation du texte ni conversion d’offsets. La déduplication de téléphones contenant des points ou `(0)` n’est donc pas améliorée par cette expérience.

## Tests ajoutés et exécutions

`backend/tests/test_regex_v2.py` ajoute **142 cas paramétrés**, indépendants des phrases du benchmark : formats positifs, contextes absents, montants, limites de mots, guillemets non appariés, Unicode avec emoji, douze mois, ports, HTTP, versions, plages d’années, IPv4 et séquences numériques trop longues.

Un premier passage a révélé une troncature de numéro trop long ; les limites terminales ont été corrigées sur ce test indépendant avant les mesures v2.

**254 tests Python réussis** (112 préexistants + 142 nouveaux), ainsi que **6 tests Node** de l’extension. Aucun test existant supprimé ou modifié.

Fichiers : `benchmark/run.py`, `backend/tests/test_regex_v2.py`.

```powershell
.venv\Scripts\python.exe benchmark/run.py --mode regex --output benchmark/results/regex_v2_before/regex
$env:ANONYMIS_NER_ENABLED = "true"
.venv\Scripts\python.exe benchmark/run.py --mode hybrid --output benchmark/results/regex_v2_before/hybrid
# Les deux commandes précédentes ont été exécutées AVANT la modification.
.venv\Scripts\python.exe -m pytest -q
node --test extension/tests/background.test.cjs
.venv\Scripts\python.exe benchmark/run.py --mode regex --output benchmark/results/regex_v2/regex
.venv\Scripts\python.exe benchmark/run.py --mode hybrid --output benchmark/results/regex_v2/hybrid
Get-FileHash benchmark/data/benchmark_v1.jsonl -Algorithm SHA256
```

Ne pas relancer les commandes « before » avec le moteur v2 pour reconstruire v1. Les résultats avant sont conservés ; une reproduction v1 nécessite le code v1.

## Résultats REGEX v1 / v2

| Mesure | v1 | v2 | Delta |
|---|---|---|---|
| precision | 99.33 % | 100.00 % | +0.67 points |
| recall | 48.53 % | 52.77 % | +4.23 points |
| f1 | 65.21 % | 69.08 % | +3.88 points |
| TP | 149 | 162 | +13 |
| FP | 1 | 0 | -1 |
| FN | 158 | 145 | -13 |

FN corrigés : **13** ; nouveaux FN : **0** ; FP corrigés : **1** ; nouveaux FP : **0**.

## Résultats HYBRID v1 / v2

| Mesure | v1 | v2 | Delta |
|---|---|---|---|
| precision | 92.74 % | 94.23 % | +1.49 points |
| recall | 91.53 % | 95.77 % | +4.23 points |
| f1 | 92.13 % | 94.99 % | +2.86 points |
| TP | 281 | 294 | +13 |
| FP | 22 | 18 | -4 |
| FN | 26 | 13 | -13 |

FN corrigés : **13** ; nouveaux FN : **0** ; FP corrigés : **4** ; nouveaux FP : **0**.

## Les 13 FN structurés corrigés

La même liste est corrigée dans les modes REGEX et hybride ; chaque correspondance est exacte.

| Scénario | Catégorie | Valeur et label |
|---|---|---|
| ai_prompt_009 | ai_prompt | 84620197530 → NUMERO_COMPTE [42, 53) |
| contact_035 | contact | +33 (0)6 84 20 17 93 → TELEPHONE [37, 57) |
| contact_036 | contact | 91.64.08.27 → TELEPHONE [38, 49) |
| contact_038 | contact | +228 97 40 62 18 → TELEPHONE [16, 32) |
| hard_negative_052 | hard_negative | FICTTGLOXXX → BIC [42, 53) |
| identity_034 | identity | 18 août 1990 → DATE_NAISSANCE [42, 54) |
| identity_038 | identity | CI8842071 → NUMERO_CNI [41, 50) |
| mobile_money_009 | mobile_money | DEMOFRPPXXX → BIC [44, 55) |
| mobile_money_022 | mobile_money | ACC-5702846 → NUMERO_COMPTE [19, 30) |
| mobile_money_035 | mobile_money | 019746820531 → NUMERO_COMPTE [43, 55) |
| technical_026 | technical | QuotedFakeKey_684201abc → CLE_API [34, 57) |
| technical_027 | technical | QuotedFakeToken_684201abc → TOKEN_SECRET [30, 55) |
| technical_035 | technical | compte_prive_6842 → IDENTIFIANT_UTILISATEUR [11, 28) |

## FN restants

### Hybride : 13 occurrences

| Scénario | Catégorie | Valeur et label |
|---|---|---|
| african_context_006 | african_context | Sika Adomé → PERSONNE [0, 10) |
| african_context_042 | african_context | Coopérative Étoile des Plateaux → ORGANISATION [25, 56) |
| african_context_043 | african_context | Dodzi Ananou → PERSONNE [0, 12) |
| african_context_047 | african_context | Kokou Nambé → PERSONNE [13, 24) |
| african_context_048 | african_context | Mawéna → PERSONNE [13, 19) |
| ai_prompt_011 | ai_prompt | Dodzi Ananou → PERSONNE [15, 27) |
| hard_negative_041 | hard_negative | Flooz → ORGANISATION [0, 5) |
| hard_negative_042 | hard_negative | Mixx → ORGANISATION [38, 42) |
| hard_negative_043 | hard_negative | Atelier Nuage Vert → ORGANISATION [19, 37) |
| hard_negative_044 | hard_negative | Collectif Rivage Clair → ORGANISATION [33, 55) |
| identity_019 | identity | Louise d'Arven → PERSONNE [25, 39) |
| mobile_money_024 | mobile_money | Flooz → ORGANISATION [15, 20) |
| mobile_money_025 | mobile_money | Mixx → ORGANISATION [8, 12) |

### REGEX seul : 145 occurrences

Ces entités relèvent des labels NER. La liste exhaustive des 145 occurrences (ID, valeur, label et offsets) est conservée dans `REGEX_V2_RESULTS.json`, sous `modes.regex.remaining_fn`.

| Label | FN restants |
|---|---|
| LIEU | 34 |
| ORGANISATION | 14 |
| PERSONNE | 97 |

## FP corrigés et régressions sur le benchmark

Les différences sont calculées par (ID, label, start, end), pas uniquement par soustraction des comptes : **aucun nouveau FP ni nouveau FN** dans les deux modes. Aucune règle n’a donc introduit de nouveaux FP observés sur ce corpus.

| Scénario | Ancien FP hybride | Origine |
|---|---|---|
| hard_negative_007 | 2026-2027 → TELEPHONE [17, 26) | REGEX |
| hard_negative_052 | FICTTGLOXXX → AUTRE [42, 53) | NER |
| technical_026 | QuotedFakeKey_684201abc → AUTRE [34, 57) | NER |
| technical_027 | QuotedFakeToken_684201abc → AUTRE [30, 55) | NER |

Le FP REGEX de plage d’années disparaît. Trois FP NER disparaissent dans l’hybride parce que les nouveaux candidats structurés exacts prennent leur place avec la priorité REGEX **déjà existante**. Le modèle et la fusion ne sont pas modifiés.

### Les 18 FP hybrides restants

| Scénario | Valeur et label | Origine |
|---|---|---|
| african_context_006 | Sika Adomé → ORGANISATION [0, 10) | NER |
| african_context_042 | Coopérative Étoile des Plateau → ORGANISATION [25, 55) | NER |
| african_context_047 | Kokou Nambé → AUTRE [13, 24) | NER |
| contact_038 | PDF → AUTRE [41, 44) | NER |
| hard_negative_002 | HTTP 403 → AUTRE [30, 38) | NER |
| hard_negative_012 | UUID → AUTRE [3, 7) | NER |
| hard_negative_015 | IPv4. → AUTRE [48, 53) | NER |
| hard_negative_030 | RFC → AUTRE [22, 25) | NER |
| hard_negative_030 | HTTP → AUTRE [53, 57) | NER |
| hard_negative_042 | Mixx → AUTRE [38, 42) | NER |
| hard_negative_056 | UUID → AUTRE [37, 41) | NER |
| identity_019 | Louise d → PERSONNE [25, 33) | NER |
| identity_019 | Arven → PERSONNE [34, 39) | NER |
| mobile_money_024 | Flooz → LIEU [15, 20) | NER |
| mobile_money_025 | Mixx → AUTRE [8, 12) | NER |
| technical_002 | Bearer → AUTRE [15, 21) | NER |
| technical_022 | VPN → AUTRE [21, 24) | NER |
| technical_026 | KEY → AUTRE [29, 32) | NER |

## Restrictions constatées hors benchmark

L’absence de régression dans v1 ne signifie pas absence de changement restrictif ailleurs. Les sondes ci-dessous ont été exécutées sur le code v1 relu depuis Git (empreinte vérifiée contre la baseline) et sur v2. Elles distinguent les restrictions restantes des comportements finalement préservés :

| Cas | Texte | Détections v1 | Détections v2 |
|---|---|---|---|
| BIC en minuscules | BIC : zzzzfr2axxx | [{"label": "BIC", "text": "zzzzfr2axxx"}] | [] |
| CNI séparée par un saut de ligne | CNI<br>ZX9381704 | [{"label": "NUMERO_CNI", "text": "ZX9381704"}] | [{"label": "NUMERO_CNI", "text": "ZX9381704"}] |
| Compte séparé par un saut de ligne | compte bancaire<br>108573649201 | [{"label": "NUMERO_COMPTE", "text": "108573649201"}] | [{"label": "NUMERO_COMPTE", "text": "108573649201"}] |
| Téléphone ambigu au format de plage d’années | Téléphone : 2041-2042 | [{"label": "TELEPHONE", "text": "2041-2042"}] | [] |

Les restrictions restantes concernent la casse des BIC et les téléphones écrits comme une plage d’années. Les contextes explicites CNI/compte sur plusieurs lignes ont été préservés après détection de leur régression dans une version intermédiaire ; des tests les couvrent. Les deux pertes restantes doivent être évaluées sur le futur holdout ; elles ne sont pas masquées par le gain de F1.

## Limites et conclusion

- Les contextes bornés ne couvrent pas toutes les formulations naturelles. Un BIC distant reste ambigu et aucune existence bancaire n’est vérifiée.
- Un long nombre suivant « compte » peut avoir un autre sens ; les gardes sur quelques devises ne sont pas une compréhension sémantique.
- Les téléphones pointés qui sont aussi une IPv4 valide restent interprétés comme IP. Les plages 1xxx/2xxx avec tiret sont exclues sans décision contextuelle avancée.
- Les sauts de ligne et tabulations dans les nouveaux contextes distants BIC, les apostrophes dans les mots intermédiaires, formats nationaux supplémentaires et calendriers complets restent limités.
- Les 13 FN NER et les 18 FP NER hybrides restants sont hors du périmètre de cette expérience. Aucune suppression d’AUTRE ni Task B.
- Les 142 tests sont des cas de développement, pas un holdout indépendant.

**Conclusion : les 13 FN structurés et le FP REGEX ciblés sont corrigés, sans nouvelle erreur sur Benchmark v1. La généralisation reste à confirmer sur un holdout indépendant, en incluant les restrictions observées ci-dessus.**

## Livrables et conservation

- Code modifié : `backend/app/detectors/regex_detector.py` uniquement côté moteur.
- Tests ajoutés : `backend/tests/test_regex_v2.py`.
- Documentation mise à jour : `README.md`, `backend/README.md`.
- Rapport : `docs/experiments/REGEX_V2_EXPERIMENT.md`.
- Résultats archivés : [REGEX_V2_RESULTS.json](REGEX_V2_RESULTS.json) (résumés avant/après, versions/empreintes, différences FP/FN, sondes de restriction).
- Sorties détaillées locales conservées dans `benchmark/results/regex_v2_before/` et `benchmark/results/regex_v2/`, ignorées par Git. Les rapports et la baseline v1 historiques ne sont pas écrasés.
