#!/usr/bin/env python3
"""
Pick the next queued episode from topics.json, generate the episode script,
directed ElevenLabs voiceover text, structured episode JSON, YouTube metadata,
first comment, and a lightweight Ro-Studio Luau companion script.

Supports Gemini API (GEMINI_API_KEY) out of the box. Zero secrets hardcoded.
"""
import argparse
import datetime as dt
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOPICS_PATH = ROOT / "topics.json"
BRAND_PATH = ROOT / "brand.json"
SKILL_PATH = ROOT / "master-animated-shorts" / "SKILL.md"


THEME_PRESETS = [
    {
        "id": "sunrise_amber",
        "label": "Golden Sunrise",
        "bgHex": "#1C1410",
        "accent": "#FFB347",
        "captionStroke": "#1A0F0A",
        "day": {"sun": "#FFD7A0", "hemiTop": "#F0A87B", "hemiBot": "#5E3C54", "zen": "#3D5B9E", "hor": "#F7C59F", "fog": "#E8BFA2"},
        "tunnel": {"zen": "#1B1530", "hor": "#3E2640", "fog": "#261B36", "amb": "#FF9E7A"},
        "shop": {"zen": "#221614", "hor": "#4A2A1E", "fog": "#2A1B16", "amb": "#FFC078"},
    },
    {
        "id": "coastal_teal",
        "label": "Coastal Teal",
        "bgHex": "#0E1D21",
        "accent": "#4AE3D8",
        "captionStroke": "#07181B",
        "day": {"sun": "#FFF4D9", "hemiTop": "#5FC4D8", "hemiBot": "#2C596B", "zen": "#136880", "hor": "#B7E7E6", "fog": "#A6D9DC"},
        "tunnel": {"zen": "#0C2229", "hor": "#1B4450", "fog": "#14313B", "amb": "#64E8DC"},
        "shop": {"zen": "#102126", "hor": "#26424A", "fog": "#172E36", "amb": "#7CE0D3"},
    },
    {
        "id": "arctic_cyan",
        "label": "Arctic Daylight",
        "bgHex": "#0F1726",
        "accent": "#6AD7FF",
        "captionStroke": "#0A1424",
        "day": {"sun": "#F2F8FF", "hemiTop": "#8CB8FF", "hemiBot": "#415A8A", "zen": "#1E51A4", "hor": "#DCEEFF", "fog": "#C9E0F7"},
        "tunnel": {"zen": "#0F1936", "hor": "#1E3563", "fog": "#16264A", "amb": "#7AD1FF"},
        "shop": {"zen": "#141D30", "hor": "#2B3C5E", "fog": "#1C2942", "amb": "#9EDBFF"},
    },
    {
        "id": "workshop_copper",
        "label": "Copper Workshop",
        "bgHex": "#1F130D",
        "accent": "#FF8C52",
        "captionStroke": "#1A0D07",
        "day": {"sun": "#FFE3BE", "hemiTop": "#C7967A", "hemiBot": "#54372D", "zen": "#4F5A82", "hor": "#EBD0B9", "fog": "#D6B7A0"},
        "tunnel": {"zen": "#21161C", "hor": "#472C26", "fog": "#2B1C1B", "amb": "#FFA46B"},
        "shop": {"zen": "#24140D", "hor": "#542C1B", "fog": "#301A12", "amb": "#FFB573"},
    },
    {
        "id": "blueprint_indigo",
        "label": "Blueprint Indigo",
        "bgHex": "#10122A",
        "accent": "#8F9BFF",
        "captionStroke": "#0A0C1F",
        "day": {"sun": "#EEF0FF", "hemiTop": "#7D87F0", "hemiBot": "#3A3170", "zen": "#273399", "hor": "#CCD4FF", "fog": "#B4BEF0"},
        "tunnel": {"zen": "#111233", "hor": "#262863", "fog": "#1A1B47", "amb": "#9EA6FF"},
        "shop": {"zen": "#161638", "hor": "#312E6B", "fog": "#201F4C", "amb": "#B7A6FF"},
    },
    {
        "id": "terracotta_dusk",
        "label": "Terracotta Dusk",
        "bgHex": "#211116",
        "accent": "#FF9770",
        "captionStroke": "#1A0B10",
        "day": {"sun": "#FFD6B0", "hemiTop": "#D4889E", "hemiBot": "#5C2F40", "zen": "#573B7A", "hor": "#F5B89E", "fog": "#DF9FA0"},
        "tunnel": {"zen": "#241226", "hor": "#4D233D", "fog": "#33182B", "amb": "#FF9A8B"},
        "shop": {"zen": "#26131A", "hor": "#542834", "fog": "#361A24", "amb": "#FFB08F"},
    },
    {
        "id": "midnight_emerald",
        "label": "Midnight Emerald",
        "bgHex": "#0C1B15",
        "accent": "#6BF2A6",
        "captionStroke": "#07140F",
        "day": {"sun": "#F2FFE8", "hemiTop": "#6EC79E", "hemiBot": "#264F3E", "zen": "#1E6659", "hor": "#C8EBD9", "fog": "#B0DEC7"},
        "tunnel": {"zen": "#0C1F1A", "hor": "#1B4237", "fog": "#132E27", "amb": "#6BF2A6"},
        "shop": {"zen": "#10211A", "hor": "#234738", "fog": "#183026", "amb": "#8DF5BC"},
    },
]


def select_daily_topic(topics: list[dict], now_utc: dt.datetime | None = None) -> tuple[dict, int]:
    """Rotate deterministically across queued topics so every day (and AM/PM slot) gets a distinct script."""
    queued = [t for t in topics if t.get("status") == "queued"] or topics
    now = now_utc or dt.datetime.now(dt.timezone.utc)
    day_of_year = now.timetuple().tm_yday
    slot = (now.year * 1000 + day_of_year) * 2 + (1 if now.hour >= 12 else 0)
    return queued[slot % len(queued)], slot


def select_daily_theme(slot: int | None = None, now_utc: dt.datetime | None = None) -> dict:
    """Pick a distinct visual background/lighting theme for each day/slot so videos never share one template."""
    if slot is None:
        now = now_utc or dt.datetime.now(dt.timezone.utc)
        slot = now.timetuple().tm_yday
    return THEME_PRESETS[slot % len(THEME_PRESETS)]


def clean_narration_plain(text: str) -> str:
    """Remove accidental inline timestamps, [emotion] tags, or (visual cues) so Edge TTS speaks only dialogue."""
    if not text:
        return ""
    cleaned = re.sub(r"\[[^\]]*\]", " ", text)
    cleaned = re.sub(r"\((?:\d+:\d+|\s*visual|\s*cut|\s*sfx|\s*camera)[^)]*\)", " ", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\b\d{1,2}:\d{2}\s*[–-]\s*\d{1,2}:\d{2}\b", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def discover_flash_model(api_key: str) -> str | None:
    url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"
    try:
        with urllib.request.urlopen(url, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as exc:
        print(f"WARN: Gemini ListModels failed: {type(exc).__name__}", file=sys.stderr)
        return None
    candidates = []
    for m in data.get("models", []):
        name = m.get("name", "").replace("models/", "")
        methods = m.get("supportedGenerationMethods", [])
        if "generateContent" not in methods or "flash" not in name.lower():
            continue
        if any(skip in name.lower() for skip in ("image", "tts", "audio", "embedding", "lite", "exp", "preview")):
            continue
        candidates.append(name)
    if not candidates:
        candidates = [
            m.get("name", "").replace("models/", "")
            for m in data.get("models", [])
            if "generateContent" in m.get("supportedGenerationMethods", []) and "gemini" in m.get("name", "").lower()
            and not any(skip in m.get("name", "").lower() for skip in ("image", "tts", "audio", "embedding"))
        ]
    # Prefer newest stable flash alias/version first
    candidates.sort(reverse=True)
    return candidates[0] if candidates else None


def _post_gemini(api_key: str, model: str, prompt: str, timeout: int = 120) -> str:
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model}:generateContent?key={api_key}"
    )
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseMimeType": "application/json",
            "temperature": 0.7,
            "maxOutputTokens": 2048,
        },
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return data["candidates"][0]["content"]["parts"][0]["text"]


def call_gemini(prompt: str, model: str = "gemini-2.5-flash") -> str:
    from urllib.error import HTTPError

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("Missing GEMINI_API_KEY environment variable.")
    tried = []
    discovered = discover_flash_model(api_key)
    candidates = [c for c in (discovered, model, "gemini-flash-latest") if c]
    last_err = None
    for candidate in candidates:
        if candidate in tried:
            continue
        tried.append(candidate)
        try:
            print(f"Trying Gemini model: {candidate}", file=sys.stderr)
            return _post_gemini(api_key, candidate, prompt, timeout=120)
        except HTTPError as err:
            last_err = err
            if err.code != 404:
                raise
            print(f"WARN: Gemini model '{candidate}' returned 404; trying next.", file=sys.stderr)
        except (TimeoutError, OSError) as err:
            last_err = err
            print(f"WARN: Gemini model '{candidate}' timed out ({err}); trying next.", file=sys.stderr)
    raise RuntimeError(f"No working Gemini generateContent model found (tried: {tried}, last_err: {last_err}).")


def build_story_fallback(topic: dict) -> str:
    """Create a multi-beat edu-fun fallback story (never a flat 1-line topic definition)."""
    looks = (topic.get("looks_wrong") or "Everyone thought this move was completely crazy.").rstrip(".")
    mech = (topic.get("hidden_mechanism") or "").rstrip(".")
    title = topic.get("title") or "this wild engineering trick"
    return (
        f"Kiggy walked straight up and bet everything on a move that looked totally broken. "
        f"{looks}. "
        f"The crew laughed and yelled that he was about to wreck the whole job. "
        f"Nobody wanted their name tied to {title}. "
        f"Then Kiggy stopped smiling, tapped the test switch, and waited one quiet beat. "
        f"Here is the real physics nobody saw coming. "
        f"{mech}. "
        f"The doubters went dead silent. "
        f"Kiggy calmly wiped his hands and racked up another trophy on the shelf. "
        f"Looks stupid. Works."
    )


def build_prompt(
    topic: dict,
    brand: dict,
    skill_excerpt: str,
    channel_skill: str = "",
    avoid_topics: list[dict] | None = None,
    theme: dict | None = None,
    mode: str = "short",
) -> str:
    avoid_summary = [
        {"id": t.get("id"), "title": t.get("title"), "story_type": t.get("story_type"), "hook_formula": t.get("hook_formula")}
        for t in (avoid_topics or [])[:14]
        if t.get("id") != topic.get("id")
    ]
    theme_summary = {k: v for k, v in (theme or {}).items() if k in ("id", "label", "accent")}
    if mode == "longform":
        target_spec = "90-110s multi-stage walkthrough (~300-360 spoken words, 3 escalating stages/tests before the final reveal)"
    else:
        target_spec = "55-65s vertical Short (~180-215 spoken words, calibrated to Edge TTS en-US-AndrewNeural --rate=+18%)"
    return f"""You are the Lead Scriptwriter for an automated 100-episode viral edu-fun vertical animation pipeline (9:16, 1080x1920, 30 fps)
for {brand.get('channel', {}).get('name', 'Wiggy Kiwi')} ({brand.get('channel', {}).get('handle', '@wiggykiwi')}) —
series "Looks Stupid. Works." starring the exact same recurring protagonist Kiggy.

EPISODE MODE: {target_spec}

DAILY UNIQUENESS & VISUAL THEME MANDATE (CRITICAL):
- Tell a COMPLETE micro-drama STORY (never just a flat topic summary or textbook fact list).
- Every day MUST be a completely distinct standalone script AND fresh visual theme — never reuse yesterday's setting, rival/authority figure, wager, opening hook phrasing, or background palette.
- Today's assigned visual theme preset: {json.dumps(theme_summary)}
- Do NOT mirror the hooks or setups of these sibling episodes:
{json.dumps(avoid_summary, indent=2)}

HOST / BRAND CONFIG (LOCKED KIGGY LOOK & NPC SEPARATION):
{json.dumps(brand, indent=2)}

SELECTED TOPIC:
{json.dumps(topic, indent=2)}

CHANNEL SCRIPT SKILL:
{channel_skill[:4500]}

CORE ANIMATION SKILL RULES (excerpt):
{skill_excerpt[:3500]}

BEAT & PACING RULES:
- Use short active-voice sentences (6-12 words each), visual beat shifts every 2-3.5s.
- 0:00-0:04 In-Media-Res Absurd Hook (<18 words): shocking counterintuitive act, wager, or disaster. Never start with "Did you know?" or greetings.
- 0:04-0:22 Escalation & Ridicule: skeptical boss, mocking crowd, rival, strict inspector, or threat with clear stakes.
- 0.3-0.6s Silence Beat right before the turn (mark it in shots[] and narration_directed).
- Counterintuitive Mechanism Reveal: accurate, verifiable physics/engineering/biology/rule explained plainly using X-ray, cross-section, or microscopic cues in shots[]. Never invent fake science.
- Vindication & Comedic Payoff: earned win for Kiggy + sharp doubter reaction.
- Last 4s Hard-Stop Closer (<12 words): quotable line, ZERO verbal CTA in narration_plain, hero prop placed on Trophy Shelf beside previous_trophy_prop teasing next_episode_teaser.
- Put the reality-anchor takeaway + punchy binary/personal-choice question inside "first_comment" (posted 3-10 min after upload).

Return STRICT JSON with keys:
- "title": 1-3 punchy intrigue words + 1 trailing emoji, zero spoiler (e.g. "Wooden Speed 🪵")
- "description": 1 short hook line + concise hashtags ending with #Shorts #WiggyKiwi
- "tags": list of 6-10 relevant tags
- "first_comment": reality anchor + punchy binary/personal-choice question linking previous_trophy_prop and teasing next_episode_teaser
- "narration_plain": clean spoken script ONLY (ZERO timestamps, ZERO parenthetical visual cues, ZERO [emotion] tags, ZERO verbal CTA)
- "narration_directed": same script with inline [emotion] and [pause 0.4s] direction for ElevenLabs v3
- "uniqueness_fingerprint": {{"setting": str, "rival_or_authority": str, "wager_or_stakes": str, "hook_formula": str}}
- "shots": array of objects with {{"shot": int, "timestamp": str, "start_word_hint": str, "visual": str, "xray_or_cue": str, "visible_light": str, "camera": str, "kiggy_mood": str, "npc_outfit": str, "in_world_sign": str}}
- "honesty_note": list separating real verifiable facts (with items to confirm) from dramatized Kiggy framing
- "ro_studio_lua_notes": concise scene & camera spec for lightweight Android 16 / Xiaomi preview
"""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode-id", help="Specific topic id from topics.json (default: daily UTC rotation across queued)")
    ap.add_argument("--mode", choices=["short", "longform"], default="short", help="short (55-65s) or longform (90-110s)")
    ap.add_argument("--out-dir", default=str(ROOT / "build" / "current_episode"))
    ap.add_argument("--dry-run", action="store_true", help="Write draft from topics.json without calling LLM API")
    args = ap.parse_args()

    topics = json.loads(TOPICS_PATH.read_text(encoding="utf-8"))
    brand = json.loads(BRAND_PATH.read_text(encoding="utf-8"))
    skill_text = SKILL_PATH.read_text(encoding="utf-8") if SKILL_PATH.exists() else ""
    channel_skill_path = ROOT / "skills" / "wiggy-kiwi-script-skill" / "SKILL.md"
    channel_skill_text = channel_skill_path.read_text(encoding="utf-8") if channel_skill_path.exists() else ""

    slot = None
    if args.episode_id:
        topic = next((t for t in topics if t["id"] == args.episode_id), None)
        idx = next((i for i, t in enumerate(topics) if t["id"] == args.episode_id), 0)
        theme = select_daily_theme(idx)
    else:
        topic, slot = select_daily_topic(topics)
        theme = select_daily_theme(slot)
    if not topic:
        print("No matching topic found in topics.json", file=sys.stderr)
        return 1

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    fallback_fingerprint = {
        "setting": topic.get("id", "unknown"),
        "rival_or_authority": topic.get("story_type", "skeptical crowd"),
        "wager_or_stakes": topic.get("looks_wrong", ""),
        "hook_formula": topic.get("hook_formula", ""),
    }

    if args.dry_run:
        episode = {
            "id": topic["id"],
            "mode": args.mode,
            "rotation_slot": slot,
            "visual_theme": theme,
            "title": topic.get("short_title") or topic["title"],
            "description": f"{topic['looks_wrong']} #Shorts #Animation #Science #WiggyKiwi",
            "tags": ["shorts", "science", "engineering", "animation", "Kiggy", "WiggyKiwi"],
            "first_comment": topic["pinned_comment_draft"],
            "narration_plain": "(Dry-run placeholder — provide GEMINI_API_KEY to generate full story script.)",
            "narration_directed": "[confident storyteller voice, talking fast] (Dry-run placeholder.)",
            "uniqueness_fingerprint": fallback_fingerprint,
            "shots": [],
            "honesty_note": topic.get("facts_to_verify_before_publish", []),
            "topic": topic,
        }
    else:
        model = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
        try:
            raw = call_gemini(
                build_prompt(topic, brand, skill_text, channel_skill_text, avoid_topics=topics, theme=theme, mode=args.mode),
                model=model,
            )
            episode = json.loads(raw)
            episode["id"] = topic["id"]
            episode["mode"] = args.mode
            episode["rotation_slot"] = slot
            episode["visual_theme"] = theme
            episode["topic"] = topic
            episode["narration_plain"] = clean_narration_plain(episode.get("narration_plain", ""))
            episode.setdefault("uniqueness_fingerprint", fallback_fingerprint)
        except Exception as exc:
            print(f"WARN: Gemini generation failed ({type(exc).__name__}: {exc}); using multi-beat story fallback.", file=sys.stderr)
            fallback_story = build_story_fallback(topic)
            episode = {
                "id": topic["id"],
                "mode": args.mode,
                "rotation_slot": slot,
                "visual_theme": theme,
                "title": topic.get("short_title") or topic["title"],
                "description": f"{topic['looks_wrong']} #Shorts #Animation #Science #WiggyKiwi",
                "tags": ["shorts", "science", "engineering", "animation", "Kiggy", "WiggyKiwi"],
                "first_comment": topic["pinned_comment_draft"],
                "narration_plain": clean_narration_plain(fallback_story),
                "narration_directed": fallback_story,
                "uniqueness_fingerprint": fallback_fingerprint,
                "shots": [],
                "honesty_note": topic.get("facts_to_verify_before_publish", []),
                "topic": topic,
            }

    (out_dir / "episode.json").write_text(json.dumps(episode, indent=2), encoding="utf-8")
    (out_dir / "script.md").write_text(
        f"# {episode['title']}\n\n**Theme:** {theme['label']} (`{theme['id']}`)\n\n"
        f"## Plain Script\n{episode['narration_plain']}\n\n"
        f"## Directed Voiceover\n{episode['narration_directed']}\n\n"
        f"## First Comment\n{episode['first_comment']}\n",
        encoding="utf-8",
    )
    print(f"Prepared episode {episode['id']} (slot={slot}, theme={theme['id']}) -> {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

