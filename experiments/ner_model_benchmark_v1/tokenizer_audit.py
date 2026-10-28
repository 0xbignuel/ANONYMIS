"""Diagnostic post-run d'un avertissement de chargement, sans changer les variantes."""
import io
import json
import logging
import os
from pathlib import Path
import sys

HOME = Path(__file__).resolve().parent
ROOT = HOME.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'backend')]
from benchmark.ner_dev.manage import load
from experiments.ner_model_benchmark_v1.run import read, verify, write
from experiments.ner_model_benchmark_v1.prepare import sha


def main():
    verify()
    os.environ.update(HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1', HF_HUB_DISABLE_TELEMETRY='1')
    from transformers import AutoTokenizer
    import transformers.tokenization_utils_base as base
    samples, rows = load(), []
    for record in read(HOME / 'downloads.json'):
        captured = io.StringIO()
        handler = logging.StreamHandler(captured)
        logger = logging.getLogger('transformers')
        logger.addHandler(handler)
        try:
            fast = AutoTokenizer.from_pretrained(record['snapshot'], use_fast=True, local_files_only=True, trust_remote_code=False)
            slow = AutoTokenizer.from_pretrained(record['snapshot'], use_fast=False, local_files_only=True, trust_remote_code=False)
        finally:
            logger.removeHandler(handler)
        mismatches = []
        for sample in samples:
            if fast(sample['text'])['input_ids'] != slow(sample['text'])['input_ids']:
                mismatches.append(sample['id'])
        backend = json.loads(fast.backend_tokenizer.to_str())
        rows.append({'model': record['key'], 'native_model_type': record['config']['model_type'],
                     'config_transformers_version': record['config'].get('transformers_version'),
                     'fast_tokenizer': type(fast).__name__, 'slow_tokenizer': type(slow).__name__,
                     'backend_model': backend['model']['type'], 'pre_tokenizer': backend['pre_tokenizer'],
                     'fix_mistral_regex': getattr(fast, 'fix_mistral_regex', None),
                     'samples_compared': len(samples), 'different_input_ids': mismatches,
                     'load_warnings': captured.getvalue()})
    write(HOME / 'results/dev_v1/tokenizer_audit.json', {
        'reason': 'Avertissement Mistral inattendu observé après les runs Davlan',
        'transformers_tokenization_utils_base_sha256': sha(Path(base.__file__)),
        'audit_script_sha256': sha(Path(__file__)), 'models': rows,
        'experiment_parameters_changed': False})
    verify()
    print(json.dumps([{'model': r['model'], 'input_id_differences': len(r['different_input_ids']),
                       'backend_model': r['backend_model']} for r in rows], indent=2))


if __name__ == '__main__':
    main()
