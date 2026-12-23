#!/usr/bin/env python3
"""
Pick the next queued episode from topics.json, generate the episode script,
directed ElevenLabs voiceover text, structured episode JSON, YouTube metadata,
first comment, and a lightweight Ro-Studio Luau companion script.

Supports Gemini API (GEMINI_API_KEY) out of the box. Zero secrets hardcoded.
"""
import argparse
import json
import os
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOPICS_PATH = ROOT / "topics.json"
BRAND_PATH = ROOT / "brand.json"
SKILL_PATH = ROOT / "master-animated-shorts" / "SKILL.md"


def call_gemini(prompt: str, model: str = "gemini-2.5-flash") -> str:
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("Missing GEMINI_API_KEY environment variable.")
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model}:generateContent?key={api_key}"
    )
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json", "temperature": 0.7},
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=90) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return data["candidates"][0]["content"]["parts"][0]["text"]


def build_prompt(topic: dict, brand: dict, skill_excerpt: str, channel_skill: str = "") -> str:
    return f"""You are writing the next vertical animated YouTube Short (1080x1920, 30 fps)
for {brand.get('channel', {}).get('name', 'Wiggy Kiwi')} ({brand.get('channel', {}).get('handle', '@wiggykiwi')}) —
series "Looks Stupid. Works." starring recurring host Pip, combining engineering reveals with high-retention mystery pacing.

HOST / BRAND CONFIG:
{json.dumps(brand, indent=2)}

SELECTED TOPIC:
{json.dumps(topic, indent=2)}

CHANNEL SCRIPT SKILL:
{channel_skill[:3500]}

CORE ANIMATION SKILL RULES (excerpt):
{skill_excerpt[:4500]}

Return STRICT JSON with keys:
- "title": 1-3 punchy intrigue words + 1 trailing emoji, zero spoiler (e.g. "Dented Ball ⛳")
- "description": 1 short hook line + concise hashtags ending with #Shorts #WiggyKiwi
- "tags": list of 6-10 relevant tags
- "first_comment": engaging top-level comment linking back to previous_trophy_prop and teasing next_episode_teaser
- "narration_plain": clean 45-60s script (approx 160-200 words, short sentences, Frame 1 hook under 18 words, silence beat before reveal, no "did you know", no CTA, closer under 12 words)
- "narration_directed": same script with inline [emotion] tags for ElevenLabs v3
- "shots": array of objects with {{"shot": int, "start_word_hint": str, "visual": str, "visible_light": str, "camera": str, "pip_mood": str, "in_world_sign": str}}
- "honesty_note": list of facts that must be verified and what is dramatized
- "ro_studio_lua_notes": concise scene & camera spec for lightweight Android 16 / Xiaomi preview
"""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode-id", help="Specific topic id from topics.json (default: first queued)")
    ap.add_argument("--out-dir", default=str(ROOT / "build" / "current_episode"))
    ap.add_argument("--dry-run", action="store_true", help="Write draft from topics.json without calling LLM API")
    args = ap.parse_args()

    topics = json.loads(TOPICS_PATH.read_text(encoding="utf-8"))
    brand = json.loads(BRAND_PATH.read_text(encoding="utf-8"))
    skill_text = SKILL_PATH.read_text(encoding="utf-8") if SKILL_PATH.exists() else ""
    channel_skill_path = ROOT / "skills" / "wiggy-kiwi-script-skill" / "SKILL.md"
    channel_skill_text = channel_skill_path.read_text(encoding="utf-8") if channel_skill_path.exists() else ""

    if args.episode_id:
        topic = next((t for t in topics if t["id"] == args.episode_id), None)
    else:
        topic = next((t for t in topics if t.get("status") == "queued"), topics[0])
    if not topic:
        print("No matching topic found in topics.json", file=sys.stderr)
        return 1

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    if args.dry_run:
        episode = {
            "id": topic["id"],
            "title": topic.get("short_title") or topic["title"],
            "description": f"{topic['looks_wrong']} #Shorts #Animation #Science #WiggyKiwi",
            "tags": ["shorts", "science", "engineering", "animation", "Pip", "WiggyKiwi"],
            "first_comment": topic["pinned_comment_draft"],
            "narration_plain": "(Dry-run placeholder — provide GEMINI_API_KEY to generate full 60s script.)",
            "narration_directed": "[confident storyteller voice, talking fast] (Dry-run placeholder.)",
            "shots": [],
            "honesty_note": topic.get("facts_to_verify_before_publish", []),
            "topic": topic,
        }
    else:
        model = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
        raw = call_gemini(build_prompt(topic, brand, skill_text, channel_skill_text), model=model)
        episode = json.loads(raw)
        episode["id"] = topic["id"]
        episode["topic"] = topic

    (out_dir / "episode.json").write_text(json.dumps(episode, indent=2), encoding="utf-8")
    (out_dir / "script.md").write_text(
        f"# {episode['title']}\n\n## Plain Script\n{episode['narration_plain']}\n\n"
        f"## Directed Voiceover\n{episode['narration_directed']}\n\n"
        f"## First Comment\n{episode['first_comment']}\n",
        encoding="utf-8",
    )
    print(f"Prepared episode {episode['id']} -> {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
