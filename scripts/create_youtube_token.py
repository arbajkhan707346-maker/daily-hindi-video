#!/usr/bin/env python3
"""Obtain an OAuth refresh token for the YouTube upload workflow."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--credentials",
        type=Path,
        default=Path("credentials.json"),
        help="Google OAuth Desktop app JSON file (default: credentials.json)",
    )
    args = parser.parse_args()
    credentials_file = args.credentials
    if not credentials_file.is_file():
        raise FileNotFoundError(
            "Download your Google OAuth Desktop app JSON as credentials.json "
            "into the repository root (do not commit it)."
        )

    flow = InstalledAppFlow.from_client_secrets_file(str(credentials_file), SCOPES)
    credentials = flow.run_local_server(port=0, access_type="offline", prompt="consent")
    if not credentials.refresh_token:
        raise RuntimeError(
            "Google did not return a refresh token. Revoke this app's access in your "
            "Google Account, then run this script again."
        )

    output = {
        "client_id": credentials.client_id,
        "client_secret": credentials.client_secret,
        "refresh_token": credentials.refresh_token,
    }
    Path("token.json").write_text(json.dumps(output, indent=2), encoding="utf-8")
    print("Saved OAuth values to token.json; do not commit or share this file.")
    print("Copy its three values into GitHub Actions secrets.")


if __name__ == "__main__":
    main()
