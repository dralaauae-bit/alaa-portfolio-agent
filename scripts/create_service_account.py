"""
Google Service Account Creator
Uses Google Cloud API to create a service account programmatically.
Run this once to generate service_account.json
"""

import subprocess
import json
import os
import sys

def create_service_account_via_gcloud():
    """
    Creates a Google Service Account using gcloud CLI.
    Requires: gcloud installed and authenticated.
    """
    project_id = "alaa-portfolio-agent"
    sa_name = "portfolio-agent-sa"
    sa_email = f"{sa_name}@{project_id}.iam.gserviceaccount.com"
    key_file = "/home/ubuntu/portfolio_agent/config/service_account.json"

    print("Creating Google Service Account...")
    print(f"  Project: {project_id}")
    print(f"  SA Email: {sa_email}")

    commands = [
        f"gcloud projects create {project_id} --name='Alaa Portfolio Agent' 2>/dev/null || true",
        f"gcloud config set project {project_id}",
        "gcloud services enable sheets.googleapis.com drive.googleapis.com",
        f"gcloud iam service-accounts create {sa_name} --display-name='Portfolio Agent SA'",
        f"gcloud projects add-iam-policy-binding {project_id} --member='serviceAccount:{sa_email}' --role='roles/editor'",
        f"gcloud iam service-accounts keys create {key_file} --iam-account={sa_email}",
    ]

    for cmd in commands:
        print(f"  Running: {cmd[:60]}...")
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode != 0 and "already exists" not in result.stderr:
            print(f"  Warning: {result.stderr[:100]}")

    if os.path.exists(key_file):
        print(f"\n✅ Service account key saved to: {key_file}")
        return sa_email
    else:
        print("\n❌ Failed to create service account key")
        return None


if __name__ == "__main__":
    create_service_account_via_gcloud()
