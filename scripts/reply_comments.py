#!/usr/bin/env python3
"""
Delayed viewer-comment responder for the YouTube channel ("Looks Stupid. Works.").

Rules enforced:
- NEVER replies immediately: skips comments younger than --min-age-min (default 60 min).
- Skips comments authored by the channel itself and threads already replied to by the channel.
- Caps replies per run (--max-replies, default 10) to protect YouTube Data API quota (50 units/reply).
- Supports --dry-run (works without Google SDK installed).

Required environment variables (for live runs):
  YOUTUBE_CLIENT_ID
  YOUTUBE_CLIENT_SECRET
  YOUTUBE_REFRESH_TOKEN
  GEMINI_API_KEY (optional if --allow-fallback is passed)
"""
import argparse
import datetime as dt
import json
import os
import random
import re
import time
import urllib.request

SCOPES = [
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


def _http_error_info(err) -> tuple[int | None, str]:
    raw_content = getattr(err, "content", b"") or b""
    if isinstance(raw_content, bytes):
        raw_content = raw_content.decode("utf-8", errors="ignore")
    status_raw = getattr(getattr(err, "resp", None), "status", None)
    try:
        status = int(status_raw) if status_raw is not None else None
    except (TypeError, ValueError):
        status = None
    reason = str(getattr(err, "reason", "") or "")
    return status, f"{reason} {raw_content}"


OPENROUTER_DEFAULT_MODELS = (
    "openrouter/free",
    "google/gemma-4-31b-it:free",
    "z-ai/glm-5.3:free",
    "nvidia/nemotron-3-ultra-550b-a55b:free",
    "google/gemma-4-26b-a4b-it:free",
    "nvidia/nemotron-3.5-lightning:free",
)


def _get_openrouter_api_key() -> str:
    return (
        os.environ.get("OPENROUTER_API_KEY", "").strip()
        or os.environ.get("OPENROUTERAPIKEY", "").strip()
    )


def _draft_reply_openrouter(prompt: str) -> str:
    from urllib.error import HTTPError, URLError

    api_key = _get_openrouter_api_key()
    if not api_key:
        return ""
    env_model = os.environ.get("OPENROUTER_MODEL", "").strip()
    candidates = [c for c in (env_model, *OPENROUTER_DEFAULT_MODELS) if c]
    tried: list[str] = []
    for model in candidates:
        if model in tried:
            continue
        tried.append(model)
        payload = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.6,
            "max_tokens": 80,
        }
        req = urllib.request.Request(
            "https://openrouter.ai/api/v1/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://github.com/pulkit3489-crypto/youtube-shorts-pipeline",
                "X-Title": "Wiggy Kiwi Comment Replies",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=45) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            text = str(data["choices"][0]["message"]["content"] or "").strip().strip('"')
            if text:
                return text
        except HTTPError as err:
            print(f"WARN: OpenRouter reply model '{model}' returned HTTP {err.code}; switching model.")
            if err.code in (402, 404, 429, 500, 502, 503, 504):
                continue
            return ""
        except (TimeoutError, URLError, OSError, KeyError, IndexError, ValueError) as err:
            print(f"WARN: OpenRouter reply draft failed ({type(err).__name__}: {err}); switching model.")
    return ""


def draft_reply_gemini(video_title: str, comment_text: str) -> str:
    from urllib.error import HTTPError, URLError

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    preferred = os.environ.get("GEMINI_MODEL", "").strip()
    prompt = (
        "Write one short, friendly, natural YouTube reply (max 20 words, no hashtags, "
        "no emojis overload, no promotional pitch, never claim to be human) to a viewer "
        f"comment on the Short titled '{video_title}'.\n"
        f"Viewer comment: {comment_text}\n"
        "Return plain text only."
    )
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.6, "maxOutputTokens": 80},
    }
    gemini_defaults = (
        "gemini-3.5-flash-lite",
        "gemini-flash-lite-latest",
        "gemini-3.1-flash-lite",
        "gemini-3.1-flash-lite-preview",
        "gemini-flash-latest",
        "gemini-3.8-flash",
        "gemini-3.7-flash",
        "gemini-3.6-flash",
        "gemini-3-flash-preview",
    )
    candidates = []
    for c in (preferred, *gemini_defaults):
        if c and c not in candidates:
            candidates.append(c)
    if api_key:
        try:
            with urllib.request.urlopen(
                f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}", timeout=30
            ) as resp:
                models = json.loads(resp.read().decode("utf-8")).get("models", [])
            found = sorted(
                [
                    m["name"].replace("models/", "")
                    for m in models
                    if "generateContent" in m.get("supportedGenerationMethods", [])
                    and "gemini" in m.get("name", "").lower()
                    and not any(s in m["name"].lower() for s in ("image", "tts", "audio", "embedding", "omni"))
                ],
                reverse=True,
            )
            for name in found:
                if name not in candidates:
                    candidates.append(name)
        except Exception:
            pass
        for model in candidates:
            url = (
                f"https://generativelanguage.googleapis.com/v1beta/models/"
                f"{model}:generateContent?key={api_key}"
            )
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            for attempt in range(2):
                try:
                    with urllib.request.urlopen(req, timeout=45) as resp:
                        data = json.loads(resp.read().decode("utf-8"))
                    return data["candidates"][0]["content"]["parts"][0]["text"].strip().strip('"')
                except HTTPError as err:
                    if err.code in (404, 429):
                        print(f"WARN: Gemini model '{model}' returned HTTP {err.code}; switching model.")
                        break
                    if err.code in (500, 502, 503, 504) and attempt == 0:
                        time.sleep(3)
                        continue
                    print(f"WARN: Gemini model '{model}' returned HTTP {err.code}; switching to backup if configured.")
                    break
                except (TimeoutError, URLError, OSError, KeyError, IndexError, ValueError) as err:
                    if attempt == 0 and isinstance(err, (TimeoutError, URLError, OSError)):
                        time.sleep(3)
                        continue
                    print(f"WARN: Gemini draft failed ({type(err).__name__}: {err}); switching to backup if configured.")
                    break
    return _draft_reply_openrouter(prompt)


def parse_rfc3339(ts: str) -> dt.datetime:
    return dt.datetime.fromisoformat(ts.replace("Z", "+00:00"))


def is_eligible_comment(snippet: dict, my_channel_id: str, min_age_min: int, now_utc: dt.datetime) -> bool:
    author_id = (snippet.get("authorChannelId") or {}).get("value", "")
    if my_channel_id and author_id == my_channel_id:
        return False
    text = (snippet.get("textOriginal") or snippet.get("textDisplay") or "").strip()
    if not text or re.search(r"https?://", text, re.IGNORECASE):
        return False
    published = parse_rfc3339(snippet["publishedAt"])
    age_min = (now_utc - published).total_seconds() / 60.0
    return age_min >= min_age_min


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--videos", type=int, default=5, help="Recent videos to scan")
    ap.add_argument("--min-age-min", type=int, default=60,
                    help="Minimum comment age in minutes before replying (never instant)")
    ap.add_argument("--max-replies", type=int, default=10, help="Max replies per run")
    ap.add_argument("--sleep-min-sec", type=int, default=15, help="Min pause between replies")
    ap.add_argument("--sleep-max-sec", type=int, default=45, help="Max pause between replies")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    if args.dry_run:
        now = dt.datetime.now(dt.timezone.utc)
        sample_old = {
            "authorChannelId": {"value": "viewer-1"},
            "textOriginal": "Whoa I never knew golf dimples reduced drag!",
            "publishedAt": (now - dt.timedelta(minutes=args.min_age_min + 20)).isoformat(),
        }
        sample_new = {
            "authorChannelId": {"value": "viewer-2"},
            "textOriginal": "First!",
            "publishedAt": (now - dt.timedelta(minutes=2)).isoformat(),
        }
        print(json.dumps({
            "dry_run": True,
            "min_age_min": args.min_age_min,
            "max_replies": args.max_replies,
            "sample_old_eligible": is_eligible_comment(sample_old, "owner", args.min_age_min, now),
            "sample_new_eligible": is_eligible_comment(sample_new, "owner", args.min_age_min, now),
            "estimated_max_quota_units": args.max_replies * 50,
        }, indent=2))
        return 0

    if not os.environ.get("GEMINI_API_KEY", "").strip() and not _get_openrouter_api_key():
        print("GEMINI_API_KEY and OPENROUTER_API_KEY missing; skipping automated comment replies.")
        return 0

    from googleapiclient.errors import HttpError

    yt = get_youtube_service()
    ch = yt.channels().list(part="id,contentDetails", mine=True).execute()
    if not ch.get("items"):
        print("No YouTube channel found for these credentials.")
        return 0
    my_channel_id = ch["items"][0]["id"]
    uploads_id = ch["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]

    pl = yt.playlistItems().list(part="snippet", playlistId=uploads_id, maxResults=args.videos).execute()
    now_utc = dt.datetime.now(dt.timezone.utc)
    replied = 0

    quota_hit = False
    for item in pl.get("items", []):
        if replied >= args.max_replies or quota_hit:
            break
        vid = item["snippet"]["resourceId"]["videoId"]
        vtitle = item["snippet"].get("title", "")
        try:
            threads = yt.commentThreads().list(
                part="snippet,replies", videoId=vid, maxResults=20, order="time"
            ).execute()
        except HttpError as err:
            status, detail = _http_error_info(err)
            if status == 403 and ("quotaExceeded" in detail or "dailyLimitExceeded" in detail):
                print("WARN: YouTube API quota reached; stopping run cleanly until reset.")
                quota_hit = True
                break
            if status == 403 and any(k in detail for k in ("commentsDisabled", "forbidden")):
                print(f"Skipping video {vid}: comments disabled or inaccessible (HTTP 403).")
                continue
            if status == 404 and "videoNotFound" in detail:
                print(f"Skipping video {vid}: video not found (HTTP 404).")
                continue
            raise

        for th in threads.get("items", []):
            if replied >= args.max_replies or quota_hit:
                break
            top = th["snippet"]["topLevelComment"]
            top_snip = top["snippet"]
            if not is_eligible_comment(top_snip, my_channel_id, args.min_age_min, now_utc):
                continue
            existing_replies = (th.get("replies") or {}).get("comments") or []
            if any(
                ((r.get("snippet") or {}).get("authorChannelId") or {}).get("value") == my_channel_id
                for r in existing_replies
            ):
                continue

            comment_text = (top_snip.get("textOriginal") or top_snip.get("textDisplay") or "").strip()
            reply_text = draft_reply_gemini(vtitle, comment_text)
            if not reply_text:
                continue

            if replied > 0 and args.sleep_max_sec > 0:
                delay = random.randint(max(0, args.sleep_min_sec), max(args.sleep_min_sec, args.sleep_max_sec))
                time.sleep(delay)

            try:
                yt.comments().insert(
                    part="snippet",
                    body={"snippet": {"parentId": top["id"], "textOriginal": reply_text}},
                ).execute()
            except HttpError as err:
                status, detail = _http_error_info(err)
                if status == 403 and ("quotaExceeded" in detail or "dailyLimitExceeded" in detail):
                    print("WARN: YouTube API quota reached while replying; stopping run cleanly.")
                    quota_hit = True
                    break
                if status in (400, 403, 404) and any(
                    k in detail for k in ("commentsDisabled", "commentNotFound", "forbidden", "videoNotFound")
                ):
                    print(f"Skipping reply to {top['id']} on {vid} (HTTP {status}).")
                    continue
                raise
            replied += 1
            print(f"Replied to comment {top['id']} on {vid} ({replied}/{args.max_replies}).")

    print(f"Done. Total delayed replies sent: {replied}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
