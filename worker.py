import os
import time
import requests
from datetime import datetime

API_BASE = os.getenv(
    "PR_SOCIAL_API_BASE",
    "https://api.pr.social/api/v1"
).rstrip("/")

API_TOKEN = os.getenv("PR_SOCIAL_API_TOKEN", "").strip()
INTERVAL = 60
TIMEOUT = 25


def get_api(path, authenticated=True):
    params = {}

    if authenticated:
        if not API_TOKEN:
            raise RuntimeError("PR_SOCIAL_API_TOKEN belum dipasang")
        params["api_token"] = API_TOKEN

    response = requests.get(
        f"{API_BASE}/{path.lstrip('/')}",
        params=params,
        timeout=TIMEOUT
    )
    response.raise_for_status()

    data = response.json()

    if isinstance(data, dict) and data.get("error"):
        raise RuntimeError(data["error"])

    return data


def get_items(data, key):
    if isinstance(data, list):
        return data

    if isinstance(data, dict):
        items = data.get(key, [])
        return items if isinstance(items, list) else []

    return []


def monitor():
    health = get_api("health", authenticated=False)
    services_data = get_api("services")
    accounts_data = get_api("accounts")

    services = get_items(services_data, "services")
    accounts = get_items(accounts_data, "accounts")

    active = sum(
        1 for a in accounts
        if str(a.get("status", "")).lower() == "active"
    )

    pending = sum(
        1 for a in accounts
        if str(a.get("check_status", "")).lower() == "pending"
    )

    failed = sum(
        1 for a in accounts
        if str(a.get("check_status", "")).lower() == "failed"
    )

    completed = sum(
        int(a.get("tasks_completed") or 0)
        for a in accounts
    )

    print("=" * 40)
    print("PR SOCIAL COMPANION")
    print("Waktu:", datetime.now().strftime("%d-%m-%Y %H:%M:%S"))
    print("API:", "ONLINE" if health.get("ok") else "PERLU DIPERIKSA")
    print("Jumlah layanan:", len(services))
    print("Jumlah akun:", len(accounts))
    print("Akun aktif:", active)
    print("Pemeriksaan pending:", pending)
    print("Pemeriksaan gagal:", failed)
    print("Total tugas selesai:", completed)

    for service in services:
        print(
            "Layanan:",
            service.get("name", "Tanpa nama"),
            "| Reward:", service.get("reward", "-"),
            "| Tersedia:", service.get("available", "-")
        )

    print("=" * 40)


if __name__ == "__main__":
    print("PR SOCIAL COMPANION WORKER DIMULAI")

    while True:
        try:
            monitor()
        except Exception as error:
            print(
                datetime.now().strftime("%d-%m-%Y %H:%M:%S"),
                "PEMANTAUAN GAGAL:",
                str(error)
            )

        time.sleep(INTERVAL)
