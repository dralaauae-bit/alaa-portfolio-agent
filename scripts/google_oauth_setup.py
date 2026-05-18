"""
Google OAuth2 Setup via gcloud CLI device flow
Uses gcloud auth to get credentials for Google Sheets/Drive.
"""

import subprocess
import json
import os
import sys
import time

GCLOUD = "/home/ubuntu/google-cloud-sdk/google-cloud-sdk/bin/gcloud"
TOKEN_FILE = "/home/ubuntu/portfolio_agent/config/google_token.json"
CREDS_FILE = "/home/ubuntu/portfolio_agent/config/google_adc.json"

def setup_gcloud_auth():
    """Use gcloud to authenticate and get application default credentials."""
    print("\n🔐 Setting up Google Authentication via gcloud")
    print("=" * 55)

    # Start device auth flow
    result = subprocess.run(
        [GCLOUD, "auth", "application-default", "login",
         "--scopes=https://www.googleapis.com/auth/spreadsheets,https://www.googleapis.com/auth/drive",
         "--no-browser"],
        capture_output=False,
        text=True,
        timeout=300
    )
    return result.returncode == 0


def get_adc_path():
    """Get the Application Default Credentials path."""
    result = subprocess.run(
        [GCLOUD, "auth", "application-default", "print-access-token"],
        capture_output=True, text=True
    )
    if result.returncode == 0:
        return result.stdout.strip()
    return None


if __name__ == "__main__":
    setup_gcloud_auth()
