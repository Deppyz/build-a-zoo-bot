from flask import Flask, render_template
import requests, threading, time, os
from datetime import datetime

app = Flask(__name__)

WEBHOOK = os.environ.get("DISCORD_WEBHOOK", "")
INTERVALO = 300  # 5 minutos en segundos

historial = []
refresh_count = [0]
proximo_refresh = [time.time() + INTERVALO]

def enviar_discord():
    if not WEBHOOK:
        return
    payload = {
        "username": "Build a Zoo | Food Shop",
        "embeds": [{
            "title": "Tienda de comida refrescada!",
            "description": f"Refresh **#{refresh_count[0]}** — Ve rapido a revisar los items!",
            "color": 5763719,
            "footer": {"text": "Build a Zoo Bot • 24/7"},
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }]
    }
    try:
        requests.post(WEBHOOK, json=payload, timeout=10)
    except:
        pass

def loop_bot():
    while True:
        time.sleep(INTERVALO)
        refresh_count[0] += 1
        hora = datetime.now().strftime("%H:%M:%S")
        historial.insert(0, {"n": refresh_count[0], "hora": hora})
        if len(historial) > 20: historial.pop()
        proximo_refresh[0] = time.time() + INTERVALO
        enviar_discord()

t = threading.Thread(target=loop_bot, daemon=True)
t.start()

@app.route("/")
def index():
    restante = max(0, int(proximo_refresh[0] - time.time()))
    return render_template("index.html",
        count=refresh_count[0],
        historial=historial[:10],
        restante=restante)

@app.route("/ping")
def ping():
    return "OK", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
