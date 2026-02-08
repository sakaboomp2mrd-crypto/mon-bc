import feedparser
import pandas as pd
import threading
import time
from datetime import datetime
from flask import Flask, render_template_string

# =====================
# KONFIGURASI
# =====================
KEYWORDS = [
    "BEACUKAI","beacukai","bea","cukai","pabean","kepabeanan",
    "impor","ekspor","bea masuk","beamasuk","bea keluar","beakeluar",
    "direktorat jenderal bea dan cukai","BC","bc",
    "KPPBC TMP A MARUNDA","bea cukai marunda","BC MARUNDA"
]

RSS_FEEDS = [
    "https://rss.detik.com/index.php/detikcom",
    "https://rss.kompas.com/news",
    "https://www.cnnindonesia.com/rss",
    "https://www.antaranews.com/rss/terkini",
    "https://www.tempo.co/rss/terkini",
    "https://www.jpnn.com/rss",
    "https://www.suara.com/rss",
    "https://www.merdeka.com/feed/",
]

DATA = []

# =====================
# FUNGSI AMBIL RSS
# =====================
def fetch_rss():
    global DATA
    results = []

    for feed_url in RSS_FEEDS:
        try:
            feed = feedparser.parse(feed_url)
            for entry in feed.entries:
                text = f"{entry.title} {entry.get('summary','')}".lower()
                if any(k.lower() in text for k in KEYWORDS):
                    results.append({
                        "judul": entry.title,
                        "sumber": feed.feed.get("title",""),
                        "link": entry.link,
                        "waktu": entry.get("published","")
                    })
        except:
            pass

    DATA = results
    print(f"[{datetime.now()}] Total berita: {len(DATA)}")

# =====================
# AUTO UPDATE (10 MENIT)
# =====================
def auto_fetch():
    while True:
        fetch_rss()
        time.sleep(600)

threading.Thread(target=auto_fetch, daemon=True).start()

# =====================
# FLASK APP
# =====================
app = Flask(__name__)

HTML = """
<!doctype html>
<html>
<head>
<title>Dashboard Monitoring Bea Cukai</title>
<style>
body{font-family:Arial;background:#f4f6f8;padding:20px}
table{width:100%;border-collapse:collapse;background:white}
th,td{padding:10px;border-bottom:1px solid #ddd}
th{background:#003366;color:white}
a{text-decoration:none;color:#0066cc}
</style>
</head>
<body>
<h2>📊 Monitoring Berita Bea & Cukai</h2>
<p>Update otomatis setiap 10 menit</p>
<table>
<tr><th>Judul</th><th>Sumber</th><th>Waktu</th></tr>
{% for d in data %}
<tr>
<td><a href="{{d.link}}" target="_blank">{{d.judul}}</a></td>
<td>{{d.sumber}}</td>
<td>{{d.waktu}}</td>
</tr>
{% endfor %}
</table>
</body>
</html>
"""

@app.route("/")
def dashboard():
    return render_template_string(HTML, data=DATA)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)

