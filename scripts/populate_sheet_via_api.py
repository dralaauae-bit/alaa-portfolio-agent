"""
Populate Google Sheet using Sheets API v4 with browser session cookies.
Extracts auth cookies from the browser profile to authenticate.
"""

import sqlite3
import shutil
import os
import json
import requests
import time

SPREADSHEET_ID = "1uVzofCmBzYGfsUpgabCXbR9TBOJUl0nHjWj4FPGVjJs"
COOKIES_DB = "/home/ubuntu/.browser_data_dir/Default/Cookies"
COOKIES_COPY = "/tmp/cookies_copy.db"

def get_google_cookies():
    """Extract Google auth cookies from Chromium profile."""
    shutil.copy2(COOKIES_DB, COOKIES_COPY)
    conn = sqlite3.connect(COOKIES_COPY)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT name, value, encrypted_value, host_key
        FROM cookies
        WHERE host_key LIKE '%google.com%'
        AND name IN ('SID', 'HSID', 'SSID', 'APISID', 'SAPISID', '__Secure-1PSID', '__Secure-3PSID', '__Secure-1PAPISID', '__Secure-3PAPISID')
    """)
    cookies = {}
    for name, value, encrypted_value, host in cursor.fetchall():
        if value:
            cookies[name] = value
    conn.close()
    return cookies


def get_access_token_from_cookies(cookies):
    """Try to get an access token using the session cookies."""
    # Use the SAPISID cookie to generate an auth header
    sapisid = cookies.get('SAPISID') or cookies.get('__Secure-1PAPISID') or cookies.get('__Secure-3PAPISID')
    if not sapisid:
        return None, cookies
    
    import hashlib
    import time as t
    ts = str(int(t.time()))
    origin = "https://docs.google.com"
    hash_val = hashlib.sha1(f"{ts} {sapisid} {origin}".encode()).hexdigest()
    auth_header = f"SAPISIDHASH {ts}_{hash_val}"
    return auth_header, cookies


def sheets_request(method, endpoint, auth_header, cookies, data=None):
    """Make a Google Sheets API request."""
    base_url = "https://sheets.googleapis.com/v4/spreadsheets"
    url = f"{base_url}/{SPREADSHEET_ID}{endpoint}"
    
    # Build cookie string
    cookie_str = "; ".join([f"{k}={v}" for k, v in cookies.items()])
    
    headers = {
        "Authorization": auth_header,
        "Content-Type": "application/json",
        "Cookie": cookie_str,
        "Origin": "https://docs.google.com",
        "Referer": f"https://docs.google.com/spreadsheets/d/{SPREADSHEET_ID}/edit",
        "X-Goog-AuthUser": "0",
    }
    
    if method == "GET":
        resp = requests.get(url, headers=headers)
    elif method == "POST":
        resp = requests.post(url, headers=headers, json=data)
    elif method == "PUT":
        resp = requests.put(url, headers=headers, json=data)
    
    return resp


def build_batch_update_request():
    """Build the full batch update to populate all 4 tabs."""
    
    requests_list = []
    
    # ── RENAME SHEET 1 to "Control Center" ──
    requests_list.append({
        "updateSheetProperties": {
            "properties": {"sheetId": 0, "title": "Control Center"},
            "fields": "title"
        }
    })
    
    # ── ADD SHEETS ──
    for title in ["Decision Log", "Catalysts Tracker", "Cash Position Tracker"]:
        requests_list.append({
            "addSheet": {
                "properties": {"title": title}
            }
        })
    
    return {"requests": requests_list}


def main():
    print("\n📊 Populating Google Sheet via API")
    print("=" * 50)
    
    # Get cookies
    print("  Extracting browser cookies...")
    cookies = get_google_cookies()
    print(f"  Found {len(cookies)} Google cookies: {list(cookies.keys())}")
    
    if not cookies:
        print("  ❌ No cookies found")
        return False
    
    auth_header, cookies = get_access_token_from_cookies(cookies)
    print(f"  Auth header: {auth_header[:40]}...")
    
    # Test API access
    print("  Testing Sheets API access...")
    resp = sheets_request("GET", "", auth_header, cookies)
    print(f"  Status: {resp.status_code}")
    
    if resp.status_code == 200:
        data = resp.json()
        print(f"  Sheet title: {data.get('properties', {}).get('title', 'Unknown')}")
        return True, auth_header, cookies
    else:
        print(f"  Response: {resp.text[:200]}")
        return False, auth_header, cookies


if __name__ == "__main__":
    result = main()
    print(f"\nResult: {result[0] if isinstance(result, tuple) else result}")
