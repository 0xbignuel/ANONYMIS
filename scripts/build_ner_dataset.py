"""Assembler uniquement les ressources éditoriales nouvelles et dériver le BIO."""
from collections import Counter
import re
from ner_dataset_common import HOME, CANONICAL, SEED, jsonl_bytes, normalize, protection, read, to_bio, validate, write_jsonl, write_new

SLOT = re.compile(r'\{([A-Z0-9_]+)\}')
TYPES = {'P': 'PERSONNE', 'P2': 'PERSONNE', 'ORG': 'ORGANISATION', 'ORG2': 'ORGANISATION',
         'BRAND_ORG': 'ORGANISATION', 'LOC': 'LIEU', 'LOC2': 'LIEU', 'COUNTRY': 'LIEU',
         'QUARTER': 'LIEU', 'REGION': 'LIEU', 'WORK': 'AUTRE', 'WORK2': 'AUTRE'}


class Names:
    def __init__(self, lexicon):
        self.lexicon = lexicon
        self.counts = Counter()

    def person(self):
        i = self.counts['person']
        self.counts['person'] += 1
        first, last = self.lexicon['first_names'], self.lexicon['last_names']
        return first[i % len(first)] + ' ' + last[((i // len(first)) + 17 * (i % len(first))) % len(last)]

    def org(self, context, template, slot):
        i = self.counts['org']
        self.counts['org'] += 1
        nouns, adjectives = self.lexicon['org_nouns'], self.lexicon['org_adjectives']
        name = nouns[i % len(nouns)] + ' ' + adjectives[(i // len(nouns)) % len(adjectives)]
        prefix = template[:template.index('{' + slot + '}')].casefold()[-40:]
        if 'banque fictive' in prefix:
            return 'Banque des ' + name
        if 'association' in prefix:
            return 'Association des ' + name
        if 'opérateur' in prefix:
            return 'Télécom des ' + name
        forms = [lambda: 'Atelier des ' + name, lambda: 'Université des ' + name,
                 lambda: 'Banque des ' + name, lambda: 'Association des ' + name,
                 lambda: 'Union des ' + name, lambda: 'Institut des ' + name,
                 lambda: 'Agence des ' + name, lambda: 'Coopérative des ' + name,
                 lambda: 'Fondation ' + self.person(),
                 lambda: 'Centre ' + context['cities'][i % len(context['cities'])] + ' des ' + name,
                 lambda: 'École ' + self.person(),
                 lambda: 'ONG ' + ''.join(chr(65 + ((i // (26**j)) % 26)) for j in (2, 1, 0)),
                 lambda: 'Nora' + ''.join(chr(97 + ((i // (26**j)) % 26)) for j in (1, 0)),
                 lambda: 'Services financiers des ' + name,
                 lambda: 'Direction publique des ' + name,
                 lambda: 'Office régional des ' + name]
        return forms[i % len(forms)]()

    def work(self):
        i = self.counts['work']
        self.counts['work'] += 1
        if i % 17 == 0:
            return ('JSON', 'NOVA', 'V2', 'AUBE', 'ÉCHO', 'SQL')[(i // 17) % 6]
        nouns, complements = self.lexicon['work_nouns'], self.lexicon['work_complements']
        return nouns[i % len(nouns)] + ' ' + complements[(i // len(nouns)) % len(complements)]


def build():
    lexicon = read(HOME / 'raw/lexicon.json')
    names, counts = Names(lexicon), Counter()
    samples, rejected, seen = [], [], set()
    category = None
    templates = []
    for line in (HOME / 'raw/templates.txt').read_text(encoding='utf-8').splitlines():
        if not line.strip():
            continue
        if line.startswith('# '):
            category = line[2:]
            continue
        if not category:
            raise ValueError('Catégorie manquante')
        counts[category] += 1
        templates.append((f'{category}_{counts[category]:03}', category, line))
    for index, (template_id, category, template) in enumerate(templates):
        for variant in range(6):
            contexts = [c for c in lexicon['contexts'] if c['group'] == ('african_context' if variant < 3 else 'other_context')]
            context = contexts[(index * 3 + variant % 3) % len(contexts)]
            serial = index * 6 + variant
            values, entities, parts, end, cursor = {}, [], [], 0, 0
            for match in SLOT.finditer(template):
                slot = match[1]
                if slot not in values:
                    if slot in ('P', 'P2'):
                        value = names.person()
                    elif slot in ('ORG', 'ORG2'):
                        value = names.org(context, template, slot)
                    elif slot in ('WORK', 'WORK2'):
                        value = names.work()
                    elif slot in ('LOC', 'LOC2'):
                        value = context['cities'][(serial + (3 if slot == 'LOC2' else 0)) % len(context['cities'])]
                    elif slot in ('COUNTRY', 'REGION', 'QUARTER'):
                        value = context[slot.lower()]
                    elif slot in ('BRAND', 'BRAND_ORG'):
                        value = lexicon['brands'][variant]
                    elif slot == 'TERM':
                        value = lexicon['technical_terms'][serial % len(lexicon['technical_terms'])]
                    elif slot == 'CODE':
                        value = f'EX{serial + 101:04}'
                    elif slot == 'COMMON':
                        value = lexicon['common_words'][variant]
                    else:
                        raise ValueError(f'Slot inconnu : {slot}')
                    values[slot] = value
                value = values[slot]
                prefix = template[cursor:match.start()]
                parts.extend((prefix, value))
                end += len(prefix)
                if slot in TYPES:
                    entities.append({'text': value, 'label': TYPES[slot], 'start': end, 'end': end + len(value)})
                end += len(value)
                cursor = match.end()
            parts.append(template[cursor:])
            text = ''.join(parts)
            sample = {'id': f'anv1_{template_id}_{variant:02}', 'text': text, 'entities': entities,
                      'category': category, 'source': 'synthetic_template',
                      'metadata': {'template_id': template_id, 'variant': variant,
                                   'editorial_context': context['group'], 'country_context': context['country'], 'slot_values': values}}
            norm = normalize(text)
            if norm in seen:
                rejected.append({'id': sample['id'], 'reason': 'normalized_duplicate'})
            else:
                seen.add(norm)
                samples.append(sample)
    validate(samples)
    return samples, {'seed': SEED, 'templates': len(templates), 'categories_templates': dict(counts),
                     'generated_candidates': len(templates)*6, 'retained': len(samples), 'rejected': rejected}


if __name__ == '__main__':
    if CANONICAL.exists() or (HOME / 'MANIFEST.json').exists():
        raise SystemExit('Dataset déjà construit : aucune réécriture v1 ; créer une nouvelle version.')
    protected = protection()
    samples, log = build()
    write_new(HOME / 'raw/protection_before.json', protected)
    write_jsonl(CANONICAL, samples)
    write_jsonl(HOME / 'processed/canonical.bio.jsonl', [to_bio(s) for s in samples])
    write_new(HOME / 'processed/build_log.json', log)
    print(log)
