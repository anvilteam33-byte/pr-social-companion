
from http.server import HTTPServer, BaseHTTPRequestHandler
from datetime import datetime, date
from urllib.parse import parse_qs
import json
import os

FILE = "data.json"

def load_data():
    if os.path.exists(FILE):
        try:
            with open(FILE) as f:
                return json.load(f)
        except:
            pass
    return {"tasks": 0, "income": 0.0,
            "running": False, "history": []}

def save(data):
    with open(FILE, "w") as f:
        json.dump(data, f, indent=2)

class Dashboard(BaseHTTPRequestHandler):

    def do_GET(self):
        data = load_data()
        today = date.today().isoformat()

        daily = sum(
            x["income"] for x in data["history"]
            if x["date"][:10] == today
        )

        bars = ""
        recent = data["history"][-7:]

        for item in recent:
            amount = item["income"]
            height = min(100, amount * 1000)
            bars += f"""
            <div class="barbox">
              <div class="bar" style="height:{height}px"></div>
              <small>{item['date'][5:10]}</small>
              <small>${amount:.4f}</small>
            </div>
            """

        history = ""
        for item in reversed(data["history"][-15:]):
            history += f"""
            <tr>
              <td>{item['date']}</td>
              <td>{item['tasks']}</td>
              <td>${item['income']:.4f}</td>
            </tr>
            """

        status = "AKTIF" if data["running"] else "BERHENTI"
        color = "#35d6a0" if data["running"] else "#ff7070"

        page = f"""
        <!DOCTYPE html>
        <html>
        <head>
        <meta name="viewport" content="width=device-width,initial-scale=1">
        <meta charset="UTF-8">
        <title>PR Social Companion</title>
        <style>
        body {{
          background:#10131c;color:white;
          font-family:Arial;padding:18px;
        }}
        .card {{
          background:#202638;padding:20px;
          border-radius:16px;margin-bottom:16px;
        }}
        h1 {{color:#39dba0}}
        .number {{font-size:30px;font-weight:bold}}
        .muted {{color:#aab2c5}}
        input {{
          box-sizing:border-box;width:100%;
          padding:13px;margin:8px 0;
          border-radius:8px;border:0;
        }}
        button {{
          padding:13px 20px;border:0;
          border-radius:9px;font-weight:bold;
          margin:5px;cursor:pointer;
        }}
        .start {{background:#35d6a0}}
        .stop {{background:#ff7070}}
        .bararea {{
          display:flex;align-items:end;gap:12px;
          height:145px;overflow-x:auto;
        }}
        .barbox {{
          min-width:48px;text-align:center;
          display:flex;flex-direction:column;
          justify-content:end;align-items:center;gap:5px;
        }}
        .bar {{
          width:28px;background:#39dba0;
          border-radius:6px 6px 0 0;
        }}
        table {{width:100%;font-size:12px;border-collapse:collapse}}
        td,th {{padding:9px 4px;border-bottom:1px solid #41485a}}
        </style>
        </head>
        <body>
        <h1>PR SOCIAL COMPANION</h1>
        <p class="muted">Personal Monitoring Dashboard</p>

        <div class="card">
          <p>Status Monitoring</p>
          <div class="number" style="color:{color}">{status}</div>
          <form method="POST">
            <button class="start" name="action" value="start">START</button>
            <button class="stop" name="action" value="stop">STOP</button>
          </form>
          <small class="muted">
          Status ini hanya mengatur pencatatan lokal.
          </small>
        </div>

        <div class="card">
          <p class="muted">Total Penghasilan Tercatat</p>
          <div class="number">${data['income']:.4f}</div>
          <p>Hari ini: <b>${daily:.4f}</b></p>
          <p>Total tugas: <b>{data['tasks']}</b></p>
        </div>

        <div class="card">
          <h3>Grafik Pendapatan</h3>
          <div class="bararea">{bars or 'Belum ada data'}</div>
          <small class="muted">7 catatan terakhir</small>
        </div>

        <div class="card">
          <h3>Tambah Catatan</h3>
          <form method="POST">
            <input type="hidden" name="action" value="record">
            <label>Jumlah tugas</label>
            <input type="number" name="tasks" min="0" required>
            <label>Penghasilan (USD)</label>
            <input type="number" name="income"
                   min="0" step="0.0001" required>
            <button class="start">SIMPAN</button>
          </form>
        </div>

        <div class="card">
          <h3>Riwayat Pendapatan</h3>
          <div style="overflow-x:auto">
          <table>
            <tr><th>Tanggal</th><th>Tugas</th><th>USD</th></tr>
            {history or '<tr><td colspan="3">Belum ada catatan</td></tr>'}
          </table>
          </div>
        </div>
        <p class="muted">PR Social Companion v2.0</p>
        </body>
        </html>
        """

        self.send_response(200)
        self.send_header("Content-Type","text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(page.encode())

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        form = parse_qs(self.rfile.read(length).decode())
        action = form.get("action", [""])[0]
        data = load_data()

        if action == "start":
            data["running"] = True

        elif action == "stop":
            data["running"] = False

        elif action == "record":
            tasks = int(form.get("tasks", ["0"])[0])
            income = float(form.get("income", ["0"])[0])

            if tasks < 0 or income < 0:
                self.send_error(400)
                return

            data["tasks"] += tasks
            data["income"] += income

            data["history"].append({
                "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "tasks": tasks,
                "income": income
            })

        save(data)
        self.send_response(303)
        self.send_header("Location", "/")
        self.end_headers()

print("PR SOCIAL COMPANION V2")
print("Buka http://127.0.0.1:8080")
HTTPServer(("127.0.0.1",8080),Dashboard).serve_forever()

from http.server import HTTPServer, BaseHTTPRequestHandler
from datetime import datetime
import json
import os

FILE = "data.json"

def load_data():
    if os.path.exists(FILE):
        with open(FILE, "r") as f:
            return json.load(f)
    return {"tasks": 0, "income": 0.0, "history": []}

class Dashboard(BaseHTTPRequestHandler):
    def do_GET(self):
        data = load_data()

        page = f"""
        <html>
        <head>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>PR Social Companion</title>
        <style>
        body {{background:#10131c;color:white;font-family:Arial;padding:20px}}
        .card {{background:#202638;padding:20px;margin:15px 0;border-radius:15px}}
        h1 {{color:#39dba0}}
        button {{padding:12px;background:#39dba0;border:0;border-radius:8px}}
        input {{padding:10px;width:85%;margin:6px 0}}
        </style>
        </head>
        <body>
        <h1>PR SOCIAL COMPANION</h1>
        <div class="card">
        <h2>Dashboard Pemantauan</h2>
        <p>Tugas tercatat: {data['tasks']}</p>
        <p>Penghasilan tercatat: ${data['income']:.4f}</p>
        <p>Status: Monitoring lokal</p>
        </div>
        <div class="card">
        <h3>Catat hasil tugas</h3>
        <form method="POST">
        Jumlah tugas:<br><input name="tasks" type="number" min="0" required><br>
        Penghasilan USD:<br><input name="income" type="number" min="0" step="0.0001" required><br>
        <button>Simpan catatan</button>
        </form>
        </div>
        <p>Terakhir dibuka: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}</p>
        </body></html>
        """

        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(page.encode())

    def do_POST(self):
        length = int(self.headers["Content-Length"])
        from urllib.parse import parse_qs
        form = parse_qs(self.rfile.read(length).decode())

        data = load_data()
        tasks = int(form["tasks"][0])
        income = float(form["income"][0])

        data["tasks"] += tasks
        data["income"] += income
        data["history"].append({
            "date": datetime.now().isoformat(),
            "tasks": tasks,
            "income": income
        })

        with open(FILE, "w") as f:
            json.dump(data, f, indent=2)

        self.send_response(303)
        self.send_header("Location", "/")
        self.end_headers()

HTTPServer(("127.0.0.1", 8080), Dashboard).serve_forever()
