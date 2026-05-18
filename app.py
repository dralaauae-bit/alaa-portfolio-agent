"""
Main entry point for Render.com deployment.
Runs the Flask webhook server + all scheduled workflows in one process.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'config'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'workflows'))

import threading
import time
from datetime import datetime
import pytz

from config import TIMEZONE, WEBHOOK_PORT
from telegram_utils import send_telegram, msg_system_startup, now_dubai

DUBAI_TZ = pytz.timezone(TIMEZONE)


def run_workflow2():
    try:
        from workflow2_news import run_news_check
        run_news_check()
    except Exception as e:
        send_telegram(f"⚠️ *News Monitor Error*\n\n`{str(e)[:200]}`\n🕒 {now_dubai()}")


def run_workflow3():
    try:
        from workflow3_earnings import run_earnings_check
        run_earnings_check()
    except Exception as e:
        send_telegram(f"⚠️ *Earnings Watchdog Error*\n\n`{str(e)[:200]}`\n🕒 {now_dubai()}")


def run_workflow4():
    try:
        from workflow4_sec import run_sec_check, is_us_market_hours_dubai
        if is_us_market_hours_dubai():
            run_sec_check()
    except Exception as e:
        send_telegram(f"⚠️ *SEC Monitor Error*\n\n`{str(e)[:200]}`\n🕒 {now_dubai()}")


def scheduler_loop():
    """Background scheduler thread."""
    # Send startup notification
    send_telegram(msg_system_startup())

    last_run = {
        "news_1700": None,
        "news_0030": None,
        "earnings_0800": None,
        "sec_hourly": None,
    }

    while True:
        now = datetime.now(DUBAI_TZ)
        current_date = now.date()
        current_hour = now.hour
        current_minute = now.minute
        current_hour_key = f"{current_date}_{current_hour}"

        # News at 17:00 Dubai
        if current_hour == 17 and current_minute < 5 and last_run["news_1700"] != current_date:
            threading.Thread(target=run_workflow2, daemon=True).start()
            last_run["news_1700"] = current_date

        # News at 00:30 Dubai
        if current_hour == 0 and 30 <= current_minute < 35 and last_run["news_0030"] != current_date:
            threading.Thread(target=run_workflow2, daemon=True).start()
            last_run["news_0030"] = current_date

        # Earnings at 08:00 Dubai
        if current_hour == 8 and current_minute < 5 and last_run["earnings_0800"] != current_date:
            threading.Thread(target=run_workflow3, daemon=True).start()
            last_run["earnings_0800"] = current_date

        # SEC 8-K every hour
        if current_minute < 5 and last_run["sec_hourly"] != current_hour_key:
            threading.Thread(target=run_workflow4, daemon=True).start()
            last_run["sec_hourly"] = current_hour_key

        time.sleep(60)


# Start scheduler in background thread
scheduler_thread = threading.Thread(target=scheduler_loop, daemon=True)
scheduler_thread.start()

# Import the Flask app (this is what gunicorn will serve)
from workflow1_webhook import app

if __name__ == "__main__":
    port = int(os.environ.get("PORT", WEBHOOK_PORT))
    app.run(host="0.0.0.0", port=port, debug=False)
