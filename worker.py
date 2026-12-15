import time
from datetime import datetime

print("================================")
print("     PR SOCIAL COMPANION")
print("================================")

while True:
    now = datetime.now().strftime("%d-%m-%Y %H:%M:%S")

    print(f"[{now}] Sistem pemantauan aktif")
    print("Status: Menunggu pemeriksaan")
    print("--------------------------------")

    time.sleep(60)
