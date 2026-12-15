import os
import requests
from flask import Flask, render_template, jsonify

app = Flask(__name__)

API_BASE = os.getenv("PR_SOCIAL_API_BASE", "https://api.pr.social/api/v1").rstrip("/")
API_TOKEN = os.getenv("PR_SOCIAL_API_TOKEN", "").strip()
TIMEOUT = 20


def api_get(path, needs_token=True):
    if needs_token and not API_TOKEN:
        return None, "API token belum dipasang di environment Render."
    params = {"api_token": API_TOKEN} if needs_token else {}
    try:
        response = requests.get(f"{API_BASE}/{path.lstrip('/')}", params=params, timeout=TIMEOUT)
        response.raise_for_status()
        data = response.json()
        if isinstance(data, dict) and data.get("error"):
            return None, str(data["error"])
        return data, None
    except requests.RequestException as exc:
        return None, f"Gagal menghubungi PR.SOCIAL: {exc}"
    except ValueError:
        return None, "Respons API bukan JSON yang valid."


@app.get("/")
def index():
    return render_template("index.html", token_configured=bool(API_TOKEN))


@app.get("/api/status")
def status():
    # Health endpoint is public and does not require an API token.
    data, error = api_get("health", needs_token=False)
    return jsonify({
        "connected": error is None,
        "health": data,
        "message": error or "Endpoint health merespons."
    })


@app.get("/api/services")
def services():
    data, error = api_get("services")
    if error:
        return jsonify({"ok": False, "error": error, "services": []}), 200

    # The documented /services response is a list. Keep parsing tolerant.
    items = data if isinstance(data, list) else data.get("services", []) if isinstance(data, dict) else []
    clean = []
    for item in items:
        if not isinstance(item, dict):
            continue
        clean.append({
            "service_id": item.get("service_id", item.get("id")),
            "name": item.get("name", "Layanan"),
            "platform": item.get("platform", ""),
            "action": item.get("action", ""),
            "available": item.get("available"),
            "slots": item.get("slots"),
            "delay": item.get("delay"),
        })
    return jsonify({"ok": True, "services": clean, "count": len(clean)})


@app.get("/healthz")
def healthz():
    return jsonify({"ok": True})


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=port)
