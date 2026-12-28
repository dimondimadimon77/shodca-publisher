# Shodca Publisher

A code-only starter for uploading videos to the owner's YouTube channel through the **official YouTube Data API v3**. No Upload-Post, vidIQ, Metricool, or other publishing intermediary is used.

**Current scope:** one manually triggered private upload, then YouTube processing verification. No video files, OAuth secrets, refresh tokens, or real queue data belong in this public repository.

## Files

- `scripts/oauth_local.py` — authorize Google locally on Android or desktop and obtain a refresh token.
- `scripts/drive_upload.py` — upload a local MP4 to a private, app-owned Google Drive folder.
- `src/shodca_publisher/manual_upload.py` — download that Drive MP4 and upload it to YouTube as private.
- `.github/workflows/manual-youtube-upload.yml` — manually triggered GitHub Actions workflow.

## Android-only setup (recommended for this project)

You can do the setup entirely on Android using Chrome and Termux.

1. In Chrome, open Google Cloud Console. Create a project and enable **YouTube Data API v3** and **Google Drive API**.
2. Configure the OAuth consent screen and create an OAuth client ID of type **Desktop app**. Download the client JSON. Do not share it.
3. Install Termux from its official F-Droid page or official GitHub releases. Do not use unofficial APK mirrors.
4. In Termux run:

```bash
pkg update && pkg upgrade
pkg install python git
termux-setup-storage
git clone https://github.com/dimondimadimon77/shodca-publisher.git
cd shodca-publisher
pip install -r requirements.txt
```

5. Copy the downloaded OAuth JSON from Android Downloads into this folder. For example, if the file is named `client_secret_123.json`:

```bash
cp ~/storage/downloads/client_secret_123.json ./client_secret.json
python scripts/oauth_local.py --client-secrets client_secret.json
```

6. The script prints a Google authorization URL. Open it in Chrome **on the same Android device**, approve access, and let Chrome return to the local callback. Termux then saves `token.json` and prints the refresh token. Keep both files private.
7. In GitHub open **Settings → Secrets and variables → Actions → New repository secret** and add:

| Secret | Value |
|---|---|
| `GOOGLE_CLIENT_ID` | OAuth client ID from Google Cloud |
| `GOOGLE_CLIENT_SECRET` | OAuth client secret from the downloaded JSON |
| `GOOGLE_REFRESH_TOKEN` | Refresh token printed by the local OAuth script |

Never paste these values into ChatGPT, issues, commits, workflow inputs, or logs.

## Upload the MP4 to private Google Drive

In Termux, use the actual location of your video. Example:

```bash
python scripts/drive_upload.py --video ~/storage/shared/Movies/Shodca_Gulya_v2.mp4
```

The script creates a private folder named **Shodca Publisher**, uploads the MP4, and prints its Drive file ID.

## Run the private YouTube upload test

1. Open this repository's **Actions** tab in Chrome.
2. Select **Manual YouTube upload (private)**.
3. Tap **Run workflow**.
4. Enter the Drive file ID, title, description, and comma-separated tags.
5. Run the workflow.

The video is uploaded with `privacyStatus=private`. It is not scheduled or made public. The workflow polls YouTube for upload and processing status and prints the resulting video URL.

## Important OAuth and YouTube limits

- If the Google OAuth consent screen is in **Testing**, refresh tokens for these scopes may expire after seven days. Long-running automation needs the appropriate Google OAuth publishing/verification setup.
- YouTube API quota and channel daily upload limits are separate. A successful API upload is not a guarantee of unlimited daily uploads.
- Some unverified API projects may be restricted to private uploads until YouTube API compliance audit is completed.
- The manual workflow is intentionally private-only. Do not enable public scheduled publishing until the private test and channel settings are verified.
- TikTok is not integrated in this starter; its API has separate app-review requirements.

## Security

- Public repository contains source code only. MP4s, queue files, OAuth JSON, and tokens are excluded by `.gitignore`.
- GitHub Actions secrets are masked, but never deliberately print them.
- Do not share screenshots containing OAuth client secrets, refresh tokens, or account recovery details.

## Next milestone

After the private manual test succeeds, add the Drive-backed queue and scheduler. Only enable scheduled publishing after the owner has reviewed the test and configured the intended time zone and publication policy.
