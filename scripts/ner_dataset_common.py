"""Primitives stdlib du dataset : spans, BIO, empreintes et similarité lexicale."""
from collections import Counter, defaultdict
from difflib import SequenceMatcher
import hashlib
import json
from pathlib import Path
import re
import statistics
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
HOME = ROOT / 'datasets/anonymis_ner_v1'
CANONICAL = HOME / 'processed/canonical.jsonl'
LABELS = ('PERSONNE', 'ORGANISATION', 'LIEU', 'AUTRE')
SPLITS = ('train', 'validation', 'test_internal')
SEED = 20260925
TOKEN = re.compile(r'\w+|[^\w\s]', re.UNICODE)
HISTORICAL = {
    'benchmark/data/benchmark_v1.jsonl': '1b06f9a757293e439a52b29d4f5e51a3efd2fae027c54dbf7b5e99be6e252dc1',
    'benchmark/holdout/holdout_v1.jsonl': '955eb2574ad9ee563019dca65ff845b5a0902b337bb5b17c0c4bc845d54c1086',
    'benchmark/ner_dev/ner_dev_v1.jsonl': '23d9cfa26433c0c739d3c6dc2296bc177597541c34602ad9d397c857bb15ba13',
}


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def write_new(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def load(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]


def jsonl_bytes(samples):
    return ''.join(json.dumps(s, ensure_ascii=False, separators=(',', ':')) + '\n' for s in samples).encode('utf-8')


def write_jsonl(path, samples):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(jsonl_bytes(samples))


def normalize(text):
    text = unicodedata.normalize('NFKC', text).casefold()
    text = text.translate(str.maketrans({'’': "'", '‘': "'", '–': '-', '—': '-', '‑': '-'}))
    return ' '.join(text.split())


def skeleton(sample):
    text = sample['text']
    for entity in reversed(sample['entities']):
        text = text[:entity['start']] + ' ENTITE ' + text[entity['end']:]
    return normalize(text)


def validate_sample(sample):
    if set(sample) != {'id', 'text', 'entities', 'category', 'source', 'metadata'}:
        raise ValueError('Champs canoniques invalides')
    for name in ('id', 'text', 'category', 'source'):
        if not isinstance(sample[name], str) or not sample[name].strip():
            raise ValueError(f'Champ vide : {name}')
    if sample['source'] != 'synthetic_template' or not isinstance(sample['metadata'], dict):
        raise ValueError('Provenance invalide')
    if set(sample['metadata']) != {'template_id', 'variant', 'editorial_context', 'country_context', 'slot_values'}:
        raise ValueError('Métadonnées invalides ou Task B introduite')
    if sample['metadata']['editorial_context'] not in ('african_context', 'other_context'):
        raise ValueError('Contexte éditorial inconnu')
    if type(sample['metadata']['variant']) is not int or not 0 <= sample['metadata']['variant'] < 6:
        raise ValueError('Variante invalide')
    if not isinstance(sample['entities'], list):
        raise ValueError('Liste de spans requise')
    previous_end = 0
    for e in sample['entities']:
        if set(e) != {'text', 'label', 'start', 'end'} or e['label'] not in LABELS:
            raise ValueError('Annotation invalide')
        if type(e['start']) is not int or type(e['end']) is not int:
            raise ValueError('Offsets entiers requis')
        if not previous_end <= e['start'] < e['end'] <= len(sample['text']):
            raise ValueError('Spans hors limites ou chevauchants')
        if sample['text'][e['start']:e['end']] != e['text'] or e['text'] != e['text'].strip():
            raise ValueError('Texte du span incorrect')
        previous_end = e['end']


def to_bio(sample):
    tokens, offsets, tags = [], [], []
    entities = sample['entities']
    for token in TOKEN.finditer(sample['text']):
        overlaps = [e for e in entities if e['start'] < token.end() and token.start() < e['end']]
        if overlaps:
            e = overlaps[0]
            if len(overlaps) != 1 or token.start() < e['start'] or token.end() > e['end']:
                raise ValueError('Frontière de span au milieu d’un token')
            tag = ('B-' if token.start() == e['start'] else 'I-') + e['label']
        else:
            tag = 'O'
        tokens.append(token.group())
        offsets.append([token.start(), token.end()])
        tags.append(tag)
    row = {'id': sample['id'], 'tokens': tokens, 'offsets': offsets, 'ner_tags': tags}
    if from_bio(sample['text'], row) != entities:
        raise ValueError('BIO ne reconstruit pas exactement les spans')
    return row


def from_bio(text, row):
    if not len(row['tokens']) == len(row['offsets']) == len(row['ner_tags']):
        raise ValueError('Longueurs BIO différentes')
    result, active, previous_end = [], None, 0
    for token, (start, end), tag in zip(row['tokens'], row['offsets'], row['ner_tags'], strict=True):
        if type(start) is not int or type(end) is not int or not previous_end <= start < end <= len(text):
            raise ValueError('Offsets BIO invalides')
        if text[start:end] != token:
            raise ValueError('Token incorrect')
        previous_end = end
        if tag == 'O':
            active = None
            continue
        if not re.fullmatch(r'[BI]-(PERSONNE|ORGANISATION|LIEU|AUTRE)', tag):
            raise ValueError('Tag BIO inconnu')
        label = tag[2:]
        if tag.startswith('B-'):
            active = {'text': token, 'label': label, 'start': start, 'end': end}
            result.append(active)
        elif active is None or active['label'] != label:
            raise ValueError('I sans B compatible')
        else:
            active['end'] = end
            active['text'] = text[active['start']:end]
    return result


def validate(samples):
    ids, texts = set(), set()
    for sample in samples:
        validate_sample(sample)
        to_bio(sample)
        if sample['id'] in ids or normalize(sample['text']) in texts:
            raise ValueError('ID ou texte normalisé dupliqué')
        ids.add(sample['id'])
        texts.add(normalize(sample['text']))
    if not samples:
        raise ValueError('Corpus vide')


def protection():
    expected = dict(HISTORICAL)
    for path in ('experiments/ner_v2/ARTIFACTS_SHA256.json', 'experiments/ner_model_benchmark_v1/ARTIFACTS_SHA256.json'):
        expected.update(read(ROOT / path))
        expected[path] = sha(ROOT / path)
    expected.update(read(ROOT / 'experiments/ner_v2/results/dev_v1/metadata.json')['source_sha256'])
    old = read(ROOT / 'benchmark/holdout/manifest_v1.json')
    # Le validateur historique protège également l'extension et les fixtures.
    import sys
    sys.path[:0] = [str(ROOT), str(ROOT / 'backend')]
    from benchmark.holdout.manage import verify
    verify()
    for name, digest in expected.items():
        if sha(ROOT / name) != digest:
            raise ValueError(f'Fichier historique modifié : {name}')
    return expected


def profile(text):
    words = re.findall(r'\w+|[^\w\s]', normalize(text))
    return words, Counter(words), set(zip(words, words[1:], words[2:]))


def similarity(left, right):
    a, ac, ag = left
    b, bc, bg = right
    if a == b:
        return {'sequence_ratio': 1.0, 'trigram_jaccard': 1.0}
    if not a or not b:
        return None
    common = sum(min(n, bc.get(w, 0)) for w, n in ac.items())
    upper = 2 * common / (len(a) + len(b))
    union = len(ag | bg)
    jaccard = len(ag & bg) / union if union else 0
    ratio = SequenceMatcher(None, a, b, autojunk=False).ratio() if upper >= .9 else 0
    if ratio >= .9 or jaccard >= .75:
        return {'sequence_ratio': ratio, 'trigram_jaccard': jaccard}
    return None


def near_pairs(samples):
    # Une seule comparaison par paire de formes uniques ; expansion exacte des IDs ensuite.
    result = {}
    for view in ('text', 'skeleton'):
        forms = defaultdict(list)
        for sample in samples:
            value = normalize(sample['text']) if view == 'text' else skeleton(sample)
            forms[value].append(sample['id'])
        values = list(forms)
        profiles = [profile(value) for value in values]
        for i, value in enumerate(values):
            group = forms[value]
            for a in range(len(group)):
                for b in range(a + 1, len(group)):
                    key = tuple(sorted((group[a], group[b])))
                    result.setdefault(key, {})[view] = {'sequence_ratio': 1.0, 'trigram_jaccard': 1.0}
            for j in range(i):
                score = similarity(profiles[i], profiles[j])
                if score:
                    for left in group:
                        for right in forms[values[j]]:
                            result.setdefault(tuple(sorted((left, right))), {})[view] = score
        print(f'Similarités internes : {view}, {len(values)} formes, {len(result)} paires cumulées', flush=True)
    return [{'left': a, 'right': b, 'evidence': score} for (a, b), score in sorted(result.items())]


def stats(samples):
    lengths = [len(TOKEN.findall(s['text'])) for s in samples]
    words = [w.casefold() for s in samples for w in re.findall(r'\w+', s['text'])]
    freq = Counter((e['label'], normalize(e['text'])) for s in samples for e in s['entities'])
    contexts = defaultdict(Counter)
    for s in samples:
        for e in s['entities']:
            contexts[s['metadata']['editorial_context']][e['label']] += 1
    return {'scenarios': len(samples), 'entities': sum(len(s['entities']) for s in samples),
            'labels': dict(Counter(e['label'] for s in samples for e in s['entities'])),
            'tokens': sum(lengths), 'token_length_mean': statistics.mean(lengths),
            'token_length_median': statistics.median(lengths), 'token_length_min': min(lengths),
            'token_length_max': max(lengths), 'token_length_p95': sorted(lengths)[int(.95 * (len(lengths)-1))],
            'character_length_mean': statistics.mean(len(s['text']) for s in samples),
            'multi_entity_scenarios': sum(len(s['entities']) > 1 for s in samples),
            'negative_scenarios': sum(not s['entities'] for s in samples),
            'categories': dict(Counter(s['category'] for s in samples)),
            'sources': dict(Counter(s['source'] for s in samples)),
            'editorial_contexts': dict(Counter(s['metadata']['editorial_context'] for s in samples)),
            'country_contexts': dict(Counter(s['metadata']['country_context'] for s in samples)),
            'labels_by_editorial_context': {k: dict(v) for k, v in contexts.items()},
            'word_tokens': len(words), 'word_types': len(set(words)), 'type_token_ratio': len(set(words))/len(words),
            'unique_templates': len({s['metadata']['template_id'] for s in samples}),
            'unique_skeletons': len({skeleton(s) for s in samples}),
            'max_variants_per_template': max(Counter(s['metadata']['template_id'] for s in samples).values()),
            'entity_frequencies': [{'label': label, 'text_normalized': value, 'count': n} for (label, value), n in freq.most_common()]}
