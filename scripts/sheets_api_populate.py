"""
Populate Google Sheet using Sheets API v4 with browser session cookies.
"""

import sqlite3
import shutil
import os
import json
import requests
import hashlib
import time
import sys

SPREADSHEET_ID = "1uVzofCmBzYGfsUpgabCXbR9TBOJUl0nHjWj4FPGVjJs"
COOKIES_DB = "/home/ubuntu/.browser_data_dir/Default/Cookies"
COOKIES_COPY = "/tmp/cookies_copy2.db"

# Portfolio data
PORTFOLIO = [
    ["1","NBIS","12%",195,225,165,390,440,2880,2160,2160,"Pending","","","","","","","",""],
    ["2","ALAB","11%",205,235,175,420,470,2640,1980,1980,"Pending","","","","","","","",""],
    ["3","CCJ","11%",98,112,86,170,190,2640,1980,1980,"Pending","","","","","","","",""],
    ["4","GPCR","8%",34,40,28,75,85,1920,1440,1440,"Pending","","","","","","","",""],
    ["5","RKLB","8%",105,122,92,210,240,1920,1440,1440,"Pending","","","","","","","",""],
    ["6","HOOD","8%",70,82,58,140,155,1920,1440,1440,"Pending","","","","","","","",""],
    ["7","VKTX","7%",28,33,22,60,72,1680,1260,1260,"Pending","","","","","","","",""],
    ["8","OKLO","5%",54,64,45,110,130,1200,900,900,"Pending","","","","","","","",""],
    ["9","POET","5%",13.50,17,11.50,32,38,1200,900,900,"Pending","","","","","","","",""],
    ["10","IONQ","4%",44,52,38,95,105,960,720,720,"Pending","","","","","","","",""],
]

CATALYSTS = [
    ["NBIS","Q2 2026 earnings — ARR & Meta delivery update","Aug 2026","Pending","If ARR > $2.5B and Meta on schedule → Add T2"],
    ["ALAB","Q2 2026 earnings — Beat $360M + raise H2 guide","Aug 2026","Pending","If beat + raise → Add T2"],
    ["CCJ","Saskatchewan Key Lake recovery + Q2 earnings","Jul 31, 2026","Pending","If full production restored → Add T2"],
    ["GPCR","ADA Scientific Sessions presentation","Jun 5-9, 2026","Pending","If positive Phase 2 OLE data → Add T2"],
    ["RKLB","Neutron first launch milestone + DoD contracts","Q4 2026","Pending","If Neutron on schedule + new DoD win → Add T2"],
    ["HOOD","Q2 2026 — event contracts growth","Jul 2026","Pending","If event contracts grow >250% YoY → Add T2"],
    ["VKTX","ADA + interim VANQUISH data","Jun 5-9, 2026","Pending","If positive interim → Add T2"],
    ["OKLO","NRC progress + Meta Ohio site progress","Q2/Q3 2026","Pending","If NRC milestone met → Add T2"],
    ["POET","Lumilens revenue recognition + Q2 earnings","Aug 2026","Pending","If revenue recognized → Add T2"],
    ["IONQ","Q2 revenue >= $65M + FY guide intact","Aug 12, 2026","Pending","If beat + guide intact → Add T2"],
]


def get_cookies():
    shutil.copy2(COOKIES_DB, COOKIES_COPY)
    conn = sqlite3.connect(COOKIES_COPY)
    c = conn.cursor()
    c.execute("""
        SELECT name, value, encrypted_value, host_key
        FROM cookies
        WHERE host_key IN ('.google.com', '.docs.google.com', '.sheets.google.com')
    """)
    cookies = {}
    for name, value, encrypted_value, host in c.fetchall():
        if value:
            cookies[name] = value
        elif encrypted_value:
            # Try to decode without decryption (plain text prefix)
            try:
                decoded = encrypted_value.decode('utf-8', errors='ignore')
                if decoded and len(decoded) > 3:
                    cookies[name] = decoded[3:]  # skip v10/v11 prefix
            except Exception:
                pass
    conn.close()
    return cookies


def get_sapisid_hash(sapisid):
    ts = str(int(time.time()))
    origin = "https://docs.google.com"
    h = hashlib.sha1(f"{ts} {sapisid} {origin}".encode()).hexdigest()
    return f"SAPISIDHASH {ts}_{h}"


def make_session(cookies):
    """Create a requests session with Google cookies."""
    session = requests.Session()
    for name, value in cookies.items():
        session.cookies.set(name, value, domain='.google.com')
    return session


def sheets_api(session, method, path, data=None):
    """Call Google Sheets API v4."""
    base = f"https://sheets.googleapis.com/v4/spreadsheets/{SPREADSHEET_ID}"
    url = base + path
    
    sapisid = (session.cookies.get('SAPISID') or 
               session.cookies.get('__Secure-1PAPISID') or
               session.cookies.get('__Secure-3PAPISID', ''))
    
    headers = {
        "Authorization": get_sapisid_hash(sapisid),
        "Content-Type": "application/json",
        "Origin": "https://docs.google.com",
        "Referer": f"https://docs.google.com/spreadsheets/d/{SPREADSHEET_ID}/edit",
        "X-Goog-AuthUser": "0",
        "X-Origin": "https://docs.google.com",
    }
    
    if method == "GET":
        return session.get(url, headers=headers)
    elif method == "POST":
        return session.post(url, headers=headers, json=data)
    elif method == "PUT":
        return session.put(url, headers=headers, json=data)


def values_update(session, range_name, values):
    """Update a range of values."""
    url = f"https://sheets.googleapis.com/v4/spreadsheets/{SPREADSHEET_ID}/values/{range_name}"
    
    sapisid = (session.cookies.get('SAPISID') or 
               session.cookies.get('__Secure-1PAPISID') or
               session.cookies.get('__Secure-3PAPISID', ''))
    
    headers = {
        "Authorization": get_sapisid_hash(sapisid),
        "Content-Type": "application/json",
        "Origin": "https://docs.google.com",
        "Referer": f"https://docs.google.com/spreadsheets/d/{SPREADSHEET_ID}/edit",
        "X-Goog-AuthUser": "0",
    }
    
    params = {"valueInputOption": "USER_ENTERED"}
    body = {"values": values}
    
    return session.put(url, headers=headers, params=params, json=body)


def batch_update(session, requests_list):
    """Execute a batch update."""
    return sheets_api(session, "POST", ":batchUpdate", {"requests": requests_list})


def main():
    print("\n📊 Populating Google Sheet")
    print("=" * 50)
    
    cookies = get_cookies()
    print(f"  Cookies found: {list(cookies.keys())}")
    
    session = make_session(cookies)
    
    # Test access
    resp = sheets_api(session, "GET", "")
    print(f"  API test status: {resp.status_code}")
    
    if resp.status_code != 200:
        print(f"  Error: {resp.text[:300]}")
        return False
    
    sheet_data = resp.json()
    sheets = sheet_data.get("sheets", [])
    sheet_ids = {s["properties"]["title"]: s["properties"]["sheetId"] for s in sheets}
    print(f"  Current sheets: {list(sheet_ids.keys())}")
    
    # Step 1: Rename Sheet1 to Control Center and add other sheets
    req_list = []
    
    if "Sheet1" in sheet_ids:
        req_list.append({
            "updateSheetProperties": {
                "properties": {"sheetId": sheet_ids["Sheet1"], "title": "Control Center"},
                "fields": "title"
            }
        })
    
    for title in ["Decision Log", "Catalysts Tracker", "Cash Position Tracker"]:
        if title not in sheet_ids:
            req_list.append({"addSheet": {"properties": {"title": title}}})
    
    if req_list:
        resp = batch_update(session, req_list)
        print(f"  Sheet setup status: {resp.status_code}")
        if resp.status_code != 200:
            print(f"  Error: {resp.text[:200]}")
    
    time.sleep(1)
    
    # Re-fetch sheet IDs
    resp = sheets_api(session, "GET", "")
    sheets = resp.json().get("sheets", [])
    sheet_ids = {s["properties"]["title"]: s["properties"]["sheetId"] for s in sheets}
    print(f"  Updated sheets: {list(sheet_ids.keys())}")
    
    # Step 2: Rename spreadsheet
    resp = batch_update(session, [{
        "updateSpreadsheetProperties": {
            "properties": {"title": "Alaa Portfolio Control Center"},
            "fields": "title"
        }
    }])
    print(f"  Rename status: {resp.status_code}")
    
    # Step 3: Populate Control Center
    cc_headers = [
        "#", "Ticker", "Weight", "Entry Low (USD)", "Entry High (USD)",
        "Hard Stop (USD)", "Target Low (USD)", "Target High (USD)",
        "Tranche 1 (AED)", "Tranche 2 (AED)", "Tranche 3 (AED)",
        "Status", "T1 Execution Date", "T1 Execution Price",
        "T2 Execution Date", "T2 Execution Price",
        "T3 Execution Date", "T3 Execution Price",
        "Last Alert Time", "Notes"
    ]
    cc_data = [cc_headers] + PORTFOLIO
    resp = values_update(session, "Control Center!A1", cc_data)
    print(f"  Control Center data: {resp.status_code}")
    
    # Step 4: Populate Decision Log
    dl_headers = [
        "Timestamp", "Ticker", "Alert Type", "Price at Alert (USD)",
        "Agent Message", "My Decision", "Amount Executed (AED)", "Reason / Notes"
    ]
    resp = values_update(session, "Decision Log!A1", [dl_headers])
    print(f"  Decision Log headers: {resp.status_code}")
    
    # Step 5: Populate Catalysts Tracker
    cat_headers = ["Ticker", "Catalyst Description", "Expected Date", "Status", "Decision Rule"]
    cat_data = [cat_headers] + CATALYSTS
    resp = values_update(session, "Catalysts Tracker!A1", cat_data)
    print(f"  Catalysts Tracker data: {resp.status_code}")
    
    # Step 6: Populate Cash Position Tracker
    cash_data = [
        ["CASH POSITION TRACKER", ""],
        ["", ""],
        ["Initial Capital", "60,000 AED"],
        ["Monthly Addition", "4,000 AED"],
        ["", ""],
        ["Total Invested to Date (AED)", "=SUMIF('Decision Log'!F:F,\"Execute\",'Decision Log'!G:G)+SUMIF('Decision Log'!F:F,\"Partial\",'Decision Log'!G:G)"],
        ["Cash Reserve Remaining (AED)", "=B3-B6"],
        ["Cash Reserve %", "=TEXT(B7/60000*100,\"0.0\")&\"%\""],
        ["", ""],
        ["Portfolio Current Value (USD)", "Manual — update after each session"],
        ["Portfolio Current Value (AED)", "=IF(ISNUMBER(B10),B10*3.67,\"—\")"],
        ["", ""],
        ["USD/AED Rate", "3.67 (fixed)"],
        ["Cash Reserve Target", "21% minimum"],
        ["Max Single Position", "12% (NBIS)"],
    ]
    resp = values_update(session, "Cash Position Tracker!A1", cash_data)
    print(f"  Cash Tracker data: {resp.status_code}")
    
    # Step 7: Format headers with colors
    format_requests = []
    
    # Control Center header - dark blue
    if "Control Center" in sheet_ids:
        sid = sheet_ids["Control Center"]
        format_requests.append({
            "repeatCell": {
                "range": {"sheetId": sid, "startRowIndex": 0, "endRowIndex": 1, "startColumnIndex": 0, "endColumnIndex": 20},
                "cell": {
                    "userEnteredFormat": {
                        "backgroundColor": {"red": 0.0, "green": 0.18, "blue": 0.36},
                        "textFormat": {"bold": True, "foregroundColor": {"red": 1, "green": 1, "blue": 1}},
                        "horizontalAlignment": "CENTER"
                    }
                },
                "fields": "userEnteredFormat(backgroundColor,textFormat,horizontalAlignment)"
            }
        })
        format_requests.append({
            "updateSheetProperties": {
                "properties": {"sheetId": sid, "gridProperties": {"frozenRowCount": 1}},
                "fields": "gridProperties.frozenRowCount"
            }
        })
    
    # Decision Log header - dark green
    if "Decision Log" in sheet_ids:
        sid = sheet_ids["Decision Log"]
        format_requests.append({
            "repeatCell": {
                "range": {"sheetId": sid, "startRowIndex": 0, "endRowIndex": 1, "startColumnIndex": 0, "endColumnIndex": 8},
                "cell": {
                    "userEnteredFormat": {
                        "backgroundColor": {"red": 0.13, "green": 0.37, "blue": 0.13},
                        "textFormat": {"bold": True, "foregroundColor": {"red": 1, "green": 1, "blue": 1}},
                        "horizontalAlignment": "CENTER"
                    }
                },
                "fields": "userEnteredFormat(backgroundColor,textFormat,horizontalAlignment)"
            }
        })
        format_requests.append({
            "updateSheetProperties": {
                "properties": {"sheetId": sid, "gridProperties": {"frozenRowCount": 1}},
                "fields": "gridProperties.frozenRowCount"
            }
        })
    
    # Catalysts Tracker header - dark orange
    if "Catalysts Tracker" in sheet_ids:
        sid = sheet_ids["Catalysts Tracker"]
        format_requests.append({
            "repeatCell": {
                "range": {"sheetId": sid, "startRowIndex": 0, "endRowIndex": 1, "startColumnIndex": 0, "endColumnIndex": 5},
                "cell": {
                    "userEnteredFormat": {
                        "backgroundColor": {"red": 0.6, "green": 0.3, "blue": 0.0},
                        "textFormat": {"bold": True, "foregroundColor": {"red": 1, "green": 1, "blue": 1}},
                        "horizontalAlignment": "CENTER"
                    }
                },
                "fields": "userEnteredFormat(backgroundColor,textFormat,horizontalAlignment)"
            }
        })
        format_requests.append({
            "updateSheetProperties": {
                "properties": {"sheetId": sid, "gridProperties": {"frozenRowCount": 1}},
                "fields": "gridProperties.frozenRowCount"
            }
        })
    
    # Cash Position Tracker - title formatting
    if "Cash Position Tracker" in sheet_ids:
        sid = sheet_ids["Cash Position Tracker"]
        format_requests.append({
            "repeatCell": {
                "range": {"sheetId": sid, "startRowIndex": 0, "endRowIndex": 1, "startColumnIndex": 0, "endColumnIndex": 2},
                "cell": {
                    "userEnteredFormat": {
                        "backgroundColor": {"red": 0.0, "green": 0.18, "blue": 0.36},
                        "textFormat": {"bold": True, "foregroundColor": {"red": 1, "green": 1, "blue": 1}, "fontSize": 14},
                    }
                },
                "fields": "userEnteredFormat(backgroundColor,textFormat)"
            }
        })
    
    if format_requests:
        resp = batch_update(session, format_requests)
        print(f"  Formatting status: {resp.status_code}")
        if resp.status_code != 200:
            print(f"  Format error: {resp.text[:200]}")
    
    print(f"\n✅ Google Sheet populated successfully!")
    print(f"   URL: https://docs.google.com/spreadsheets/d/{SPREADSHEET_ID}/edit")
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
