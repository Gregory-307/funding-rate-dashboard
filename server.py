from flask import Flask, request, send_from_directory, Response
import requests

app = Flask(__name__)

DERIVE_URL = "https://api.derive.xyz/public/get_ticker"


@app.route("/")
def index():
    # Serve the proxied funding rate dashboard
    return send_from_directory(".", "funding_rate_dashboard_live_proxied.html")


@app.route("/derive_ticker", methods=["POST"])
def derive_ticker():
    payload = request.get_json(silent=True) or {}
    try:
        r = requests.post(DERIVE_URL, json=payload, timeout=10)
    except requests.RequestException as e:
        return {"error": str(e)}, 502

    return Response(
        r.content,
        status=r.status_code,
        content_type=r.headers.get("Content-Type", "application/json"),
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
