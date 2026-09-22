"""Vérification HTTP réelle avec données synthétiques, sans paquet de test HTTP."""
import argparse
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
from urllib.error import URLError
from urllib.request import Request, urlopen


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--ner", action="store_true", help="Exiger le vrai modèle déjà en cache")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    env = {**os.environ, "ANONYMIS_NER_ENABLED": str(args.ner).lower(),
           "ANONYMIS_ALLOW_DOWNLOAD": "false", "HF_HUB_OFFLINE": "1"}
    process = subprocess.Popen([
        sys.executable, "-m", "uvicorn", "app.main:app", "--app-dir", "backend",
        "--host", "127.0.0.1", "--port", str(port), "--no-access-log",
    ], cwd=root, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    base = f"http://127.0.0.1:{port}"
    try:
        deadline = time.monotonic() + 90
        while True:
            if process.poll() is not None:
                raise RuntimeError("Démarrage impossible : vérifier les dépendances et le cache NER.")
            try:
                with urlopen(base + "/health", timeout=1) as response:
                    health = json.load(response)
                break
            except (URLError, TimeoutError):
                if time.monotonic() > deadline:
                    raise RuntimeError("Délai de démarrage dépassé.") from None
                time.sleep(.2)
        assert health["model_loaded"] == args.ner
        text = "Je suis Emmanuel Ahiabor. Mon email est test@example.com et mon téléphone +228 92 34 56 78."
        payload = json.dumps({"text": text}).encode("utf-8")
        req = Request(base + "/api/anonymize", data=payload, headers={"Content-Type": "application/json"})
        with urlopen(req, timeout=90) as response:
            result = json.load(response)
        assert "test@example.com" not in result["anonymized_text"]
        assert "+228 92 34 56 78" not in result["anonymized_text"]
        assert "[EMAIL_1]" in result["anonymized_text"]
        assert "[TELEPHONE_1]" in result["anonymized_text"]
        if args.ner:
            assert any(entity["source"] == "NER" for entity in result["entities"])
        print(json.dumps({"health": health, "entity_types": [e["type"] for e in result["entities"]]}, ensure_ascii=True))
        print("HTTP smoke check OK")
    finally:
        process.terminate()
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


if __name__ == "__main__":
    main()
