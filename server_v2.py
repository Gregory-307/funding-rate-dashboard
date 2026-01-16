from flask import Flask, request, send_from_directory, Response
import requests

app = Flask(__name__)

# According to Derive docs, REST base URL is api.lyra.finance, not api.derive.xyz
DERIVE_URL = "https://api.lyra.finance/public/get_ticker"


@app.route("/")
def index():
    # Serve the updated dashboard HTML
    return send_from_directory(".", "funding_rate_dashboard_live_proxied_v2.html")


@app.route("/derive_ticker", methods=["POST"])
def derive_ticker():
    # Forward JSON body to Derive get_ticker
    payload = request.get_json(silent=True) or {}
    try:
        r = requests.post(DERIVE_URL, json=payload, timeout=10)
    except requests.RequestException as e:
        return {"error": str(e)}, 502

    # Pass through response and add permissive CORS so this can be used from other origins too
    resp = Response(
        r.content,
        status=r.status_code,
        content_type=r.headers.get("Content-Type", "application/json"),
    )
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Headers"] = "Content-Type"
    resp.headers["Access-Control-Allow-Methods"] = "POST, OPTIONS"
    return resp


@app.route("/derive_ticker", methods=["OPTIONS"])
def derive_ticker_options():
    # Preflight handler
    resp = Response("", status=204)
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Headers"] = "Content-Type"
    resp.headers["Access-Control-Allow-Methods"] = "POST, OPTIONS"
    return resp


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
