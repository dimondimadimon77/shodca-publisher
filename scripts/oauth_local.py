"""Android/desktop local OAuth bootstrap.

Run this on the same device as the browser. The browser redirects to a local
loopback server; no client secret or refresh token should be shared in chat.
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
    print(
        "When the authorization URL appears, open it in Chrome on THIS Android device. "
        "After consent, Chrome should return to the local callback."
    )
    creds = flow.run_local_server(
        host="localhost",
        port=0,
        open_browser=False,
        access_type="offline",
        prompt="consent",
        authorization_prompt_message="\nOpen this URL in Chrome on this device:\n{url}\n",
        success_message="Google authorization complete. You can close this browser tab.",
    )
    if not creds.refresh_token:
        raise SystemExit(
            "No refresh token returned. Revoke this app's access in your Google Account "
            "and repeat authorization with prompt=consent."
        )
    Path(args.token_file).write_text(creds.to_json(), encoding="utf-8")
    print("\nSaved local token file:", args.token_file)
    print("Add the refresh token directly to GitHub Actions secret GOOGLE_REFRESH_TOKEN.")
    print("Do not paste it into chat or commit it.")
    print("\nRefresh token (copy locally into GitHub Secrets):\n")
    print(creds.refresh_token)

if __name__ == "__main__":
    main()
