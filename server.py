"""
DTR SYSTEM BACKEND — CITY HALL OF MANILA
Run on Render.com (free Web Service).
Start command: gunicorn server:app
"""
from flask import Flask, jsonify, request
import sqlite3, os

app     = Flask(__name__)
DB_PATH = "dtr.db"
API_KEY = os.environ.get("API_KEY", "")   # optional — set in Render env vars

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS records (
                id TEXT PRIMARY KEY, name TEXT,
                division TEXT, timeIn TEXT, timeOut TEXT
            );
            CREATE TABLE IF NOT EXISTS sessions (
                name TEXT PRIMARY KEY, id TEXT,
                division TEXT, timeIn TEXT
            );
            CREATE TABLE IF NOT EXISTS masterlist (
                empId TEXT PRIMARY KEY, name TEXT, position TEXT,
                division TEXT, status TEXT, remarks TEXT, addedOn TEXT
            );
            CREATE TABLE IF NOT EXISTS leave_records (
                leaveId TEXT PRIMARY KEY, name TEXT, division TEXT,
                leaveType TEXT, dateFiled TEXT, dateFrom TEXT,
                dateTo TEXT, leaveStatus TEXT, remarks TEXT
            );
        """)

def ok_key():
    if not API_KEY:
        return True
    return request.headers.get("X-API-Key") == API_KEY

def unauth():
    return jsonify({"error": "Unauthorized"}), 401

# ── Health ─────────────────────────────────────────────────────────────────────
@app.route("/ping")
def ping():
    return jsonify({"status": "ok", "app": "DTR System - City Hall of Manila"})

# ── DTR Records ────────────────────────────────────────────────────────────────
@app.route("/records", methods=["GET"])
def get_records():
    if not ok_key(): return unauth()
    with get_db() as c:
        rows = c.execute("SELECT * FROM records ORDER BY timeIn DESC").fetchall()
    return jsonify([dict(r) for r in rows])

@app.route("/records", methods=["POST"])
def add_record():
    if not ok_key(): return unauth()
    d = request.json
    with get_db() as c:
        c.execute("INSERT OR REPLACE INTO records VALUES (?,?,?,?,?)",
                  (d["id"], d["name"], d["division"], d["timeIn"], d.get("timeOut")))
    return jsonify({"ok": True})

@app.route("/records/<rid>", methods=["DELETE"])
def del_record(rid):
    if not ok_key(): return unauth()
    with get_db() as c:
        c.execute("DELETE FROM records WHERE id=?", (rid,))
    return jsonify({"ok": True})

# ── Active Sessions ────────────────────────────────────────────────────────────
@app.route("/sessions", methods=["GET"])
def get_sessions():
    if not ok_key(): return unauth()
    with get_db() as c:
        rows = c.execute("SELECT * FROM sessions").fetchall()
    return jsonify({r["name"]: dict(r) for r in rows})

@app.route("/sessions", methods=["POST"])
def add_session():
    if not ok_key(): return unauth()
    d = request.json
    with get_db() as c:
        c.execute("INSERT OR REPLACE INTO sessions VALUES (?,?,?,?)",
                  (d["name"], d["id"], d["division"], d["timeIn"]))
    return jsonify({"ok": True})

@app.route("/sessions/<path:name>", methods=["DELETE"])
def del_session(name):
    if not ok_key(): return unauth()
    with get_db() as c:
        c.execute("DELETE FROM sessions WHERE name=?", (name,))
    return jsonify({"ok": True})

# ── Masterlist ─────────────────────────────────────────────────────────────────
@app.route("/masterlist", methods=["GET"])
def get_masterlist():
    if not ok_key(): return unauth()
    with get_db() as c:
        rows = c.execute("SELECT * FROM masterlist").fetchall()
    return jsonify([dict(r) for r in rows])

@app.route("/masterlist", methods=["POST"])
def save_employee():
    if not ok_key(): return unauth()
    d = request.json
    with get_db() as c:
        c.execute("INSERT OR REPLACE INTO masterlist VALUES (?,?,?,?,?,?,?)",
                  (d["empId"], d["name"], d.get("position",""),
                   d["division"], d["status"], d.get("remarks",""), d.get("addedOn","")))
    return jsonify({"ok": True})

@app.route("/masterlist/<eid>", methods=["DELETE"])
def del_employee(eid):
    if not ok_key(): return unauth()
    with get_db() as c:
        c.execute("DELETE FROM masterlist WHERE empId=?", (eid,))
    return jsonify({"ok": True})

# ── Leave Records ──────────────────────────────────────────────────────────────
@app.route("/leave", methods=["GET"])
def get_leave():
    if not ok_key(): return unauth()
    with get_db() as c:
        rows = c.execute("SELECT * FROM leave_records ORDER BY dateFiled DESC").fetchall()
    return jsonify([dict(r) for r in rows])

@app.route("/leave", methods=["POST"])
def save_leave():
    if not ok_key(): return unauth()
    d = request.json
    with get_db() as c:
        c.execute("INSERT OR REPLACE INTO leave_records VALUES (?,?,?,?,?,?,?,?,?)",
                  (d["leaveId"], d["name"], d.get("division",""),
                   d["leaveType"], d["dateFiled"], d["dateFrom"],
                   d["dateTo"], d["leaveStatus"], d.get("remarks","")))
    return jsonify({"ok": True})

@app.route("/leave/<lid>", methods=["DELETE"])
def del_leave(lid):
    if not ok_key(): return unauth()
    with get_db() as c:
        c.execute("DELETE FROM leave_records WHERE leaveId=?", (lid,))
    return jsonify({"ok": True})

# ── Entry ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))

init_db()   # also run at import time (for gunicorn)
