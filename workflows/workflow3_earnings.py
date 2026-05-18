"""
Workflow #3 — Earnings Watchdog
Runs daily at 08:00 Dubai time.
Queries Finnhub earnings calendar for next 14 days,
filters to portfolio tickers, sends tiered reminders:
  - 7 days out: Preparatory reminder
  - 48 hours out: Strong reminder with catalyst rule
  - Day of earnings: Execution-decision reminder

Run with: python3.11 workflow3_earnings.py
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'config'))

import requests
import json
from datetime import datetime, timedelta
import pytz
import time

from config import FINNHUB_API_KEY, PORTFOLIO, TIMEZONE
from telegram_utils import (
    send_telegram, msg_earnings_7day, msg_earnings_48hr, msg_earnings_today, now_dubai
)
from sheets_logger import log_decision

DUBAI_TZ = pytz.timezone(TIMEZONE)
SENT_FILE = os.path.join(os.path.dirname(__file__), '..', 'logs', 'earnings_sent.json')

os.makedirs(os.path.dirname(SENT_FILE), exist_ok=True)


def load_sent_reminders() -> dict:
    """Load already-sent earnings reminders to avoid duplicates."""
    if os.path.exists(SENT_FILE):
        try:
            with open(SENT_FILE) as f:
                return json.load(f)
        except:
            pass
    return {}


def save_sent_reminder(key: str):
    """Mark an earnings reminder as sent."""
    data = load_sent_reminders()
    data[key] = datetime.now(DUBAI_TZ).isoformat()
    # Clean entries older than 30 days
    cutoff = datetime.now(DUBAI_TZ) - timedelta(days=30)
    data = {k: v for k, v in data.items() 
            if datetime.fromisoformat(v) > cutoff}
    with open(SENT_FILE, 'w') as f:
        json.dump(data, f)


def fetch_earnings_calendar(days_ahead: int = 14) -> list:
    """Fetch earnings calendar from Finnhub."""
    now = datetime.now(pytz.UTC)
    to_dt = now + timedelta(days=days_ahead)
    
    url = "https://finnhub.io/api/v1/calendar/earnings"
    params = {
        "from": now.strftime("%Y-%m-%d"),
        "to": to_dt.strftime("%Y-%m-%d"),
        "token": FINNHUB_API_KEY,
    }
    
    try:
        r = requests.get(url, params=params, timeout=15)
        if r.status_code == 200:
            data = r.json()
            return data.get("earningsCalendar", [])
        else:
            print(f"[Earnings] Finnhub error: {r.status_code}: {r.text[:200]}")
            return []
    except Exception as e:
        print(f"[Earnings] Exception: {e}")
        return []


def get_current_price(ticker: str) -> float:
    """Get current stock price from Finnhub."""
    url = "https://finnhub.io/api/v1/quote"
    params = {"symbol": ticker, "token": FINNHUB_API_KEY}
    try:
        r = requests.get(url, params=params, timeout=10)
        if r.status_code == 200:
            data = r.json()
            return float(data.get("c", 0))
    except:
        pass
    return 0.0


def run_earnings_check():
    """Main function — check earnings calendar and send tiered alerts."""
    print(f"[Workflow 3] Starting earnings check at {now_dubai()}")
    sent_reminders = load_sent_reminders()
    alerts_sent = 0
    
    earnings_list = fetch_earnings_calendar(days_ahead=14)
    print(f"[Earnings] Found {len(earnings_list)} earnings events in next 14 days")
    
    today = datetime.now(DUBAI_TZ).date()
    
    for event in earnings_list:
        ticker = event.get("symbol", "").upper()
        
        if ticker not in PORTFOLIO:
            continue
        
        date_str = event.get("date", "")
        if not date_str:
            continue
        
        try:
            earnings_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        except:
            continue
        
        days_until = (earnings_date - today).days
        hour = event.get("hour", "amc")  # bmo = before market open, amc = after market close
        time_str = f"{date_str} ({'Before Market' if hour == 'bmo' else 'After Market Close'})"
        
        stock = PORTFOLIO[ticker]
        price = get_current_price(ticker)
        
        # Determine reminder tier
        if days_until == 0:
            tier = "today"
            reminder_key = f"{ticker}_{date_str}_today"
        elif days_until <= 2:
            tier = "48hr"
            reminder_key = f"{ticker}_{date_str}_48hr"
        elif days_until <= 7:
            tier = "7day"
            reminder_key = f"{ticker}_{date_str}_7day"
        else:
            continue  # More than 7 days out — skip
        
        # Skip if already sent
        if reminder_key in sent_reminders:
            print(f"[Earnings] Already sent {tier} reminder for {ticker} on {date_str}")
            continue
        
        # Send appropriate message
        if tier == "today":
            message = msg_earnings_today(ticker, time_str, price, stock)
            alert_type = "EARNINGS_TODAY"
        elif tier == "48hr":
            message = msg_earnings_48hr(ticker, time_str, price, stock)
            alert_type = "EARNINGS_48HR"
        else:
            message = msg_earnings_7day(ticker, time_str, price, stock)
            alert_type = "EARNINGS_7DAY"
        
        success = send_telegram(message)
        if success:
            save_sent_reminder(reminder_key)
            log_decision(ticker, alert_type, price, 
                        f"Earnings {tier} reminder. Date: {date_str}", "")
            alerts_sent += 1
            print(f"[Earnings] Sent {tier} reminder for {ticker} (earnings: {date_str})")
            time.sleep(1)
    
    if alerts_sent == 0:
        print(f"[Workflow 3] No earnings reminders needed today.")
    else:
        print(f"[Workflow 3] Sent {alerts_sent} earnings reminders.")
    
    return alerts_sent


if __name__ == "__main__":
    run_earnings_check()
