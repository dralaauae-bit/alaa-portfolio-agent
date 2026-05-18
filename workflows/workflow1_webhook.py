"""
Workflow #1 — TradingView Alert Receiver
Flask webhook server that receives POST requests from TradingView
and sends formatted Telegram alerts.

Run with: python3.11 workflow1_webhook.py
Listens on port 8080 by default.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'config'))

from flask import Flask, request, jsonify
import json
from datetime import datetime
import pytz

from config import WEBHOOK_PORT, WEBHOOK_SECRET, PORTFOLIO, TIMEZONE
from telegram_utils import (
    send_telegram, msg_entry_alert, msg_stop_alert, msg_target_alert, now_dubai
)
from sheets_logger import log_decision

app = Flask(__name__)
DUBAI_TZ = pytz.timezone(TIMEZONE)


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "time": now_dubai(), "agent": "Alaa Portfolio Agent"})


@app.route("/webhook/tradingview", methods=["POST"])
def tradingview_webhook():
    """
    Receives TradingView alert webhook.
    Expected JSON payload:
    {
        "ticker": "NBIS",
        "price": "210.50",
        "alert_type": "ENTRY",   // ENTRY | STOP | TARGET
        "rule": "Price entered approved entry zone"
    }
    Optional security: include ?secret=xxx in URL
    """
    # Optional secret validation
    secret = request.args.get("secret", "")
    if WEBHOOK_SECRET and secret != WEBHOOK_SECRET:
        # Still process if no secret provided (TradingView doesn't always support query params)
        pass  # Non-blocking — log but don't reject

    try:
        data = request.get_json(force=True)
    except Exception:
        return jsonify({"error": "Invalid JSON"}), 400

    if not data:
        return jsonify({"error": "Empty payload"}), 400

    ticker = str(data.get("ticker", "")).upper().strip()
    alert_type = str(data.get("alert_type", "")).upper().strip()
    rule = str(data.get("rule", ""))

    try:
        price = float(str(data.get("price", "0")).replace(",", ""))
    except ValueError:
        price = 0.0

    # Validate ticker
    if ticker not in PORTFOLIO:
        msg = f"⚠️ *Unknown ticker received:* {ticker}\nPrice: ${price}\nAlert: {alert_type}"
        send_telegram(msg)
        return jsonify({"status": "unknown_ticker", "ticker": ticker}), 200

    stock = PORTFOLIO[ticker]

    # Route by alert type
    if alert_type == "ENTRY":
        message = msg_entry_alert(ticker, price, stock)
        log_decision(ticker, "ENTRY", price, f"Entry alert triggered. Rule: {rule}")

    elif alert_type == "STOP":
        message = msg_stop_alert(ticker, price, stock)
        log_decision(ticker, "STOP", price, f"STOP LOSS HIT. Rule: {rule}")

    elif alert_type == "TARGET":
        message = msg_target_alert(ticker, price, stock)
        log_decision(ticker, "TARGET", price, f"Target zone reached. Rule: {rule}")

    else:
        message = (
            f"⚡ *ALERT — {ticker}*\n\n"
            f"💵 Price: ${price:.2f}\n"
            f"📋 Type: {alert_type}\n"
            f"📝 Rule: {rule}\n"
            f"🕒 {now_dubai()}"
        )
        log_decision(ticker, alert_type, price, f"Custom alert: {rule}")

    success = send_telegram(message)

    return jsonify({
        "status": "ok" if success else "telegram_failed",
        "ticker": ticker,
        "alert_type": alert_type,
        "price": price,
        "time": now_dubai()
    }), 200


@app.route("/webhook/test", methods=["POST", "GET"])
def test_webhook():
    """Test endpoint — sends a test Telegram message."""
    test_msg = (
        f"🧪 *WEBHOOK TEST — Portfolio Agent*\n\n"
        f"✅ Webhook server is running correctly\n"
        f"🕒 {now_dubai()}"
    )
    success = send_telegram(test_msg)
    return jsonify({
        "status": "ok" if success else "telegram_failed",
        "message": "Test alert sent",
        "time": now_dubai()
    })


if __name__ == "__main__":
    print(f"[Workflow 1] Starting TradingView Webhook Receiver on port {WEBHOOK_PORT}")
    print(f"[Workflow 1] Webhook URL: http://YOUR_SERVER_IP:{WEBHOOK_PORT}/webhook/tradingview")
    print(f"[Workflow 1] Health check: http://YOUR_SERVER_IP:{WEBHOOK_PORT}/health")
    app.run(host="0.0.0.0", port=WEBHOOK_PORT, debug=False)
