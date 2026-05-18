"""
Google Sheets Setup Script
Creates "Alaa Portfolio Control Center" with all 4 tabs pre-populated.
Uses gspread with service account credentials.
"""

import sys
import os
sys.path.insert(0, '/home/ubuntu/portfolio_agent')

import gspread
from google.oauth2.service_account import Credentials
from config.config import (
    PORTFOLIO, GOOGLE_SHEET_NAME, GOOGLE_OWNER_EMAIL,
    INITIAL_CAPITAL_AED, MONTHLY_ADDITION_AED
)

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

SERVICE_ACCOUNT_FILE = "/home/ubuntu/portfolio_agent/config/service_account.json"


def get_client():
    creds = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
    return gspread.authorize(creds)


def setup_control_center(ws):
    """Tab 1: Control Center"""
    ws.clear()

    headers = [
        "#", "Ticker", "Weight", "Entry Low (USD)", "Entry High (USD)",
        "Hard Stop (USD)", "Target Low (USD)", "Target High (USD)",
        "Tranche 1 (AED)", "Tranche 2 (AED)", "Tranche 3 (AED)",
        "Status", "T1 Execution Date", "T1 Execution Price",
        "T2 Execution Date", "T2 Execution Price",
        "T3 Execution Date", "T3 Execution Price",
        "Last Alert Time", "Notes"
    ]

    rows = [headers]
    for i, (ticker, d) in enumerate(PORTFOLIO.items(), 1):
        rows.append([
            i, ticker, f"{int(d['weight']*100)}%",
            d["entry_low"], d["entry_high"],
            d["hard_stop"],
            d["target_low"], d["target_high"],
            d["tranche_1_aed"], d["tranche_2_aed"], d["tranche_3_aed"],
            "Pending", "", "", "", "", "", "", "", ""
        ])

    ws.update("A1", rows)

    # Format header row
    ws.format("A1:T1", {
        "backgroundColor": {"red": 0.0, "green": 0.18, "blue": 0.36},
        "textFormat": {"bold": True, "foregroundColor": {"red": 1, "green": 1, "blue": 1}},
        "horizontalAlignment": "CENTER"
    })

    # Freeze header row
    ws.freeze(rows=1)

    print("  ✅ Tab 1: Control Center created")


def setup_decision_log(ws):
    """Tab 2: Decision Log"""
    ws.clear()

    headers = [
        "Timestamp", "Ticker", "Alert Type", "Price at Alert (USD)",
        "Agent Message", "My Decision", "Amount Executed (AED)", "Reason / Notes"
    ]

    ws.update("A1", [headers])
    ws.format("A1:H1", {
        "backgroundColor": {"red": 0.13, "green": 0.37, "blue": 0.13},
        "textFormat": {"bold": True, "foregroundColor": {"red": 1, "green": 1, "blue": 1}},
        "horizontalAlignment": "CENTER"
    })
    ws.freeze(rows=1)

    # Add validation note
    ws.update("A2", [["← Rows auto-appended by Portfolio Agent on every alert"]])
    print("  ✅ Tab 2: Decision Log created")


def setup_catalysts_tracker(ws):
    """Tab 3: Catalysts Tracker"""
    ws.clear()

    headers = [
        "Ticker", "Catalyst Description", "Expected Date", "Status", "Decision Rule"
    ]

    catalysts = [
        ["NBIS", "Q2 2026 earnings — ARR & Meta delivery update", "Aug 2026", "Pending",
         "If ARR > $2.5B and Meta on schedule → Add T2"],
        ["ALAB", "Q2 2026 earnings — Beat $360M + raise H2 guide", "Aug 2026", "Pending",
         "If beat + raise → Add T2"],
        ["CCJ", "Saskatchewan Key Lake recovery + Q2 earnings", "Jul 31, 2026", "Pending",
         "If full production restored → Add T2"],
        ["GPCR", "ADA Scientific Sessions presentation", "Jun 5–9, 2026", "Pending",
         "If positive Phase 2 OLE data → Add T2"],
        ["RKLB", "Neutron first launch milestone + DoD contracts", "Q4 2026", "Pending",
         "If Neutron on schedule + new DoD win → Add T2"],
        ["HOOD", "Q2 2026 — event contracts growth", "Jul 2026", "Pending",
         "If event contracts grow >250% YoY → Add T2"],
        ["VKTX", "ADA + interim VANQUISH data", "Jun 5–9, 2026", "Pending",
         "If positive interim → Add T2"],
        ["OKLO", "NRC progress + Meta Ohio site progress", "Q2/Q3 2026", "Pending",
         "If NRC milestone met → Add T2"],
        ["POET", "Lumilens revenue recognition + Q2 earnings", "Aug 2026", "Pending",
         "If revenue recognized → Add T2"],
        ["IONQ", "Q2 revenue ≥ $65M + FY guide intact", "Aug 12, 2026", "Pending",
         "If beat + guide intact → Add T2"],
    ]

    ws.update("A1", [headers] + catalysts)
    ws.format("A1:E1", {
        "backgroundColor": {"red": 0.36, "green": 0.18, "blue": 0.0},
        "textFormat": {"bold": True, "foregroundColor": {"red": 1, "green": 1, "blue": 1}},
        "horizontalAlignment": "CENTER"
    })
    ws.freeze(rows=1)
    print("  ✅ Tab 3: Catalysts Tracker created")


def setup_cash_tracker(ws):
    """Tab 4: Cash Position Tracker"""
    ws.clear()

    data = [
        ["CASH POSITION TRACKER", ""],
        ["", ""],
        ["Initial Capital", f"{INITIAL_CAPITAL_AED:,} AED"],
        ["Monthly Addition", f"{MONTHLY_ADDITION_AED:,} AED"],
        ["", ""],
        ["Total Invested to Date (AED)", "=SUMIF('Decision Log'!F:F,\"Execute\",'Decision Log'!G:G)+SUMIF('Decision Log'!F:F,\"Partial\",'Decision Log'!G:G)"],
        ["Cash Reserve Remaining (AED)", f"={INITIAL_CAPITAL_AED}-B6"],
        ["Cash Reserve %", "=B7/B3*100&\"%\""],
        ["", ""],
        ["Portfolio Current Value (USD)", "Manual — update after each session"],
        ["Portfolio Current Value (AED)", "=B10*3.67"],
        ["", ""],
        ["NOTES", ""],
        ["USD/AED Rate", "3.67 (fixed)"],
        ["Cash Reserve Target", "21% minimum"],
        ["Max Single Position", "12% (NBIS)"],
    ]

    ws.update("A1", data)
    ws.format("A1:B1", {
        "backgroundColor": {"red": 0.0, "green": 0.18, "blue": 0.36},
        "textFormat": {"bold": True, "foregroundColor": {"red": 1, "green": 1, "blue": 1}, "fontSize": 14},
    })
    ws.format("A3:A16", {"textFormat": {"bold": True}})
    ws.freeze(rows=2)
    print("  ✅ Tab 4: Cash Position Tracker created")


def main():
    print("\n📊 Setting up Google Sheet: 'Alaa Portfolio Control Center'")
    print("=" * 60)

    client = get_client()

    # Create or open spreadsheet
    try:
        sh = client.open(GOOGLE_SHEET_NAME)
        print(f"  Found existing sheet: {sh.url}")
    except gspread.SpreadsheetNotFound:
        sh = client.create(GOOGLE_SHEET_NAME)
        print(f"  Created new sheet: {sh.url}")

    # Share with owner
    sh.share(GOOGLE_OWNER_EMAIL, perm_type="user", role="owner", notify=True)
    print(f"  Shared with: {GOOGLE_OWNER_EMAIL}")

    # Setup Tab 1: Control Center
    try:
        ws1 = sh.worksheet("Control Center")
    except gspread.WorksheetNotFound:
        ws1 = sh.add_worksheet("Control Center", rows=50, cols=25)
    setup_control_center(ws1)

    # Setup Tab 2: Decision Log
    try:
        ws2 = sh.worksheet("Decision Log")
    except gspread.WorksheetNotFound:
        ws2 = sh.add_worksheet("Decision Log", rows=1000, cols=10)
    setup_decision_log(ws2)

    # Setup Tab 3: Catalysts Tracker
    try:
        ws3 = sh.worksheet("Catalysts Tracker")
    except gspread.WorksheetNotFound:
        ws3 = sh.add_worksheet("Catalysts Tracker", rows=20, cols=6)
    setup_catalysts_tracker(ws3)

    # Setup Tab 4: Cash Position Tracker
    try:
        ws4 = sh.worksheet("Cash Position Tracker")
    except gspread.WorksheetNotFound:
        ws4 = sh.add_worksheet("Cash Position Tracker", rows=30, cols=3)
    setup_cash_tracker(ws4)

    # Remove default "Sheet1" if exists
    try:
        default = sh.worksheet("Sheet1")
        sh.del_worksheet(default)
        print("  Removed default Sheet1")
    except Exception:
        pass

    print(f"\n✅ Google Sheet ready!")
    print(f"   URL: {sh.url}")
    print(f"   ID:  {sh.id}")

    # Save sheet ID for other scripts
    with open("/home/ubuntu/portfolio_agent/config/sheet_id.txt", "w") as f:
        f.write(sh.id)

    return sh.url, sh.id


if __name__ == "__main__":
    url, sid = main()
    print(f"\nSheet URL: {url}")
    print(f"Sheet ID:  {sid}")
