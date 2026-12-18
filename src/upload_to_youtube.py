#!/usr/bin/env python3
"""Upload the generated vertical video using GitHub Actions secrets."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
PRIVACY_STATUSES = {"private", "unlisted", "public"}


def required_secret(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise RuntimeError(
            f"Missing required GitHub Actions secret {name}. "
            "See the README setup instructions."
        )
    return value


def upload(video_path: Path) -> str:
    client_id = required_secret("YOUTUBE_CLIENT_ID")
    client_secret = required_secret("YOUTUBE_CLIENT_SECRET")
    refresh_token = required_secret("YOUTUBE_REFRESH_TOKEN")
    privacy = os.environ.get("YOUTUBE_PRIVACY_STATUS", "private").strip().lower() or "private"
    if privacy not in PRIVACY_STATUSES:
        raise ValueError(
            "YOUTUBE_PRIVACY_STATUS must be one of: private, unlisted, public."
        )

    credentials = Credentials(
        token=None,
        refresh_token=refresh_token,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=client_id,
        client_secret=client_secret,
        scopes=SCOPES,
    )
    credentials.refresh(Request())
    youtube = build("youtube", "v3", credentials=credentials, cache_discovery=False)

    metadata_path = video_path.with_suffix(".json")
    if not metadata_path.is_file():
        raise FileNotFoundError(f"Video metadata not found: {metadata_path}")
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    title = metadata.get("title")
    if not isinstance(title, str) or not title.strip():
        raise ValueError(f"Video metadata has no valid title: {metadata_path}")
    description = (
        f"दिनांक: {metadata['date']} (भारत समय)\n"
        "हर दिन एक नई हिंदी डायनासोर विज्ञान कहानी। "
        "यह वीडियो शैक्षिक जानकारी और मौलिक चित्रों से बनाया गया है।\n\n"
        "#Shorts #Dinosaur #Science #Hindi"
    )
    request = youtube.videos().insert(
        part="snippet,status",
        body={
            "snippet": {
                "title": title[:100],
                "description": description,
                "tags": ["Shorts", "Dinosaur", "Science", "Hindi", "Paleontology"],
                "categoryId": "27",
                "defaultLanguage": "hi",
                "defaultAudioLanguage": "hi",
            },
            "status": {
                "privacyStatus": privacy,
            },
        },
        media_body=MediaFileUpload(
            str(video_path),
            mimetype="video/mp4",
            chunksize=8 * 1024 * 1024,
            resumable=True,
        ),
    )

    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"Uploaded {int(status.progress() * 100)}%")
    video_id = response.get("id")
    if not video_id:
        raise RuntimeError("YouTube upload completed without returning a video ID.")
    print(f"Uploaded video: https://www.youtube.com/watch?v={video_id} ({privacy})")
    return video_id


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video-dir", type=Path, default=Path("artifacts"))
    args = parser.parse_args()
    videos = sorted(args.video_dir.glob("dinosaur-science-hi-*.mp4"))
    if len(videos) != 1:
        raise RuntimeError(
            f"Expected exactly one generated MP4 in {args.video_dir}; found {len(videos)}."
        )
    upload(videos[0])


if __name__ == "__main__":
    main()
