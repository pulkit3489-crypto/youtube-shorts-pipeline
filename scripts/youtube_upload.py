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


def sanitize_tags(raw_tags: list[str], max_total_chars: int = 480) -> list[str]:
    """Deduplicate tags and keep total character length safely under YouTube's 500-char limit."""
    out: list[str] = []
    seen: set[str] = set()
    used = 0
    for t in raw_tags or []:
        clean = str(t).strip().lstrip("#")[:30]
        key = clean.lower()
        if not clean or key in seen:
            continue
        cost = len(clean) + (1 if out else 0)
        if used + cost > max_total_chars:
            break
        seen.add(key)
        out.append(clean)
        used += cost
    return out or ["Shorts", "Animation", "Science"]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True, help="Path to 1080x1920 MP4")
    ap.add_argument("--episode-json", required=True, help="Path to episode.json metadata")
    ap.add_argument("--srt", help="Optional .srt closed-caption file")
    ap.add_argument("--thumbnail", help="Optional JPEG/PNG cover thumbnail path (1280x720, <2 MB)")
    ap.add_argument("--privacy", default="private", choices=["private", "unlisted", "public"])
    ap.add_argument("--made-for-kids", action="store_true", default=False)
    ap.add_argument("--contains-synthetic-media", action="store_true", default=True)
    ap.add_argument("--publish-jitter-min-min", type=int, default=0,
                    help="Min random offset in minutes before public release (YouTube schedules the upload privately)")
    ap.add_argument("--publish-jitter-max-min", type=int, default=0,
                    help="Max random offset in minutes before public release (0 disables scheduling)")
    ap.add_argument("--comment-delay-min-sec", type=int, default=0,
                    help="Min random delay in seconds before posting first_comment")
    ap.add_argument("--comment-delay-max-sec", type=int, default=0,
                    help="Max random delay in seconds before posting first_comment")
    ap.add_argument("--skip-comment", action="store_true", default=False,
                    help="Skip posting top-level comment automatically")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--visual-approved", action="store_true",
                    help="Required for any public upload; set only after reviewing the exact rendered artifact.")
    args = ap.parse_args()

    meta = json.loads(Path(args.episode_json).read_text(encoding="utf-8"))
    title = str(meta["title"]).strip()[:100]
    description = str(meta.get("description", "")).strip()
    if "#Shorts" not in description and "#shorts" not in description:
        description = (description + "\n\n#Shorts").strip()
    # Keep description safely inside YouTube's 5,000-byte API limit.
    while len(description.encode("utf-8")) > 4950:
        description = description[:-100].rstrip()
    tags = sanitize_tags(meta.get("tags", ["Shorts", "Animation", "Science"]))
    first_comment = "" if args.skip_comment else str(meta.get("first_comment", "")).strip()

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
    # A video with publishAt remains private until that timestamp. Do not try
    # to post its first comment while comments are disabled on private videos.
    if first_comment and publish_at:
        publish_dt_for_comment = dt.datetime.fromisoformat(publish_at.replace("Z", "+00:00"))
        seconds_until_public = max(0, int((publish_dt_for_comment - dt.datetime.now(dt.timezone.utc)).total_seconds()))
        comment_delay_sec += seconds_until_public

    if args.dry_run:
        print(json.dumps({
            "dry_run": True,
            "video": args.video,
            "title": title,
            "tags_count": len(tags),
            "privacy": effective_privacy,
            "publish_at": publish_at,
            "contains_synthetic_media": bool(args.contains_synthetic_media),
            "default_language": "en",
            "srt": args.srt,
            "first_comment": first_comment,
            "comment_delay_sec": comment_delay_sec,
            "estimated_quota_units": 1600 + (400 if args.srt else 0) + (50 if first_comment else 0),
        }, indent=2))
        return 0

    if args.privacy == "public" and not args.visual_approved:
        raise RuntimeError("Refusing public upload: this exact render has not passed human visual review. Use --visual-approved only after watching the artifact.")

    video_path = Path(args.video)
    if not video_path.exists() or video_path.stat().st_size < 102400:
        raise RuntimeError(f"Refusing upload: video file missing or too small ({args.video}).")

    from googleapiclient.errors import HttpError
    from googleapiclient.http import MediaFileUpload

    yt = get_youtube_service()

    status_body = {
        "privacyStatus": effective_privacy,
        "selfDeclaredMadeForKids": bool(args.made_for_kids),
        "containsSyntheticMedia": bool(args.contains_synthetic_media),
        "embeddable": True,
        "publicStatsViewable": True,
    }
    if publish_at:
        status_body["publishAt"] = publish_at

    body = {
        "snippet": {
            "title": title,
            "description": description,
            "tags": tags,
            "categoryId": "27",  # Education
            "defaultLanguage": "en",
            "defaultAudioLanguage": "en",
        },
        "status": status_body,
    }
    media = MediaFileUpload(str(video_path), mimetype="video/mp4", chunksize=8 * 1024 * 1024, resumable=True)
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    resp = None
    retries = 0
    max_retries = 5
    while resp is None:
        try:
            _, resp = req.next_chunk()
            retries = 0
        except HttpError as exc:
            status_code = getattr(exc.resp, "status", 0)
            if status_code in (500, 502, 503, 504) and retries < max_retries:
                retries += 1
                wait = min(60, (2 ** retries) + random.uniform(0.5, 2.0))
                print(f"WARN: Transient HTTP {status_code} during upload; retry {retries}/{max_retries} in {wait:.1f}s...")
                time.sleep(wait)
            else:
                raise
        except OSError as exc:
            if retries < max_retries:
                retries += 1
                wait = min(60, (2 ** retries) + random.uniform(0.5, 2.0))
                print(f"WARN: Network error ({type(exc).__name__}) during upload; retry {retries}/{max_retries} in {wait:.1f}s...")
                time.sleep(wait)
            else:
                raise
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
        for cap_attempt in range(1, 4):
            try:
                cap_media = MediaFileUpload(args.srt, mimetype="application/x-subrip")
                yt.captions().insert(part="snippet", body=cap_body, media_body=cap_media).execute()
                print(f"Uploaded captions: {args.srt}")
                break
            except Exception as exc:
                if cap_attempt == 3:
                    print(f"WARN: Could not upload captions after 3 attempts ({type(exc).__name__}: {exc}). Video is already uploaded.")
                else:
                    wait = 2.0 * cap_attempt
                    print(f"WARN: Caption upload attempt {cap_attempt}/3 failed ({type(exc).__name__}); retrying in {wait:.0f}s...")
                    time.sleep(wait)

    if args.thumbnail and Path(args.thumbnail).exists():
        thumb_path = Path(args.thumbnail)
        mime = "image/png" if thumb_path.suffix.lower() == ".png" else "image/jpeg"
        try:
            yt.thumbnails().set(
                videoId=video_id,
                media_body=MediaFileUpload(str(thumb_path), mimetype=mime),
            ).execute()
            print(f"Uploaded thumbnail: {thumb_path}")
        except Exception as exc:
            print(f"WARN: Could not upload thumbnail ({type(exc).__name__}: {exc}). Video is already uploaded.")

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
