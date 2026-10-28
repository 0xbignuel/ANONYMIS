"""Copie explicite, en lecture seule, des listes lexicales autorisées de v1."""
from ner_dataset_v2_1 import HOME, ROOT, read, write_new, guard


def prepare():
    guard()
    old = read(ROOT / 'datasets/anonymis_ner_v1/raw/lexicon.json')
    result = read(HOME / 'raw/lexicon_extensions.json')
    result.update(first=old['first_names'], last=old['last_names'],
        african=[c['country'] for c in old['contexts'] if c['group'] == 'african_context'],
        other=[c['country'] for c in old['contexts'] if c['group'] == 'other_context'],
        cities={c['country']: c['cities'] for c in old['contexts']})
    write_new(HOME / 'raw/lexicon.json', result)


if __name__ == '__main__':
    prepare()
