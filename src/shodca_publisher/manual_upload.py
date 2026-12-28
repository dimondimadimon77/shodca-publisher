"""Download one app-owned Drive MP4 and upload it privately to YouTube."""
import argparse
import logging
import os
import tempfile
import time
from pathlib import Path

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload, MediaIoBaseDownload

SCOPES = [
    "https://www.googleapis.com/auth/drive.file",
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.readonly",
]
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
log = logging.getLogger("shodca-publisher")

def credentials_from_env():
    required = ["GOOGLE_CLIENT_ID", "GOOGLE_CLIENT_SECRET", "GOOGLE_REFRESH_TOKEN"]
    missing = [key for key in required if not os.getenv(key)]
    if missing:
        raise RuntimeError("Missing GitHub Actions secrets: " + ", ".join(missing))
    return Credentials(
        token=None,
        refresh_token=os.environ["GOOGLE_REFRESH_TOKEN"],
        token_uri="https://oauth2.googleapis.com/token",
        client_id=os.environ["GOOGLE_CLIENT_ID"],
        client_secret=os.environ["GOOGLE_CLIENT_SECRET"],
        scopes=SCOPES,
    )

def download_from_drive(drive, file_id, target):
    request = drive.files().get_media(fileId=file_id)
    with open(target, "wb") as stream:
        downloader = MediaIoBaseDownload(stream, request, chunksize=8 * 1024 * 1024)
        done = False
        while not done:
            status, done = downloader.next_chunk()
            if status:
                log.info("Drive download: %d%%", int(status.progress() * 100))

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--drive-file-id", required=True)
    parser.add_argument("--title", required=True)
    parser.add_argument("--description", default="")
    parser.add_argument("--tags", default="")
    args = parser.parse_args()

    title = args.title.strip()
    if not title or len(title) > 100:
        raise SystemExit("Title must be 1–100 characters.")
    if len(args.description) > 5000:
        raise SystemExit("Description exceeds YouTube's 5000-character limit.")

    creds = credentials_from_env()
    drive = build("drive", "v3", credentials=creds, cache_discovery=False)
    youtube = build("youtube", "v3", credentials=creds, cache_discovery=False)

    with tempfile.TemporaryDirectory(prefix="shodca-") as tmp:
        video_path = str(Path(tmp) / "shodca-upload.mp4")
        download_from_drive(drive, args.drive_file_id, video_path)
        if Path(video_path).stat().st_size == 0:
            raise RuntimeError("Downloaded video is empty.")

        tags = [tag.strip() for tag in args.tags.split(",") if tag.strip()]
        body = {
            "snippet": {
                "title": title,
                "description": args.description,
                "tags": tags,
                "categoryId": "22",
            },
            "status": {
                "privacyStatus": "private",
            },
        }
        request = youtube.videos().insert(
            part="snippet,status",
            body=body,
            media_body=MediaFileUpload(
                video_path,
                mimetype="video/mp4",
                chunksize=8 * 1024 * 1024,
                resumable=True,
            ),
        )
        response = None
        while response is None:
            status, response = request.next_chunk()
            if status:
                log.info("YouTube upload: %d%%", int(status.progress() * 100))

    video_id = response.get("id")
    if not video_id:
        raise RuntimeError("YouTube did not return a video ID.")
    log.info("Upload accepted. Video ID: %s", video_id)

    # Poll processing status for up to 10 minutes.
    final_status = None
    for _ in range(20):
        result = youtube.videos().list(
            part="status,processingDetails",
            id=video_id,
        ).execute()
        items = result.get("items", [])
        if items:
            item = items[0]
            upload_status = item.get("status", {}).get("uploadStatus", "unknown")
            processing = item.get("processingDetails", {}).get("processingStatus", "unknown")
            log.info("YouTube status: upload=%s, processing=%s", upload_status, processing)
            final_status = (upload_status, processing)
            if processing in ("succeeded", "failed", "terminated"):
                break
        time.sleep(30)

    print("YOUTUBE_VIDEO_ID=" + video_id)
    print("YOUTUBE_URL=https://www.youtube.com/watch?v=" + video_id)
    if final_status:
        print("UPLOAD_STATUS=" + final_status[0])
        print("PROCESSING_STATUS=" + final_status[1])

if __name__ == "__main__":
    main()
