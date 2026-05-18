"""
Workflow #2 — Finnhub News Monitor
Runs twice daily (17:00 and 00:30 Dubai time).
Queries Finnhub for company news on all 10 tickers,
filters by keywords and trusted sources, deduplicates,
and sends Telegram alerts for material news.

Run with: python3.11 workflow2_news.py
Or scheduled via cron / APScheduler.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'config'))

import requests
import json
import hashlib
from datetime import datetime, timedelta
import pytz
import time

from config import (
    FINNHUB_API_KEY, PORTFOLIO, TIMEZONE,
    TRUSTED_SOURCES, NEWS_KEYWORDS
)
from telegram_utils import send_telegram, msg_news_alert, now_dubai
from sheets_logger import log_decision

DUBAI_TZ = pytz.timezone(TIMEZONE)
SEEN_FILE = os.path.join(os.path.dirname(__file__), '..', 'logs', 'seen_news.json')

os.makedirs(os.path.dirname(SEEN_FILE), exist_ok=True)


def load_seen_hashes() -> set:
    """Load previously seen news hashes to avoid duplicates."""
    if os.path.exists(SEEN_FILE):
        try:
            with open(SEEN_FILE) as f:
                data = json.load(f)
            # Clean old hashes (older than 48 hours)
            cutoff = time.time() - 48 * 3600
            data = {k: v for k, v in data.items() if v > cutoff}
            return set(data.keys())
        except:
            pass
    return set()


def save_seen_hash(news_hash: str):
    """Save a news hash with current timestamp."""
    data = {}
    if os.path.exists(SEEN_FILE):
        try:
            with open(SEEN_FILE) as f:
                data = json.load(f)
        except:
            pass
    data[news_hash] = time.time()
    # Keep only last 48 hours
    cutoff = time.time() - 48 * 3600
    data = {k: v for k, v in data.items() if v > cutoff}
    with open(SEEN_FILE, 'w') as f:
        json.dump(data, f)


def news_hash(article: dict) -> str:
    """Create a unique hash for a news article."""
    key = f"{article.get('id', '')}{article.get('headline', '')}"
    return hashlib.md5(key.encode()).hexdigest()


def fetch_news(ticker: str, hours_back: int = 12) -> list:
    """Fetch company news from Finnhub for the last N hours."""
    now = datetime.now(pytz.UTC)
    from_dt = now - timedelta(hours=hours_back)
    
    url = "https://finnhub.io/api/v1/company-news"
    params = {
        "symbol": ticker,
        "from": from_dt.strftime("%Y-%m-%d"),
        "to": now.strftime("%Y-%m-%d"),
        "token": FINNHUB_API_KEY,
    }
    
    try:
        r = requests.get(url, params=params, timeout=15)
        if r.status_code == 200:
            articles = r.json()
            # Filter to only articles within hours_back window
            cutoff_ts = from_dt.timestamp()
            return [a for a in articles if a.get("datetime", 0) >= cutoff_ts]
        else:
            print(f"[News] Finnhub error for {ticker}: {r.status_code}")
            return []
    except Exception as e:
        print(f"[News] Exception for {ticker}: {e}")
        return []


def is_material_news(article: dict, ticker: str) -> bool:
    """Check if news is material based on keywords and source."""
    headline = article.get("headline", "").lower()
    source = article.get("source", "").lower()
    summary = article.get("summary", "").lower()
    
    # Check trusted sources
    source_ok = any(s in source for s in TRUSTED_SOURCES)
    
    # Check global keywords
    global_match = any(kw.lower() in headline or kw.lower() in summary 
                       for kw in NEWS_KEYWORDS)
    
    # Check ticker-specific keywords
    stock_keywords = PORTFOLIO.get(ticker, {}).get("keywords", [])
    ticker_match = any(kw.lower() in headline or kw.lower() in summary 
                       for kw in stock_keywords)
    
    return source_ok and (global_match or ticker_match)


def format_pub_time(ts: int) -> str:
    """Format Unix timestamp to Dubai time string."""
    try:
        dt = datetime.fromtimestamp(ts, tz=DUBAI_TZ)
        return dt.strftime("%Y-%m-%d %H:%M %Z")
    except:
        return "Unknown"


def run_news_check():
    """Main function — check news for all 10 tickers."""
    print(f"[Workflow 2] Starting news check at {now_dubai()}")
    seen = load_seen_hashes()
    alerts_sent = 0
    
    for ticker in PORTFOLIO.keys():
        print(f"[News] Checking {ticker}...")
        articles = fetch_news(ticker, hours_back=12)
        
        for article in articles:
            h = news_hash(article)
            if h in seen:
                continue  # Already sent
            
            if not is_material_news(article, ticker):
                continue  # Not material
            
            # Send alert
            headline = article.get("headline", "No headline")
            source = article.get("source", "Unknown")
            pub_time = format_pub_time(article.get("datetime", 0))
            summary = article.get("summary", "No summary available")
            url = article.get("url", "")
            
            message = msg_news_alert(ticker, headline, source, pub_time, summary, url)
            success = send_telegram(message)
            
            if success:
                save_seen_hash(h)
                log_decision(ticker, "NEWS", 0.0, f"Material news: {headline[:100]}", source)
                alerts_sent += 1
                print(f"[News] Alert sent for {ticker}: {headline[:60]}")
                time.sleep(1)  # Rate limit: 1 message/second
        
        time.sleep(0.5)  # Finnhub rate limit: 60 calls/minute on free tier
    
    print(f"[Workflow 2] News check complete. {alerts_sent} alerts sent.")
    
    if alerts_sent == 0:
        print(f"[Workflow 2] No material news found in last 12 hours.")
    
    return alerts_sent


if __name__ == "__main__":
    run_news_check()
