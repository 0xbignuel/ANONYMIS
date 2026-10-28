"""Téléchargement séparé et épinglé ; aucune lecture du texte DEV."""
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil

HOME = Path(__file__).resolve().parent
ROOT = HOME.parents[1]
CACHE = ROOT / '.cache/ner_model_benchmark_v1'
FILES = {'config.json', 'model.safetensors', 'tokenizer.json', 'tokenizer_config.json',
         'special_tokens_map.json', 'sentencepiece.bpe.model', 'vocab.txt', 'added_tokens.json',
         'README.md', 'LICENSE', 'LICENSE.txt', 'LICENSE.md'}


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def prepare():
    os.environ.update(HF_HUB_DISABLE_TELEMETRY='1', HF_HUB_DISABLE_IMPLICIT_TOKEN='1',
                      HF_HUB_DISABLE_XET='1', HF_HUB_DISABLE_PROGRESS_BARS='1')
    from huggingface_hub import HfApi, hf_hub_download, snapshot_download
    api = HfApi(token=False)
    registry = json.loads((HOME / 'models.json').read_text(encoding='utf-8'))
    if (HOME / 'downloads.json').exists():
        raise ValueError('Inventaire déjà présent ; aucun écrasement')
    records = []
    for item in registry:
        print(f"Préparation {item['key']}", flush=True)
        info = api.model_info(item['repo'], revision=item['revision'], files_metadata=True)
        if info.sha != item['revision'] or info.card_data.to_dict().get('license') != item['license']:
            raise ValueError('Révision ou licence différente du registre')
        available = {f.rfilename: f for f in info.siblings}
        if 'model.safetensors' not in available:
            raise ValueError('Poids safetensors manquants')
        needed = sorted(FILES & available.keys())
        if item['key'] == 'distilcamembert':
            snapshot = Path(snapshot_download(item['repo'], revision=item['revision'],
                            allow_patterns=needed, local_files_only=True, token=False))
            if not (snapshot / 'model.safetensors').exists():
                raise ValueError('Référence locale absente')
        else:
            snapshot = Path(snapshot_download(item['repo'], revision=item['revision'], cache_dir=CACHE,
                            allow_patterns=needed, token=False, max_workers=2))
        docs = HOME / 'model_cards' / item['key']
        docs.mkdir(parents=True, exist_ok=True)
        for name in ('README.md', 'config.json', 'LICENSE', 'LICENSE.txt', 'LICENSE.md'):
            if name in available:
                source = snapshot / name
                if not source.exists():
                    source = Path(hf_hub_download(item['repo'], name, revision=item['revision'], cache_dir=CACHE, token=False))
                shutil.copyfile(source, docs / name)
        local_files = {n: sha(snapshot / n) for n in needed if (snapshot / n).is_file()}
        weight = available['model.safetensors']
        if weight.lfs and local_files['model.safetensors'] != weight.lfs.sha256:
            raise ValueError('SHA des poids différent du manifeste Hugging Face')
        config = json.loads((snapshot / 'config.json').read_text(encoding='utf-8'))
        records.append({**item, 'retrieved_at': datetime.now(timezone.utc).isoformat(),
                        'source': f"https://huggingface.co/{item['repo']}/tree/{item['revision']}",
                        'snapshot': str(snapshot), 'weight_bytes': (snapshot / 'model.safetensors').stat().st_size,
                        'files_sha256': local_files, 'config': config,
                        'declared_license': info.card_data.to_dict().get('license')})
        print(f"Prêt {item['key']} : {records[-1]['weight_bytes']} octets", flush=True)
    with (HOME / 'downloads.json').open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(records, stream, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    prepare()
