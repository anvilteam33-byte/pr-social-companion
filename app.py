import os
import requests
from flask import Flask, render_template, jsonify

app = Flask(__name__)

API_BASE = os.getenv(
    "PR_SOCIAL_API_BASE",
    "https://api.pr.social/api/v1"
).rstrip("/")

API_TOKEN = os.getenv("PR_SOCIAL_API_TOKEN", "").strip()
TIMEOUT = 20


def api_get(path, needs_token=True):
    if needs_token and not API_TOKEN:
        return None, "API token belum dipasang di Environment."

    params = {"api_token": API_TOKEN} if needs_token else {}

    try:
        response = requests.get(
            f"{API_BASE}/{path.lstrip('/')}",
            params=params,
            timeout=TIMEOUT
        )
        response.raise_for_status()
        data = response.json()

        if isinstance(data, dict) and data.get("error"):
            return None, str(data["error"])

        return data, None

    except requests.RequestException as exc:
        return None, f"Gagal menghubungi PR.SOCIAL: {exc}"
    except ValueError:
        return None, "Respons API bukan JSON yang valid."


def get_price(item):
    # Public API v1 menggunakan reward,
    # yaitu imbalan USD per aktivitas.
    price_keys = [
        "reward",
        "price",
        "rate",
        "cost",
        "charge",
        "amount",
        "service_price",
        "price_per_1000",
        "price_per_1k",
        "rate_per_1000",
        "harga",
        "harga_per_1000"
    ]

    for key in price_keys:
        value = item.get(key)
        if value is not None and value != "":
            return value, key

    pricing = item.get("pricing")

    if isinstance(pricing, dict):
        for key in price_keys:
            value = pricing.get(key)
            if value is not None and value != "":
                return value, "pricing." + key

    return None, None


@app.get("/")
def index():
    return render_template(
        "index.html",
        token_configured=bool(API_TOKEN)
    )


@app.get("/api/status")
def status():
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
        return jsonify({
            "ok": False,
            "error": error,
            "services": []
        }), 200

    if isinstance(data, list):
        items = data
    elif isinstance(data, dict):
        items = data.get("services", [])
    else:
        items = []

    clean = []

    for item in items:
        if not isinstance(item, dict):
            continue

        price, price_source = get_price(item)

        clean.append({
            "service_id": item.get(
                "service_id",
                item.get("id")
            ),
            "name": item.get("name", "Layanan"),
            "platform": item.get("platform", ""),
            "action": item.get("action", ""),
            "available": item.get("available"),
            "slots": item.get("slots"),
            "delay": item.get("delay"),
            "price": price,
            "price_source": price_source,
            "available_fields": list(item.keys())
        })

    return jsonify({
        "ok": True,
        "services": clean,
        "count": len(clean)
    })

@app.get("/api/accounts")
def account_status():
    data, error = api_get("accounts")

    if error:
        return jsonify({
            "ok": False,
            "error": error
        }), 200

    if not isinstance(data, dict):
        return jsonify({
            "ok": False,
            "error": "Format respons akun tidak dikenali."
        }), 200

    accounts = data.get("accounts", [])

    counts = {
        "active": 0,
        "pending": 0,
        "passed": 0,
        "failed": 0,
        "skipped": 0,
        "unlinked": 0
    }

    for account in accounts:
        if not isinstance(account, dict):
            continue

        status = account.get("status")
        check = account.get("check_status")

        if status in counts:
            counts[status] += 1

        if check in counts:
            counts[check] += 1

    return jsonify({
        "ok": True,
        "total": data.get("total", len(accounts)),
        "counts": counts
    })

@app.get("/healthz")
def healthz():
    return jsonify({"ok": True})


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", 5000))
    )
