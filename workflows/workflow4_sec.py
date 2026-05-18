"""
Workflow #4 — SEC EDGAR 8-K Monitor
Runs every 60 minutes during US market hours (14:30–04:00 Dubai time).
Checks SEC EDGAR submissions API for new 8-K filings
for all 10 portfolio tickers.

Run with: python3.11 workflow4_sec.py
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'config'))

import requests
import json
from datetime import datetime, timedelta
import pytz
import time

from config import PORTFOLIO, TIMEZONE
from telegram_utils import send_telegram, msg_sec_8k, now_dubai
from sheets_logger import log_decision

DUBAI_TZ = pytz.timezone(TIMEZONE)
SEEN_8K_FILE = os.path.join(os.path.dirname(__file__), '..', 'logs', 'seen_8k.json')

os.makedirs(os.path.dirname(SEEN_8K_FILE), exist_ok=True)

SEC_HEADERS = {
    "User-Agent": "PortfolioAgent/1.0 dr.alaa.uae@gmail.com",
    "Accept": "application/json",
}


def load_seen_filings() -> set:
    """Load previously seen 8-K accession numbers."""
    if os.path.exists(SEEN_8K_FILE):
        try:
            with open(SEEN_8K_FILE) as f:
                data = json.load(f)
            # Keep only last 7 days
            cutoff = time.time() - 7 * 24 * 3600
            data = {k: v for k, v in data.items() if v > cutoff}
            return set(data.keys())
        except:
            pass
    return set()


def save_seen_filing(accession: str):
    """Mark a filing as seen."""
    data = {}
    if os.path.exists(SEEN_8K_FILE):
        try:
            with open(SEEN_8K_FILE) as f:
                data = json.load(f)
        except:
            pass
    data[accession] = time.time()
    # Keep only last 7 days
    cutoff = time.time() - 7 * 24 * 3600
    data = {k: v for k, v in data.items() if v > cutoff}
    with open(SEEN_8K_FILE, 'w') as f:
        json.dump(data, f)


def fetch_recent_8k(ticker: str, cik: str, lookback_minutes: int = 90) -> list:
    """
    Fetch recent 8-K filings from SEC EDGAR for a given CIK.
    Returns list of new filings within lookback_minutes.
    """
    # Pad CIK to 10 digits
    cik_padded = cik.lstrip("0").zfill(10)
    url = f"https://data.sec.gov/submissions/CIK{cik_padded}.json"
    
    try:
        r = requests.get(url, headers=SEC_HEADERS, timeout=20)
        if r.status_code != 200:
            print(f"[SEC] Error for {ticker} (CIK {cik}): {r.status_code}")
            return []
        
        data = r.json()
        recent = data.get("filings", {}).get("recent", {})
        
        forms = recent.get("form", [])
        dates = recent.get("filingDate", [])
        accessions = recent.get("accessionNumber", [])
        descriptions = recent.get("primaryDocument", [])
        items = recent.get("items", [])
        
        cutoff_dt = datetime.now(pytz.UTC) - timedelta(minutes=lookback_minutes)
        new_8k = []
        
        for i, form in enumerate(forms):
            if form != "8-K":
                continue
            
            filing_date_str = dates[i] if i < len(dates) else ""
            accession = accessions[i] if i < len(accessions) else ""
            item_list = items[i] if i < len(items) else ""
            
            # Parse filing date
            try:
                filing_dt = datetime.strptime(filing_date_str, "%Y-%m-%d").replace(tzinfo=pytz.UTC)
            except:
                continue
            
            # Only recent filings
            if filing_dt < cutoff_dt:
                break  # Filings are in reverse chronological order
            
            new_8k.append({
                "accession": accession,
                "filing_date": filing_date_str,
                "items": item_list,
                "cik": cik_padded,
                "ticker": ticker,
            })
        
        return new_8k
    
    except Exception as e:
        print(f"[SEC] Exception for {ticker}: {e}")
        return []


def build_edgar_url(cik: str, accession: str) -> str:
    """Build the SEC EDGAR filing URL."""
    acc_clean = accession.replace("-", "")
    return f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{acc_clean}/{accession}-index.htm"


def run_sec_check():
    """Main function — check SEC EDGAR for new 8-K filings."""
    print(f"[Workflow 4] Starting SEC 8-K check at {now_dubai()}")
    seen = load_seen_filings()
    alerts_sent = 0
    
    for ticker, stock in PORTFOLIO.items():
        cik = stock.get("cik", "")
        if not cik:
            print(f"[SEC] No CIK for {ticker} — skipping")
            continue
        
        print(f"[SEC] Checking {ticker} (CIK: {cik})...")
        filings = fetch_recent_8k(ticker, cik, lookback_minutes=90)
        
        for filing in filings:
            accession = filing["accession"]
            if accession in seen:
                continue
            
            # Format filing datetime in Dubai time
            filed_dt_str = filing["filing_date"]
            try:
                filed_dt = datetime.strptime(filed_dt_str, "%Y-%m-%d")
                filed_dt = DUBAI_TZ.localize(filed_dt)
                filed_str = filed_dt.strftime("%Y-%m-%d %H:%M %Z")
            except:
                filed_str = filed_dt_str
            
            edgar_url = build_edgar_url(filing["cik"], accession)
            items_str = filing.get("items", "See filing") or "See filing"
            
            message = msg_sec_8k(ticker, filed_str, items_str, edgar_url)
            success = send_telegram(message)
            
            if success:
                save_seen_filing(accession)
                log_decision(ticker, "SEC_8K", 0.0, 
                           f"8-K filed: {items_str[:100]}", edgar_url)
                alerts_sent += 1
                print(f"[SEC] Alert sent for {ticker}: 8-K filed {filed_dt_str}")
                time.sleep(1)
        
        time.sleep(0.5)  # Be respectful to SEC servers
    
    if alerts_sent == 0:
        print(f"[Workflow 4] No new 8-K filings found in last 90 minutes.")
    else:
        print(f"[Workflow 4] Sent {alerts_sent} SEC 8-K alerts.")
    
    return alerts_sent


def is_us_market_hours_dubai() -> bool:
    """
    Check if current Dubai time is within US market hours + extended.
    US market: 09:30–16:00 ET = 17:30–00:00 Dubai
    Extended: 04:00–09:30 ET = 12:00–17:30 Dubai
    SEC active window: 14:30–04:00 Dubai (as per brief)
    """
    now = datetime.now(DUBAI_TZ)
    hour = now.hour
    minute = now.minute
    current_minutes = hour * 60 + minute
    
    # 14:30 Dubai = 870 minutes
    # 04:00 Dubai next day = 1440 + 240 = 1680 minutes (or 0-240 for next day)
    start = 14 * 60 + 30  # 14:30
    end_next_day = 4 * 60  # 04:00
    
    # Active if after 14:30 OR before 04:00
    return current_minutes >= start or current_minutes < end_next_day


if __name__ == "__main__":
    run_sec_check()
