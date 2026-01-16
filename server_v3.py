from flask import Flask, request, send_from_directory, Response, jsonify
import requests
import time

app = Flask(__name__)

# Endpoints from Derive docs
TICKER_URL = "https://api.lyra.finance/public/get_ticker"
FUNDING_HISTORY_URL = "https://api.lyra.finance/public/get_funding_rate_history"


@app.route("/")
def index():
    # Serve the existing proxied HTML (v2)
    return send_from_directory(".", "funding_rate_dashboard_live_proxied_v2.html")


@app.route("/derive_ticker", methods=["POST", "OPTIONS"])
def derive_ticker():
    # Handle CORS preflight
    if request.method == "OPTIONS":
        resp = Response("", status=204)
        resp.headers["Access-Control-Allow-Origin"] = "*"
        resp.headers["Access-Control-Allow-Headers"] = "Content-Type"
        resp.headers["Access-Control-Allow-Methods"] = "POST, OPTIONS"
        return resp

    payload = request.get_json(silent=True) or {}

    # Default instrument if not provided
    instrument_name = payload.get("instrument_name", "BTC-PERP")

    # Call funding rate history instead of ticker, to get current hourly funding
    history_body = {
        "instrument_name": instrument_name,
        "period": "3600",  # hourly
        # Let Derive default end_timestamp to "now" by omitting it
    }

    try:
        r = requests.post(FUNDING_HISTORY_URL, json=history_body, timeout=10)
        r.raise_for_status()
        data = r.json()
    except requests.RequestException as e:
        # Pass through an error-style response the frontend can detect
        resp = jsonify({"error": str(e)})
        resp.status_code = 502
        resp.headers["Access-Control-Allow-Origin"] = "*"
        return resp

    # Shape the response to look like the old get_ticker-style object:
    # { "result": { "funding_rate": <float> } }
    funding_rate = 0.0

    try:
        hist = data.get("result", {}).get("funding_rate_history", [])
        if hist:
            last = hist[-1]
            # funding_rate field is a string per docs
            fr_str = last.get("funding_rate", "0")
            funding_rate = float(fr_str)
    except Exception:
        # Leave funding_rate as 0.0 if parsing fails
        pass

    wrapped = {
        "result": {
            "funding_rate": funding_rate
        }
    }

    resp = jsonify(wrapped)
    resp.headers["Access-Control-Allow-Origin"] = "*"
    return resp


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
