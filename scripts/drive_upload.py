"""Upload a local MP4 to an app-owned private Drive folder.

This uses the narrow drive.file scope. Run oauth_local.py first.
The returned Drive file ID is used by the manual YouTube workflow.
"""
import argparse
import json
from pathlib import Path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

SCOPES = [
    "https://www.googleapis.com/auth/drive.file",
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.readonly",
]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--video", required=True, help="Local MP4 path")
    parser.add_argument("--token-file", default="token.json")
    args = parser.parse_args()

    video = Path(args.video)
    if not video.is_file() or video.suffix.lower() != ".mp4":
        raise SystemExit("--video must be an existing .mp4 file")

    creds = Credentials.from_authorized_user_file(args.token_file, SCOPES)
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        Path(args.token_file).write_text(creds.to_json(), encoding="utf-8")
    if not creds.valid:
        raise SystemExit("Google credentials invalid; run scripts/oauth_local.py again.")

    drive = build("drive", "v3", credentials=creds, cache_discovery=False)
    folder_q = "name='Shodca Publisher' and mimeType='application/vnd.google-apps.folder' and trashed=false"
    folders = drive.files().list(q=folder_q, spaces="drive", fields="files(id,name)", pageSize=10).execute().get("files", [])
    if folders:
        folder_id = folders[0]["id"]
    else:
        folder = drive.files().create(
            body={"name": "Shodca Publisher", "mimeType": "application/vnd.google-apps.folder"},
            fields="id,name",
        ).execute()
        folder_id = folder["id"]

    media = MediaFileUpload(str(video), mimetype="video/mp4", chunksize=8 * 1024 * 1024, resumable=True)
    created = drive.files().create(
        body={"name": video.name, "mimeType": "video/mp4", "parents": [folder_id]},
        media_body=media,
        fields="id,name,size",
    ).execute()
    print(json.dumps({
        "name": created.get("name"),
        "size_bytes": created.get("size"),
        "drive_file_id": created["id"],
        "folder": "Shodca Publisher (private)",
    }, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
