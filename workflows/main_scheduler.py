"""
Main Scheduler — Portfolio Monitoring Agent
Orchestrates all 4 workflows using APScheduler.

Schedules:
  - Workflow 1 (Webhook): Runs as a persistent Flask server
  - Workflow 2 (News): 17:00 and 00:30 Dubai time daily
  - Workflow 3 (Earnings): 08:00 Dubai time daily
  - Workflow 4 (SEC 8-K): Every 60 minutes, 14:30–04:00 Dubai time

Run with: python3.11 main_scheduler.py
This starts both the webhook server and all scheduled tasks.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'config'))

import threading
import time
from datetime import datetime
import pytz

from config import TIMEZONE, WEBHOOK_PORT
from telegram_utils import send_telegram, msg_system_startup, now_dubai

DUBAI_TZ = pytz.timezone(TIMEZONE)


def run_workflow1():
    """Start the TradingView webhook server in a thread."""
    from workflow1_webhook import app
    print(f"[Scheduler] Starting Workflow 1 (Webhook) on port {WEBHOOK_PORT}")
    app.run(host="0.0.0.0", port=WEBHOOK_PORT, debug=False, use_reloader=False)


def run_workflow2():
    """Run the news monitor."""
    try:
        from workflow2_news import run_news_check
        run_news_check()
    except Exception as e:
        print(f"[Scheduler] Workflow 2 error: {e}")
        send_telegram(f"⚠️ *News Monitor Error*\n\n`{str(e)[:200]}`\n🕒 {now_dubai()}")


def run_workflow3():
    """Run the earnings watchdog."""
    try:
        from workflow3_earnings import run_earnings_check
        run_earnings_check()
    except Exception as e:
        print(f"[Scheduler] Workflow 3 error: {e}")
        send_telegram(f"⚠️ *Earnings Watchdog Error*\n\n`{str(e)[:200]}`\n🕒 {now_dubai()}")


def run_workflow4():
    """Run the SEC 8-K monitor (only during active hours)."""
    try:
        from workflow4_sec import run_sec_check, is_us_market_hours_dubai
        if is_us_market_hours_dubai():
            run_sec_check()
        else:
            print(f"[Scheduler] Workflow 4 skipped — outside US market hours")
    except Exception as e:
        print(f"[Scheduler] Workflow 4 error: {e}")
        send_telegram(f"⚠️ *SEC Monitor Error*\n\n`{str(e)[:200]}`\n🕒 {now_dubai()}")


def should_run_now(target_hour: int, target_minute: int, tolerance_minutes: int = 2) -> bool:
    """Check if current time matches a target time within tolerance."""
    now = datetime.now(DUBAI_TZ)
    target_total = target_hour * 60 + target_minute
    current_total = now.hour * 60 + now.minute
    return abs(current_total - target_total) <= tolerance_minutes


def main():
    """Main scheduler loop."""
    print(f"[Scheduler] Portfolio Monitoring Agent starting at {now_dubai()}")
    
    # Send startup notification
    send_telegram(msg_system_startup())
    
    # Start Workflow 1 (webhook server) in background thread
    webhook_thread = threading.Thread(target=run_workflow1, daemon=True)
    webhook_thread.start()
    print(f"[Scheduler] Workflow 1 (Webhook) started on port {WEBHOOK_PORT}")
    
    # Track what's been run to avoid double-firing
    last_run = {
        "news_1700": None,
        "news_0030": None,
        "earnings_0800": None,
        "sec_hourly": None,
    }
    
    print(f"[Scheduler] All workflows initialized. Entering main loop...")
    
    while True:
        now = datetime.now(DUBAI_TZ)
        current_date = now.date()
        current_hour = now.hour
        current_minute = now.minute
        
        # ── Workflow 2: News at 17:00 Dubai ──
        if (current_hour == 17 and current_minute < 5 and 
                last_run["news_1700"] != current_date):
            print(f"[Scheduler] Triggering Workflow 2 (News 17:00)")
            threading.Thread(target=run_workflow2, daemon=True).start()
            last_run["news_1700"] = current_date
        
        # ── Workflow 2: News at 00:30 Dubai ──
        if (current_hour == 0 and current_minute >= 30 and current_minute < 35 and
                last_run["news_0030"] != current_date):
            print(f"[Scheduler] Triggering Workflow 2 (News 00:30)")
            threading.Thread(target=run_workflow2, daemon=True).start()
            last_run["news_0030"] = current_date
        
        # ── Workflow 3: Earnings at 08:00 Dubai ──
        if (current_hour == 8 and current_minute < 5 and
                last_run["earnings_0800"] != current_date):
            print(f"[Scheduler] Triggering Workflow 3 (Earnings 08:00)")
            threading.Thread(target=run_workflow3, daemon=True).start()
            last_run["earnings_0800"] = current_date
        
        # ── Workflow 4: SEC 8-K every 60 minutes ──
        current_hour_key = f"{current_date}_{current_hour}"
        if (current_minute < 5 and last_run["sec_hourly"] != current_hour_key):
            print(f"[Scheduler] Triggering Workflow 4 (SEC 8-K hourly)")
            threading.Thread(target=run_workflow4, daemon=True).start()
            last_run["sec_hourly"] = current_hour_key
        
        time.sleep(60)  # Check every minute


if __name__ == "__main__":
    main()
