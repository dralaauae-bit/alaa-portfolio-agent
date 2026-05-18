"""
Telegram Utilities — Portfolio Monitoring Agent
Handles all message formatting and sending to Telegram.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'config'))

import requests
from datetime import datetime
import pytz
from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, TIMEZONE

DUBAI_TZ = pytz.timezone(TIMEZONE)

def now_dubai() -> str:
    return datetime.now(DUBAI_TZ).strftime("%Y-%m-%d %H:%M:%S %Z")

def send_telegram(message: str, parse_mode: str = "Markdown") -> bool:
    """Send a message to the configured Telegram chat."""
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message,
        "parse_mode": parse_mode,
        "disable_web_page_preview": True,
    }
    try:
        r = requests.post(url, json=payload, timeout=10)
        if r.status_code == 200:
            return True
        else:
            print(f"[Telegram ERROR] {r.status_code}: {r.text}")
            return False
    except Exception as e:
        print(f"[Telegram EXCEPTION] {e}")
        return False


# ─────────────────────────────────────────────
# MESSAGE TEMPLATES
# ─────────────────────────────────────────────

def msg_entry_alert(ticker: str, price: float, stock: dict) -> str:
    return (
        f"🟢 *ENTRY ALERT — {ticker}*\n\n"
        f"💵 Current Price: ${price:.2f}\n"
        f"📊 Approved Range: ${stock['entry_low']}–${stock['entry_high']}\n\n"
        f"📌 *Action:*\n"
        f"Execute Tranche 1 \\(40%\\) only\n\n"
        f"💰 Suggested Amount: {stock['tranche_1_aed']:,} AED\n\n"
        f"⚠️ *Discipline Rule:*\n"
        f"Do NOT add Tranche 2 before catalyst confirmation:\n"
        f"_{stock['catalyst']}_\n\n"
        f"🛑 Hard Stop: <${stock['hard_stop']}\n"
        f"🎯 Target: ${stock['target_low']}–${stock['target_high']}\n\n"
        f"📋 Log this decision in Decision Log\n"
        f"🕒 {now_dubai()}"
    )


def msg_stop_alert(ticker: str, price: float, stock: dict) -> str:
    return (
        f"🚨 *STOP LOSS HIT — {ticker}*\n\n"
        f"💵 Current Price: ${price:.2f}\n"
        f"🛑 Hard Stop Level: ${stock['hard_stop']}\n\n"
        f"📌 *MANDATORY Action:*\n"
        f"Exit 100% of position IMMEDIATELY\n\n"
        f"⚠️ Do not wait\\. Do not average down\\.\n"
        f"The thesis is broken\\.\n\n"
        f"📋 Mark Status as \"Stopped\" in Control Center\n"
        f"🕒 {now_dubai()}"
    )


def msg_target_alert(ticker: str, price: float, stock: dict) -> str:
    return (
        f"🎯 *TARGET ZONE REACHED — {ticker}*\n\n"
        f"💵 Current Price: ${price:.2f}\n"
        f"🎯 Target Range: ${stock['target_low']}–${stock['target_high']}\n\n"
        f"📌 *Action:*\n"
        f"Harvest 50% of position now\n"
        f"Let remaining 50% run with trailing stop\n\n"
        f"📋 Update status in Control Center\n"
        f"🕒 {now_dubai()}"
    )


def msg_news_alert(ticker: str, headline: str, source: str, pub_time: str, summary: str, url: str) -> str:
    short_summary = summary[:250] + "..." if len(summary) > 250 else summary
    return (
        f"📰 *MATERIAL NEWS — {ticker}*\n\n"
        f"📰 Headline: {headline}\n"
        f"🔗 Source: {source}\n"
        f"🕒 Published: {pub_time}\n\n"
        f"📖 Summary:\n_{short_summary}_\n\n"
        f"🔗 Full article: {url}\n\n"
        f"⚡ *Suggested Action:*\n"
        f"Review impact on thesis\\. No automatic action\\.\n"
        f"🕒 {now_dubai()}"
    )


def msg_earnings_7day(ticker: str, earnings_date: str, price: float, stock: dict) -> str:
    return (
        f"📅 *EARNINGS REMINDER — {ticker}* \\(7 Days\\)\n\n"
        f"📅 Report Date: {earnings_date}\n"
        f"💵 Current Price: ${price:.2f}\n\n"
        f"🎯 Required Catalyst:\n_{stock['catalyst']}_\n\n"
        f"📌 Start preparing your decision framework now\\.\n"
        f"🕒 {now_dubai()}"
    )


def msg_earnings_48hr(ticker: str, earnings_date: str, price: float, stock: dict) -> str:
    return (
        f"⚠️ *EARNINGS IN 48 HOURS — {ticker}*\n\n"
        f"📅 Report Date: {earnings_date}\n"
        f"💵 Current Price: ${price:.2f}\n\n"
        f"🎯 Required Catalyst:\n_{stock['catalyst']}_\n\n"
        f"📌 *Decision Framework:*\n"
        f"✅ If catalyst MET → Add Tranche 2 next session\n"
        f"❌ If catalyst MISSED → Do NOT add, reassess thesis\n"
        f"⚠️ If MIXED → Wait 48hr for market digestion\n\n"
        f"💰 Tranche 2 Amount \\(if approved\\): {stock['tranche_2_aed']:,} AED\n"
        f"🕒 {now_dubai()}"
    )


def msg_earnings_today(ticker: str, earnings_time: str, price: float, stock: dict) -> str:
    return (
        f"⏰ *EARNINGS TODAY — {ticker}*\n\n"
        f"📅 Report Time: {earnings_time}\n"
        f"🎯 Required Catalyst:\n_{stock['catalyst']}_\n\n"
        f"📌 *Decision Framework:*\n"
        f"✅ If catalyst MET → Add Tranche 2 next session\n"
        f"❌ If catalyst MISSED → Do NOT add, reassess thesis\n"
        f"⚠️ If MIXED → Wait 48hr for market digestion\n\n"
        f"💵 Current Price: ${price:.2f}\n"
        f"💰 Tranche 2 Amount \\(if approved\\): {stock['tranche_2_aed']:,} AED\n"
        f"🕒 {now_dubai()}"
    )


def msg_sec_8k(ticker: str, filed_datetime: str, items: str, edgar_url: str) -> str:
    return (
        f"📄 *SEC 8\\-K FILING — {ticker}*\n\n"
        f"🚨 New material event filed\n\n"
        f"📅 Filed: {filed_datetime}\n"
        f"📋 Items Reported: {items}\n"
        f"🔗 Filing Link: {edgar_url}\n\n"
        f"⚡ *Suggested Action:*\n"
        f"Read filing within 30 mins\\.\n"
        f"Material events often precede price moves\\.\n\n"
        f"📋 Log review decision in Decision Log\n"
        f"🕒 {now_dubai()}"
    )


def msg_system_startup() -> str:
    return (
        f"🤖 *Portfolio Monitoring Agent — ONLINE*\n\n"
        f"✅ All 4 workflows active:\n"
        f"  • Workflow 1: TradingView Webhook Receiver\n"
        f"  • Workflow 2: Finnhub News Monitor\n"
        f"  • Workflow 3: Earnings Watchdog\n"
        f"  • Workflow 4: SEC EDGAR 8-K Monitor\n\n"
        f"📊 Monitoring 10 stocks: NBIS, ALAB, CCJ, GPCR, RKLB, HOOD, VKTX, OKLO, POET, IONQ\n\n"
        f"🕒 Started: {now_dubai()}"
    )
