"""Run locally to authorize the app and obtain a refresh token.

Never commit client_secret.json or token.json. Copy the refresh token directly
into the GitHub Actions secret GOOGLE_REFRESH_TOKEN.
"""
import argparse
from pathlib import Path
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = [
    "https://www.googleapis.com/auth/drive.file",
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.readonly",
]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--client-secrets", default="client_secret.json")
    parser.add_argument("--token-file", default="token.json")
    args = parser.parse_args()

    flow = InstalledAppFlow.from_client_secrets_file(args.client_secrets, SCOPES)
    creds = flow.run_local_server(
        host="localhost",
        port=0,
        access_type="offline",
        prompt="consent",
        success_message="Google authorization complete. You can close this tab.",
    )
    if not creds.refresh_token:
        raise SystemExit(
            "No refresh token returned. Revoke this app's access in your Google Account "
            "and repeat authorization with prompt=consent."
        )
    Path(args.token_file).write_text(creds.to_json(), encoding="utf-8")
    print("Saved local token file:", args.token_file)
    print("Add the following value to GitHub Actions secret GOOGLE_REFRESH_TOKEN.")
    print("Do not paste it into chat or commit it:")
    print(creds.refresh_token)

if __name__ == "__main__":
    main()
