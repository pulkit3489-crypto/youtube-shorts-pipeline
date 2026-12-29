#!/usr/bin/env python3
"""Create release-relative YouTube Community post drafts for manual scheduling."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ROUTINES = {
    "daily-short": {
        # 09:30 and 19:30 Asia/Kolkata, expressed in UTC for GitHub cron.
        "schedule_utc": ["0 4 * * *", "0 14 * * *"],
        "release_anchor": "YouTube video publishAt, randomized within the upload jitter window",
        "publish_jitter_minutes": [12, 28],
    },
    "weekly-longform": {
        "schedule_utc": ["0 4 * * 2,5"],
        "release_anchor": "The final YouTube video publish time selected by the channel owner",
        "publish_jitter_minutes": None,
    },
}

PHYSICS_POLL_OPTIONS = [
    "The opening problem",
    "The stress test",
    "Kiggy's unexpected fix",
    "The physics behind it",
]
FICTION_POLL_OPTIONS = [
    "The rule's hidden cost",
    "The escalating trouble",
    "Kiggy's turning point",
    "The final twist",
]


def build_community_schedule(
    episode: dict,
    routine: str,
    publish_jitter_min: int = 12,
    publish_jitter_max: int = 28,
) -> dict:
    if routine not in ROUTINES:
        raise ValueError(f"Unknown routine {routine!r}; choose one of {', '.join(ROUTINES)}.")
    if publish_jitter_min < 0 or publish_jitter_max < publish_jitter_min:
        raise ValueError("Publish jitter must be non-negative and max must be at least min.")
    title = str(episode.get("title") or "").strip()
    if not title:
        raise ValueError("Episode metadata must include a non-empty title.")

    is_fiction = str(episode.get("track") or "").lower() == "weird_rules"
    options = FICTION_POLL_OPTIONS if is_fiction else PHYSICS_POLL_OPTIONS
    poll_title = title if len(title) <= 43 else f"{title[:40].rstrip()}..."
    return {
        "routine": {
            "id": routine,
            "schedule_utc": ROUTINES[routine]["schedule_utc"],
            "release_anchor": ROUTINES[routine]["release_anchor"],
            "publish_jitter_minutes": (
                [publish_jitter_min, publish_jitter_max]
                if routine == "daily-short"
                else ROUTINES[routine]["publish_jitter_minutes"]
            ),
        },
        "destination": "YouTube Community",
        "manual_scheduling_required": True,
        "api_note": "YouTube Data API v3 does not support creating or scheduling Community posts.",
        "posts": [
            {
                "type": "update",
                "publish_after_release_minutes": 0,
                "text": (
                    f'New video: "{title}"\n'
                    "Watch here: {VIDEO_URL}\n"
                    "What should Kiggy investigate next?"
                ),
            },
            {
                "type": "poll",
                "publish_after_release_minutes": 1440,
                "question": f'Which part of "{poll_title}" stayed with you?',
                "options": options,
            },
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--episode-json", required=True, help="Generated episode metadata JSON")
    parser.add_argument("--routine", choices=sorted(ROUTINES), required=True)
    parser.add_argument("--publish-jitter-min", type=int, default=12)
    parser.add_argument("--publish-jitter-max", type=int, default=28)
    parser.add_argument("--out", help="Output JSON path (defaults beside episode.json)")
    args = parser.parse_args()

    episode = json.loads(Path(args.episode_json).read_text(encoding="utf-8"))
    schedule = build_community_schedule(
        episode,
        args.routine,
        publish_jitter_min=args.publish_jitter_min,
        publish_jitter_max=args.publish_jitter_max,
    )
    output = Path(args.out) if args.out else Path(args.episode_json).with_name("community_posts.json")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(schedule, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Generated Community post drafts: {output} (manual scheduling required)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
