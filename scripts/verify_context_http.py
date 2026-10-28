"""Essai HTTP local réel, données fictives, aucun texte ni jeton dans le rapport."""
import argparse
import json
from pathlib import Path
from time import perf_counter
from urllib.request import ProxyHandler, Request, build_opener
from urllib.error import HTTPError


def main():
    from sys import path
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=root / ".cache/context-http.json")
    args = parser.parse_args()
    path.insert(0, str(root / "backend"))
    from app.services.context_filter import NoRedirect
    opener = build_opener(ProxyHandler({}), NoRedirect())
    def post(route, body, origin=None):
        headers = {"Content-Type": "application/json"}
        if origin:
            headers["Origin"] = origin
        request = Request("http://127.0.0.1:8000" + route,
                          data=json.dumps(body).encode(), headers=headers)
        with opener.open(request, timeout=90) as response:
            return json.load(response)

    public = "Contact public du service client : support@example.com."
    started = perf_counter()
    inspection = post("/api/context/inspect", {"text": public})
    report = {"inspection_seconds": round(perf_counter() - started, 4),
              "inspection_status": inspection["status"],
              "public_email_kept": any(e["type"] == "EMAIL" and e["action"] == "KEEP"
                                       for e in inspection["entities"]),
              "inspection_has_no_values": all("value" not in e for e in inspection["entities"])}
    try:
        post("/api/context/inspect", {"text": public}, "https://chatgpt.com")
        report["page_origin_rejected"] = False
    except HTTPError as error:
        report["page_origin_rejected"] = error.code == 403

    text = "Mes adresses personnelles sont patient1@example.com et patient2@example.com."
    started = perf_counter()
    session = post("/api/sessions", {"text": text})
    report["session_seconds"] = round(perf_counter() - started, 4)
    token = session["session_id"]
    try:
        output = session["anonymized_text"]
        report["two_private_emails_masked"] = (session["entity_count"] >= 2 and
            "patient1@example.com" not in output and "patient2@example.com" not in output)
        unknown = "[EMAIL_0000000000000000_999]"
        restored = post("/api/rehydrate", {"session_id": token, "text": output + " " + unknown})
        report["exact_restoration_and_unknown_preserved"] = restored["rehydrated_text"] == text + " " + unknown
    finally:
        report["session_closed"] = post("/api/sessions/close", {"session_id": token})["closed"]
    try:
        post("/api/rehydrate", {"session_id": token, "text": "[EMAIL_0000000000000000_999]"})
        report["closed_session_rejected"] = False
    except HTTPError as error:
        report["closed_session_rejected"] = error.code == 404
    report["passed"] = inspection["status"] == "ok" and all(
        value for key, value in report.items() if isinstance(value, bool))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
