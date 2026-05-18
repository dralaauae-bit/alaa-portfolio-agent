"""
Google Sheets Logger — Portfolio Monitoring Agent
Appends entries to the Decision Log tab via Google Sheets API.
Uses a simple approach via the Sheets API with OAuth token from browser session.
Falls back to local CSV logging if Sheets is unavailable.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'config'))

import csv
import json
import requests
from datetime import datetime
import pytz
from config import TIMEZONE, GOOGLE_SHEET_NAME

DUBAI_TZ = pytz.timezone(TIMEZONE)
SHEET_ID = "1uVzofCmBzYGfsUpgabCXbR9TBOJUl0nHjWj4FPGVjJs"
LOG_FILE = os.path.join(os.path.dirname(__file__), '..', 'logs', 'decision_log.csv')

# Ensure logs directory exists
os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)


def log_to_csv(ticker: str, alert_type: str, price: float, message: str, notes: str = "") -> bool:
    """Always-available local CSV fallback logger."""
    timestamp = datetime.now(DUBAI_TZ).strftime("%Y-%m-%d %H:%M:%S")
    row = [timestamp, ticker, alert_type, f"${price:.2f}", message[:200], "", "", notes]
    
    file_exists = os.path.exists(LOG_FILE)
    try:
        with open(LOG_FILE, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            if not file_exists:
                writer.writerow([
                    "Timestamp", "Ticker", "Alert Type", "Price at Alert",
                    "Agent Message", "My Decision", "Amount Executed (AED)", "Reason / Notes"
                ])
            writer.writerow(row)
        return True
    except Exception as e:
        print(f"[CSV Logger ERROR] {e}")
        return False


def log_decision(ticker: str, alert_type: str, price: float, message: str, notes: str = "") -> bool:
    """
    Log an alert to both local CSV and Google Sheets Decision Log.
    Returns True if at least one method succeeded.
    """
    csv_ok = log_to_csv(ticker, alert_type, price, message, notes)
    
    # Try Google Sheets append
    sheets_ok = _append_to_sheets(ticker, alert_type, price, message, notes)
    
    if not sheets_ok:
        print(f"[Sheets Logger] Google Sheets unavailable — logged to CSV only")
    
    return csv_ok or sheets_ok


def _append_to_sheets(ticker: str, alert_type: str, price: float, message: str, notes: str) -> bool:
    """Append a row to the Decision Log tab in Google Sheets."""
    timestamp = datetime.now(DUBAI_TZ).strftime("%Y-%m-%d %H:%M:%S")
    
    # Try to get access token from environment or token file
    token = _get_access_token()
    if not token:
        return False
    
    url = f"https://sheets.googleapis.com/v4/spreadsheets/{SHEET_ID}/values/Decision%20Log!A:H:append"
    params = {
        "valueInputOption": "USER_ENTERED",
        "insertDataOption": "INSERT_ROWS",
    }
    body = {
        "values": [[
            timestamp, ticker, alert_type, f"${price:.2f}",
            message[:300], "", "", notes
        ]]
    }
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        r = requests.post(url, params=params, json=body, headers=headers, timeout=10)
        return r.status_code == 200
    except Exception as e:
        print(f"[Sheets Logger EXCEPTION] {e}")
        return False


def _get_access_token() -> str:
    """Get Google OAuth access token from token file."""
    token_file = os.path.join(os.path.dirname(__file__), '..', 'config', 'google_token.json')
    if os.path.exists(token_file):
        try:
            with open(token_file) as f:
                data = json.load(f)
            return data.get("access_token", "")
        except:
            pass
    return ""


def get_recent_logs(n: int = 20) -> list:
    """Read the last n entries from the local CSV log."""
    if not os.path.exists(LOG_FILE):
        return []
    try:
        with open(LOG_FILE, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        return rows[-n:]
    except:
        return []
