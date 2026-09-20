import sqlite3
import os
from datetime import datetime
from flask import Flask, render_template, redirect, request, abort

app = Flask(__name__)

DB_PATH = os.path.join(os.path.dirname(__file__), "tracking.db")

# ---------- Link registry ----------
LINKS = {
    # Certifications
    "cert-python":       "https://drive.google.com/file/d/1aidu5_BtpVu5Vwto_Y1qCog3AiI12pdx/view",
    "cert-j2ee":         "https://drive.google.com/file/d/10_WAXPl29QEpJeJ4jvM_6g5p3DK4FpPd/view",
    "cert-ghci":         "https://drive.google.com/file/d/1DzKkexmo_T3kkrSr2wyTb1Hdwco8Wxew/view",
    "cert-aws":          "https://drive.google.com/file/d/17f6K5mZ3oy2hSz-dAeVy4r0OoxPfNF1C/view",
    # Education
    "cert-mca":          "https://drive.google.com/file/d/1zByUfEf642-onOGtP3RKcQk9f8mAesPY/view?usp=sharing",
    "cert-bcom":         "https://drive.google.com/file/d/1qx02bmc6zCBzw3JTwA43MhSajwuIib2e/view",
    "cert-hsc":          "https://drive.google.com/file/d/1YW2Hyr2zbLNF86X6pm_iagCrz7LGxLhX/view",
    "cert-sslc":         "https://drive.google.com/file/d/1wLVcswrvsRw_f9mmOmpx8KB-H0YdnO6T/view",
    # Projects
    "github-chatbot":    "https://github.com/GaneshProfessor/Chatbot--Multilingual-Voice-and-Input",
    "demo-chatbot":      "https://chatbot-multilingual-voice-and-input.onrender.com/",
    "github-portfolio":  "https://github.com/GaneshProfessor/3d-portfolio",
    "demo-portfolio":    "https://threed-portfolio-1267.onrender.com/",
}

# ---------- DB setup ----------
def init_db():
    con = sqlite3.connect(DB_PATH)
    con.execute("""
        CREATE TABLE IF NOT EXISTS clicks (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            link_key  TEXT    NOT NULL,
            ip        TEXT,
            ua        TEXT,
            clicked_at TEXT
        )
    """)
    con.commit()
    con.close()

def log_click(link_key, ip, ua):
    con = sqlite3.connect(DB_PATH)
    con.execute(
        "INSERT INTO clicks (link_key, ip, ua, clicked_at) VALUES (?, ?, ?, ?)",
        (link_key, ip, ua, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    )
    con.commit()
    con.close()

def get_all_clicks():
    con = sqlite3.connect(DB_PATH)
    rows = con.execute(
        "SELECT id, link_key, ip, ua, clicked_at FROM clicks ORDER BY id DESC"
    ).fetchall()
    con.close()
    return rows

# ---------- Routes ----------
@app.route("/")
def resume():
    return render_template("index.html")

@app.route("/track/<link_key>")
def track(link_key):
    if link_key not in LINKS:
        abort(404)
    ip = request.headers.get("X-Forwarded-For", request.remote_addr)
    ua = request.headers.get("User-Agent", "unknown")
    log_click(link_key, ip, ua)
    target = LINKS[link_key]
    if target == "#":
        return "<h3 style='font-family:sans-serif;padding:2rem;'>Certificate coming soon.</h3>", 200
    return redirect(target)

@app.route("/admin")
def admin():
    clicks = get_all_clicks()
    total = len(clicks)
    cert_clicks  = sum(1 for c in clicks if 'cert'   in c[1])
    github_clicks = sum(1 for c in clicks if 'github' in c[1])
    demo_clicks  = sum(1 for c in clicks if 'demo'   in c[1])
    return render_template("admin.html", clicks=clicks,
                           total=total, cert_clicks=cert_clicks,
                           github_clicks=github_clicks, demo_clicks=demo_clicks)

# ---------- Init ----------
init_db()

if __name__ == "__main__":
    app.run(debug=True, port=5000)
