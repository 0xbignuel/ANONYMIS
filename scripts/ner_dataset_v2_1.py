"""Construction v2 indépendante ; seules les primitives génériques v1 sont importées."""
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
import re

from ner_dataset_common import (ROOT, LABELS, SPLITS, TOKEN, load, read, sha,
    normalize, skeleton, to_bio, validate, jsonl_bytes, write_jsonl, write_new,
    protection, near_pairs)
from split_ner_dataset import group_samples, assign

HOME = ROOT / 'datasets/anonymis_ner_v2_1'
SLOT = re.compile(r'\{([A-Z]+)(?::(bare|def|de|a))?\}')
VOWELS = 'aàâäeéèêëiîïoôöuùûüyÿœæ'
Y_CONSONANT_FIRST_NAMES = frozenset({'Yasmina', 'Yaovi', 'Yawa', 'Yérim'})
QUOTED_O = {
    'conversation': 'Le statut « mode debug » est resté affiché après la fermeture de la fenêtre.',
    'professional': 'La mention « version de travail » doit être retirée avant l’envoi final.',
    'support': 'Le message « connexion refusée » apparaît après la seconde tentative.',
    'documentation': 'Dans cet exemple, « retry » désigne le nombre de tentatives supplémentaires.',
    'ai_prompt': 'Conserve l’expression « valeur par défaut » telle quelle dans ta réponse.',
    'finance': 'La ligne « montant net » est distincte des frais dans le récapitulatif.',
    'mobile_money': 'Le terminal affiche « en cours » tant que la confirmation n’est pas revenue.',
    'administrative': 'La case « pièce reçue » est cochée après le contrôle du dossier.',
    'notes': 'Note aussi « à vérifier » près de la ligne qui demande un retour.',
    'development': 'Le journal contient « mode debug » seulement pendant l’exécution locale.',
    'ordinary': 'Sur l’étiquette, « fragile » indique simplement la façon de porter le carton.',
    'cultural': 'Le programme affiche « entrée libre » sous l’horaire de la séance.',
}
POSITIVE_TECHNICAL = {
    'professional': 'Le fichier JSON joint servira uniquement à contrôler la structure de l’export.',
    'support': 'La trace HTTP jointe permet de situer le moment où la réponse devient indisponible.',
    'documentation': 'L’exemple YAML doit rester court afin que chaque option soit vérifiable.',
    'ai_prompt': 'Tu peux employer JSON dans l’exemple, sans inventer de valeur sensible.',
    'finance': 'Le rapprochement CSV sera relu avant la clôture du tableau.',
    'mobile_money': 'Le statut HTTP n’est consulté qu’après avoir vérifié le reçu du terminal.',
    'administrative': 'Le formulaire PDF est conservé avec les annexes destinées au suivi.',
    'notes': 'Ajouter la référence UUID dans le suivi technique, sans la recopier dans le message.',
    'development': 'Le test SQL couvre aussi le résultat vide attendu dans ce cas précis.',
}


@dataclass(frozen=True)
class Name:
    text: str
    label: str
    article: str = ''  # '', le, la, les ; trait lexical, jamais deviné après rendu.
    elide: bool | None = None


def prefix(name, relation):
    """Sous-ensemble déclaré : noms singuliers/pluriels à article lexical connu."""
    vowel = name.elide if name.elide is not None else name.text[0].casefold() in VOWELS
    article = name.article
    if relation == 'bare':
        return ''
    if article not in ('', 'le', 'la', 'les'):
        raise ValueError('Article non pris en charge')
    if relation == 'def':
        return ("l'" if vowel and article in ('le', 'la') else article + ' ') if article else ''
    if relation == 'de':
        if article == 'les':
            return 'des '
        if article and vowel:
            return "de l'"
        return {'le': 'du ', 'la': 'de la '}.get(article, "d'" if vowel else 'de ')
    if relation == 'a':
        if article == 'les':
            return 'aux '
        if article and vowel:
            return "à l'"
        return {'le': 'au ', 'la': 'à la '}.get(article, 'à ')
    raise ValueError(f'Relation inconnue : {relation}')


def render(template, names):
    """Construire les morceaux naturels, puis calculer les offsets en une passe."""
    chunks = []
    cursor = 0
    for match in SLOT.finditer(template):
        chunks.append((template[cursor:match.start()], None))
        name = names[match[1]]
        chunks.append((prefix(name, match[2] or 'bare'), None))
        chunks.append((name.text, name.label or None))
        cursor = match.end()
    chunks.append((template[cursor:], None))
    text = ''.join(value for value, _ in chunks)
    entities, offset = [], 0
    for value, label in chunks:
        if label:
            entities.append({'text': value, 'label': label, 'start': offset, 'end': offset + len(value)})
        offset += len(value)
    return text, entities


def presentation(template, variant):
    """Varier la forme d'un titre avant le rendu des offsets, jamais après."""
    if '{WORK}' not in template:
        return template
    if variant % 6 == 0:
        return template
    if variant % 6 == 1:
        return template.replace('« {WORK} »', '"{WORK}"')
    if variant % 6 in (2, 3):
        return template.replace('« {WORK} »', '{WORK}')
    if variant % 6 == 4:
        return template.replace('« {WORK} »', 'l’œuvre {WORK}')
    return template.replace('« {WORK} »', 'le titre {WORK}')


def guard():
    expected = protection()
    manifest = ROOT / 'datasets/anonymis_ner_v1/MANIFEST.json'
    expected.update(read(manifest)['files_sha256'])
    # Le manifeste v1 lui-même et les documents ajoutés après son gel sont protégés.
    for path in (ROOT / 'datasets/anonymis_ner_v1').rglob('*'):
        if path.is_file():
            expected.setdefault(path.relative_to(ROOT).as_posix(), sha(path))
    review = ROOT / 'docs/experiments/NER_DATASET_V1_REVIEW.md'
    if review.exists():
        expected[review.relative_to(ROOT).as_posix()] = sha(review)
    # v2 est également gelée : aucun correctif v2.1 ne doit la toucher.
    v2_manifest = ROOT / 'datasets/anonymis_ner_v2/MANIFEST.json'
    expected.update(read(v2_manifest)['files_sha256'])
    for path in (ROOT / 'datasets/anonymis_ner_v2').rglob('*'):
        if path.is_file():
            expected.setdefault(path.relative_to(ROOT).as_posix(), sha(path))
    v2_report = ROOT / 'docs/experiments/NER_DATASET_V2_REPORT.md'
    expected[v2_report.relative_to(ROOT).as_posix()] = sha(v2_report)
    for name, digest in expected.items():
        if sha(ROOT / name) != digest:
            raise ValueError(f'Historique modifié : {name}')
    before = HOME / 'processed/protected_before.json'
    if before.exists():
        for name, digest in read(before).items():
            if sha(ROOT / name) != digest:
                raise ValueError(f'Empreinte avant/après différente : {name}')
    return expected


def templates():
    rows = []
    for sign in ('positive', 'negative'):
        category = None
        counts = Counter()
        for line in (HOME / 'raw' / f'{sign}.txt').read_text(encoding='utf-8').splitlines():
            if not line.strip() or line.startswith('#'):
                continue
            if line.startswith('[') and line.endswith(']'):
                category = line[1:-1]
                continue
            if not category:
                raise ValueError('Catégorie manquante')
            counts[category] += 1
            rows.append((sign, category, f'v2_{sign}_{category}_{counts[category]:03}', line))
    return rows


def build():
    lexicon = read(HOME / 'raw/lexicon.json')
    negative_tails = read(HOME / 'raw/negative_tails.json')
    samples = []
    person_index = org_index = work_index = 0
    for serial, (sign, category, template_id, template) in enumerate(templates()):
        for variant in range(6 if sign == 'positive' else 4):
            african = variant % 2 == 0
            countries = lexicon['african'] if african else lexicon['other']
            country = countries[(serial + variant // 2) % len(countries)]
            names = {}
            current_template = presentation(template, variant)
            for slot in dict.fromkeys(m[1] for m in SLOT.finditer(current_template)):
                if slot in ('P', 'Q'):
                    first = lexicon['first'][person_index % len(lexicon['first'])]
                    last = lexicon['last'][(person_index // len(lexicon['first']) + 13 * person_index) % len(lexicon['last'])]
                    names[slot] = Name(first + ' ' + last, 'PERSONNE', elide=False if first in Y_CONSONANT_FIRST_NAMES else None)
                    person_index += 1
                elif slot in ('ORG', 'ORGX'):
                    stem, article = lexicon['org_heads'][org_index % len(lexicon['org_heads'])]
                    brand = lexicon['syllables'][org_index % len(lexicon['syllables'])] + lexicon['endings'][org_index // len(lexicon['syllables']) % len(lexicon['endings'])]
                    names[slot] = Name(stem + ' ' + brand, 'ORGANISATION', article)
                    org_index += 1
                elif slot in ('LOC', 'LOCX'):
                    cities = lexicon['cities'][country]
                    names[slot] = Name(cities[(serial * 3 + variant + (slot == 'LOCX')) % len(cities)], 'LIEU')
                elif slot == 'COUNTRY':
                    names[slot] = Name(country, 'LIEU', lexicon['country_articles'][country])
                elif slot in ('WORK', 'BOOK'):
                    title = lexicon['title_heads'][work_index % len(lexicon['title_heads'])] + ' ' + lexicon['title_ends'][work_index // len(lexicon['title_heads']) % len(lexicon['title_ends'])]
                    names[slot] = Name(title, 'AUTRE')
                    work_index += 1
                else:
                    raise ValueError(f'Slot inconnu : {slot}')
            text, entities = render(current_template, names)
            # Les négatifs sans slot gardent quatre suites sémantiques différentes ;
            # elles évitent les clones exacts de la même base sans varier seulement un code.
            if sign == 'negative':
                text += ' ' + negative_tails[category][variant]
            # Contre-exemple O cité, partagé entre les signes, produit avant tout offset.
            if variant % 4 == 0:
                text += ' ' + QUOTED_O[category]
            # Ajout contextuel ciblé aux seuls registres où les termes techniques sont naturels.
            if sign == 'positive' and variant == 1 and category in POSITIVE_TECHNICAL:
                text += ' ' + POSITIVE_TECHNICAL[category]
            samples.append({'id': f'{template_id}_{variant:02}', 'text': text, 'entities': entities,
                'category': category, 'source': 'synthetic_template', 'metadata': {
                    'template_id': template_id, 'variant': variant,
                    'editorial_context': 'african_context' if african else 'other_context',
                    'country_context': country, 'slot_values': {k: n.text for k, n in names.items()}}})
    validate(samples)
    return samples


def check_freeze():
    frozen = read(HOME / 'DATA_FREEZE.json')
    for name, digest in frozen['files_sha256'].items():
        if sha(ROOT / name) != digest:
            raise ValueError(f'Gel v2 modifié : {name}')
    return frozen


def base_samples(samples):
    tails = read(HOME / 'raw/negative_tails.json')
    result = []
    for row in samples:
        if row['entities']:
            result.append(row)
            continue
        tail = tails[row['category']][row['metadata']['variant'] % 4]
        text = row['text'].replace(' ' + tail, '', 1)
        if row['metadata']['variant'] % 4 == 0:
            text = text.replace(' ' + QUOTED_O[row['category']], '', 1)
        if text == row['text']:
            raise ValueError('Suite négative v2.1 invalide')
        result.append({**row, 'text': text})
    return result


def verify(reproduce=True):
    guard()
    check_freeze()
    samples = load(HOME / 'processed/canonical.jsonl')
    validate(samples)
    if jsonl_bytes([to_bio(s) for s in samples]) != (HOME / 'processed/canonical.bio.jsonl').read_bytes():
        raise ValueError('BIO canonique différent')
    pairs = read(HOME / 'processed/internal_similarity.json')
    groups = group_samples(samples, pairs + read(HOME / 'processed/base_similarity.json'))
    splits = assign(groups)
    if sorted(s['id'] for rows in splits.values() for s in rows) != sorted(s['id'] for s in samples):
        raise ValueError('Partition incomplète')
    for split, rows in splits.items():
        if jsonl_bytes(rows) != (HOME / f'{split}.jsonl').read_bytes():
            raise ValueError('Split non reproductible')
        if jsonl_bytes([to_bio(s) for s in rows]) != (HOME / f'processed/{split}.bio.jsonl').read_bytes():
            raise ValueError('BIO split différent')
    if reproduce and jsonl_bytes(build()) != (HOME / 'processed/canonical.jsonl').read_bytes():
        raise ValueError('Génération non reproductible')
    manifest = HOME / 'MANIFEST.json'
    if manifest.exists():
        for name, digest in read(manifest)['files_sha256'].items():
            if sha(ROOT / name) != digest:
                raise ValueError(f'Manifeste v2 différent : {name}')
    return samples, splits


def freeze_data():
    if (HOME / 'DATA_FREEZE.json').exists() or (HOME / 'processed/canonical.jsonl').exists():
        raise SystemExit('Construction existante : aucune réécriture.')
    expected = guard()
    if not (HOME / 'processed/protected_before.json').exists():
        write_new(HOME / 'processed/protected_before.json', expected)
    samples = build()
    pairs = near_pairs(samples)
    base_pairs = near_pairs(base_samples(samples))
    groups = group_samples(samples, pairs + base_pairs)
    splits = assign(groups)
    write_jsonl(HOME / 'processed/canonical.jsonl', samples)
    write_jsonl(HOME / 'processed/canonical.bio.jsonl', [to_bio(s) for s in samples])
    write_new(HOME / 'processed/internal_similarity.json', pairs)
    write_new(HOME / 'processed/base_similarity.json', base_pairs)
    write_new(HOME / 'processed/groups.json', [[s['id'] for s in g] for g in groups])
    write_new(HOME / 'processed/split_assignment.json', {s['id']: k for k, rows in splits.items() for s in rows})
    for split, rows in splits.items():
        write_jsonl(HOME / f'{split}.jsonl', rows)
        write_jsonl(HOME / f'processed/{split}.bio.jsonl', [to_bio(s) for s in rows])
    # Les journaux d'exécution sont transitoires et ne font pas partie d'un dataset gelé.
    files = [p for p in HOME.rglob('*') if p.is_file() and p.name not in {'build.log', 'build.err.log'}]
    files += [Path(__file__), ROOT / 'scripts/ner_dataset_common.py', ROOT / 'scripts/split_ner_dataset.py']
    files += [ROOT / 'scripts/audit_ner_dataset_v2_1.py', ROOT / 'scripts/prepare_ner_v2_1_lexicon.py', ROOT / 'benchmark/tests/test_ner_dataset_v2_1.py']
    write_new(HOME / 'DATA_FREEZE.json', {'frozen_at': datetime.now(timezone.utc).isoformat(),
        'files_sha256': {p.relative_to(ROOT).as_posix(): sha(p) for p in sorted(set(files))}})
    guard()
    print({k: len(v) for k, v in splits.items()}, flush=True)


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('command', choices=['snapshot', 'build-freeze', 'verify'])
    args = parser.parse_args()
    if args.command == 'snapshot':
        write_new(HOME / 'processed/protected_before.json', guard())
    elif args.command == 'build-freeze':
        freeze_data()
    else:
        rows, splits = verify()
        print({'scenarios': len(rows), 'reproduction': 'PASS', 'integrity': 'PASS'})
