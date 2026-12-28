# Shodca Publisher

A small, code-only starter for uploading videos to the owner's YouTube channel through the **official YouTube Data API v3**. No Upload-Post, vidIQ, Metricool, or other publishing intermediary is used.

**Current scope:** one manually triggered private upload, then YouTube processing verification. No video files, OAuth secrets, refresh tokens, or real queue data belong in this public repository.

## Files

- `scripts/oauth_local.py` — authorize Google locally and obtain a refresh token.
- `scripts/drive_upload.py` — upload a local MP4 to a private, app-owned Google Drive folder.
- `src/shodca_publisher/manual_upload.py` — download that Drive MP4 and upload it to YouTube as private.
- `.github/workflows/manual-youtube-upload.yml` — manually triggered GitHub Actions workflow.

## 1. Google Cloud setup

1. Create a Google Cloud project.
2. Enable **YouTube Data API v3** and **Google Drive API**.
3. Configure the OAuth consent screen for your Google account.
4. Create an OAuth client ID of type **Desktop app**.
5. Download the client JSON to your own computer as `client_secret.json` in the project folder. Never commit it.

Scopes used:
- `https://www.googleapis.com/auth/drive.file`
- `https://www.googleapis.com/auth/youtube.upload`
- `https://www.googleapis.com/auth/youtube.readonly`

Google may require consent-screen setup and can show an unverified-app warning. If the OAuth app remains in Testing, refresh tokens for these scopes can expire after seven days; check the current Google OAuth publishing requirements before relying on long-running automation.

## 2. Authorize locally

Requires Python 3.11+.

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
python scripts/oauth_local.py --client-secrets client_secret.json
```

This saves `token.json` locally and prints a refresh token. Keep both local files private.

## 3. Add GitHub Actions secrets

In GitHub open **Settings → Secrets and variables → Actions** and add:

| Secret | Value |
|---|---|
| `GOOGLE_CLIENT_ID` | OAuth client ID |
| `GOOGLE_CLIENT_SECRET` | OAuth client secret |
| `GOOGLE_REFRESH_TOKEN` | Refresh token printed by the local OAuth script |

Never paste these values into ChatGPT, issues, commits, workflow inputs, or logs.

## 4. Put the video in private Drive

Run locally after OAuth:

```bash
python scripts/drive_upload.py --video ./Shodca_Gulya_v2.mp4
```

The script creates a private folder named **Shodca Publisher**, uploads the MP4, and prints its Drive file ID. The file is created by this OAuth app, so the narrow `drive.file` scope can access it.

## 5. Run the private upload test

1. Open the repository's **Actions** tab.
2. Select **Manual YouTube upload (private)**.
3. Click **Run workflow**.
4. Enter the Drive file ID, title, description, and comma-separated tags.
5. Run the workflow.

The video is uploaded with `privacyStatus=private`. It is not scheduled or made public. The workflow polls YouTube for upload and processing status and prints the resulting video URL.

## Security and operational notes

- Public repository contains source code only. MP4s, queue files, OAuth JSON, and tokens are excluded.
- GitHub Actions secrets are masked, but never deliberately print them.
- The manual workflow is intentionally private-only.
- Review title, description, tags, audience setting, rights, and AI disclosure before any later public release.
- YouTube channel upload limits and API quota are separate; a successful API upload is not a guarantee of unlimited daily uploads.
- TikTok is not integrated in this starter. Its API has separate app-review and audit requirements.

## Next milestone

After the private manual test succeeds, add the Drive-backed queue and scheduler. Only enable scheduled publishing after the owner has reviewed the test and configured the intended time zone and publication policy.
