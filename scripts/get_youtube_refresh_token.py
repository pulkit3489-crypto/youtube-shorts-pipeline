#!/usr/bin/env python3
"""
One-time helper to run locally on a desktop/laptop with a browser to obtain
a YouTube OAuth 2.0 refresh token for YOUTUBE_REFRESH_TOKEN.

Prerequisites:
  pip install google-auth-oauthlib
  Download OAuth 2.0 Desktop Client JSON from Google Cloud Console -> client_secret.json
"""
import argparse
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.force-ssl",
]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--client-secret", default="client_secret.json")
    args = ap.parse_args()

    flow = InstalledAppFlow.from_client_secrets_file(args.client_secret, SCOPES)
    creds = flow.run_local_server(port=0, access_type="offline", prompt="consent")
    print("\nSave these in GitHub Secrets or GCP Secret Manager (NEVER commit them):")
    print("YOUTUBE_CLIENT_ID    =", creds.client_id)
    print("YOUTUBE_CLIENT_SECRET=", creds.client_secret)
    print("YOUTUBE_REFRESH_TOKEN=", creds.refresh_token)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
