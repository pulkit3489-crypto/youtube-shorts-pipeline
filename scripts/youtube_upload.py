#!/usr/bin/env python3
"""
Upload a rendered vertical YouTube Short, attach an SRT closed-caption track,
and post a top-level comment using the YouTube Data API v3.

Quota cost per daily run:
  - videos.insert         : 1,600 units
  - captions.insert       :   400 units
  - commentThreads.insert :    50 units
  - Total                 : 2,050 / 10,000 default daily quota

Required environment variables (never hardcode secrets!):
  YOUTUBE_CLIENT_ID
  YOUTUBE_CLIENT_SECRET
  YOUTUBE_REFRESH_TOKEN

Note:
  - OAuth scopes required: youtube.upload + youtube.force-ssl
  - Unverified OAuth apps may have uploads locked to 'private' by YouTube.
  - Pinning comments is NOT supported by the YouTube Data API v3 (pin manually in Studio).
"""
import argparse
import datetime as dt
import json
import os
import random
import sys
import time
from pathlib import Path

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.force-ssl",
]


def get_youtube_service():
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build

    cid = os.environ.get("YOUTUBE_CLIENT_ID", "").strip()
    csec = os.environ.get("YOUTUBE_CLIENT_SECRET", "").strip()
    rtok = os.environ.get("YOUTUBE_REFRESH_TOKEN", "").strip()
    if not (cid and csec and rtok):
        raise RuntimeError(
            "Missing YOUTUBE_CLIENT_ID, YOUTUBE_CLIENT_SECRET, or YOUTUBE_REFRESH_TOKEN."
        )
    creds = Credentials(
        token=None,
        refresh_token=rtok,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=cid,
        client_secret=csec,
        scopes=SCOPES,
    )
    creds.refresh(Request())
    return build("youtube", "v3", credentials=creds)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True, help="Path to 1080x1920 MP4")
    ap.add_argument("--episode-json", required=True, help="Path to episode.json metadata")
    ap.add_argument("--srt", help="Optional .srt closed-caption file")
    ap.add_argument("--privacy", default="private", choices=["private", "unlisted", "public"])
    ap.add_argument("--made-for-kids", action="store_true", default=False)
    ap.add_argument("--contains-synthetic-media", action="store_true", default=True)
    ap.add_argument("--publish-jitter-min-min", type=int, default=0,
                    help="Min random offset in minutes for scheduled publishAt (requires private status)")
    ap.add_argument("--publish-jitter-max-min", type=int, default=0,
                    help="Max random offset in minutes for scheduled publishAt (0 disables publishAt)")
    ap.add_argument("--comment-delay-min-sec", type=int, default=0,
                    help="Min random delay in seconds before posting first_comment")
    ap.add_argument("--comment-delay-max-sec", type=int, default=0,
                    help="Max random delay in seconds before posting first_comment")
    ap.add_argument("--skip-comment", action="store_true", default=False,
                    help="Skip posting top-level comment automatically")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    meta = json.loads(Path(args.episode_json).read_text(encoding="utf-8"))
    title = meta["title"][:100]
    description = meta.get("description", "")
    if "#Shorts" not in description and "#shorts" not in description:
        description = (description + "\n\n#Shorts").strip()
    tags = meta.get("tags", ["Shorts", "Animation", "Science"])
    first_comment = "" if args.skip_comment else meta.get("first_comment", "").strip()

    publish_at = None
    effective_privacy = args.privacy
    jitter_min = max(0, args.publish_jitter_min_min)
    jitter_max = max(jitter_min, args.publish_jitter_max_min)
    # Only attach publishAt when publishing publicly; keep private/unlisted test runs strictly non-public.
    if jitter_max > 0 and args.privacy == "public":
        offset_min = random.randint(jitter_min, jitter_max)
        if offset_min > 0:
            publish_dt = dt.datetime.now(dt.timezone.utc) + dt.timedelta(minutes=offset_min)
            publish_at = publish_dt.replace(microsecond=0).isoformat().replace("+00:00", "Z")
            # YouTube Data API v3 requires privacyStatus='private' when publishAt is set.
            effective_privacy = "private"

    delay_min = max(0, args.comment_delay_min_sec)
    delay_max = max(delay_min, args.comment_delay_max_sec)
    comment_delay_sec = random.randint(delay_min, delay_max) if (first_comment and delay_max > 0) else 0

    if args.dry_run:
        print(json.dumps({
            "dry_run": True,
            "video": args.video,
            "title": title,
            "privacy": effective_privacy,
            "publish_at": publish_at,
            "contains_synthetic_media": bool(args.contains_synthetic_media),
            "srt": args.srt,
            "first_comment": first_comment,
            "comment_delay_sec": comment_delay_sec,
            "estimated_quota_units": 1600 + (400 if args.srt else 0) + (50 if first_comment else 0),
        }, indent=2))
        return 0

    from googleapiclient.http import MediaFileUpload

    yt = get_youtube_service()

    status_body = {
        "privacyStatus": effective_privacy,
        "selfDeclaredMadeForKids": bool(args.made_for_kids),
        "containsSyntheticMedia": bool(args.contains_synthetic_media),
    }
    if publish_at:
        status_body["publishAt"] = publish_at

    body = {
        "snippet": {
            "title": title,
            "description": description,
            "tags": tags,
            "categoryId": "27",  # Education
        },
        "status": status_body,
    }
    media = MediaFileUpload(args.video, mimetype="video/mp4", resumable=True)
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    video_id = resp["id"]
    print(f"Uploaded video: https://youtube.com/shorts/{video_id}")
    if publish_at:
        print(f"Scheduled publishAt: {publish_at} (privacyStatus=private until then)")

    if args.srt and Path(args.srt).exists():
        cap_body = {
            "snippet": {
                "videoId": video_id,
                "language": "en",
                "name": "English",
                "isDraft": False,
            }
        }
        cap_media = MediaFileUpload(args.srt, mimetype="application/x-subrip")
        yt.captions().insert(part="snippet", body=cap_body, media_body=cap_media).execute()
        print(f"Uploaded captions: {args.srt}")

    if first_comment:
        if effective_privacy == "private" and not publish_at:
            print("INFO: Skipping top-level comment on private draft (YouTube disables comments on private videos; post after making public).")
        else:
            if comment_delay_sec > 0:
                print(f"Waiting {comment_delay_sec}s before posting top-level comment...")
                time.sleep(comment_delay_sec)
            cmt_body = {
                "snippet": {
                    "videoId": video_id,
                    "topLevelComment": {"snippet": {"textOriginal": first_comment}},
                }
            }
            try:
                yt.commentThreads().insert(part="snippet", body=cmt_body).execute()
                print("Posted top-level comment (pin manually in YouTube Studio if desired).")
            except Exception as exc:
                print(f"WARN: Could not post top-level comment ({type(exc).__name__}: {exc}). Video & captions are already uploaded.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
