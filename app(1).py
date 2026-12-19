import os
import requests
from flask import Flask, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

REMOTE_API_BASE = os.getenv("REMOTE_API_BASE", "http://216.173.77.190:25791").rstrip("/")


def proxy(remote_path):
    try:
        response = requests.get(f"{REMOTE_API_BASE}{remote_path}", timeout=20)
        response.raise_for_status()
        data = response.json()
        if not isinstance(data, list):
            return jsonify({"error": "La API de origen no devolvió una lista JSON."}), 502
        result = jsonify(data)
        result.headers["Cache-Control"] = "no-store"
        return result
    except requests.Timeout:
        return jsonify({"error": "La API de origen tardó demasiado en responder."}), 504
    except requests.RequestException as exc:
        return jsonify({"error": "No se pudo conectar con la API de origen.", "detail": str(exc)}), 502
    except ValueError:
        return jsonify({"error": "La API de origen no devolvió JSON válido."}), 502


@app.get("/")
def home():
    return jsonify({
        "service": "CosNet API proxy",
        "status": "online",
        "endpoints": ["/profiles", "/portafolio", "/events", "/ranking", "/tutorials", "/interviews"]
    })


@app.get("/profiles")
@app.get("/profile")
def profiles():
    return proxy("/profiles")


@app.get("/portafolio")
@app.get("/portfolio")
def portfolio():
    return proxy("/portafolio")


@app.get("/events")
def events():
    return proxy("/events")


@app.get("/ranking")
def ranking():
    return proxy("/ranking")


@app.get("/tutorials")
def tutorials():
    return proxy("/tutorials")


@app.get("/interviews")
@app.get("/entrevistas")
def interviews():
    return proxy("/interviews")
