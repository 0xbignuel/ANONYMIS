"""Split par composantes de templates/textes proches, jamais ligne par ligne."""
from collections import Counter, defaultdict
import random
from ner_dataset_common import HOME, CANONICAL, SEED, SPLITS, load, near_pairs, to_bio, validate, write_jsonl, write_new


def group_samples(samples, pairs):
    parents = {s['id']: s['id'] for s in samples}
    def find(value):
        while parents[value] != value:
            parents[value] = parents[parents[value]]
            value = parents[value]
        return value
    def union(left, right):
        a, b = find(left), find(right)
        parents[max(a, b)] = min(a, b)
    templates = {}
    for s in samples:
        template = s['metadata']['template_id']
        if template in templates:
            union(s['id'], templates[template])
        else:
            templates[template] = s['id']
    for pair in pairs:
        union(pair['left'], pair['right'])
    groups = defaultdict(list)
    for s in samples:
        groups[find(s['id'])].append(s)
    return list(groups.values())


def assign(groups):
    rng = random.Random(SEED)
    groups = list(groups)
    rng.shuffle(groups)
    groups.sort(key=len, reverse=True)
    total = sum(map(len, groups))
    ratios = dict(zip(SPLITS, (.7, .15, .15)))
    category_total = Counter(s['category'] for group in groups for s in group)
    used = {split: Counter() for split in SPLITS}
    counts = Counter()
    result = {split: [] for split in SPLITS}
    for group in groups:
        cats = Counter(s['category'] for s in group)
        def cost(split):
            # Variation d'erreur quadratique normalisée ; tailles et catégories.
            target = total * ratios[split]
            score = ((counts[split]+len(group)-target)**2 - (counts[split]-target)**2) / target
            for cat, n in cats.items():
                target_cat = category_total[cat] * ratios[split]
                score += ((used[split][cat]+n-target_cat)**2 - (used[split][cat]-target_cat)**2) / target_cat
            return score
        split = min(SPLITS, key=cost)
        result[split].extend(group)
        counts[split] += len(group)
        used[split].update(cats)
    return {split: sorted(rows, key=lambda s: s['id']) for split, rows in result.items()}


if __name__ == '__main__':
    if any((HOME / f'{split}.jsonl').exists() for split in SPLITS) or (HOME / 'MANIFEST.json').exists():
        raise SystemExit('Splits existants : aucune réécriture v1.')
    samples = load(CANONICAL)
    validate(samples)
    pairs = near_pairs(samples)
    groups = group_samples(samples, pairs)
    splits = assign(groups)
    write_new(HOME / 'processed/internal_similarity.json', pairs)
    write_new(HOME / 'processed/groups.json', [[s['id'] for s in g] for g in groups])
    for split, rows in splits.items():
        write_jsonl(HOME / f'{split}.jsonl', rows)
        write_jsonl(HOME / 'processed' / f'{split}.bio.jsonl', [to_bio(s) for s in rows])
    write_new(HOME / 'processed/split_assignment.json', {s['id']: split for split, rows in splits.items() for s in rows})
    print({split: len(rows) for split, rows in splits.items()})
