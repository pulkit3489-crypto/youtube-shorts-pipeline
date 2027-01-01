#!/usr/bin/env python3
"""
Pick the next queued episode from topics.json, generate the episode script,
directed ElevenLabs voiceover text, structured episode JSON, YouTube metadata,
first comment, and a lightweight Ro-Studio Luau companion script.

Supports Gemini by default and OpenRouter-only mode via AI_PROVIDER=openrouter. Zero secrets hardcoded.
"""
import argparse
import datetime as dt
import json
import os
import re
import sys
import urllib.request
from urllib.error import HTTPError, URLError
from pathlib import Path
import time

ROOT = Path(__file__).resolve().parent.parent
TOPICS_PATH = ROOT / "topics.json"
WEIRD_RULES_TOPICS_PATH = ROOT / "weird_rules_topics.json"
BRAND_PATH = ROOT / "brand.json"
SKILL_PATH = ROOT / "master-animated-shorts" / "SKILL.md"
TRACK_CHOICES = ("auto", "physics", "weird_rules")
ALLOWED_MUSIC_MOODS = ("curious", "comedy", "emotional", "horror", "thriller", "bittersweet")

WEIRD_RULES_REFERENCE_GUIDELINE = (
    "Use emotionally vivid, high-stakes micro-drama pacing ONLY as a structural reference: "
    "one simple everyday rule creates immediate tension, workarounds escalate with real consequences, "
    "and a memorable twist lands hard (either funny, emotional, bittersweet, eerie/horror, or thriller). "
    "STRICT ANTI-REPETITION: Never copy, remake, or write anything related to reference examples "
    "(no apology-count/sorry-limit plots, no forbidden-word-summons-parent plots, no cloned characters or props). "
    "Every episode must invent a totally fresh premise, tone, setting, cast, and ending."
)


THEME_PRESETS = [
    {
        "id": "sunrise_amber",
        "label": "Golden Sunrise",
        "bgHex": "#1C1410",
        "accent": "#FFB347",
        "captionStroke": "#1A0F0A",
        "surfaces": {"grassTint": "#D9C38F", "pad": "#8C9E54", "tunnelFloor": "#2B1E1A", "tunnelWall": "#3D2922", "bench": "#4A3228", "shopFloor": "#2D1E19", "shopWall": "#432B24"},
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
        "surfaces": {"grassTint": "#A8DCD2", "pad": "#428A84", "tunnelFloor": "#122A30", "tunnelWall": "#1B3B45", "bench": "#234954", "shopFloor": "#14272D", "shopWall": "#1F3B44"},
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
        "surfaces": {"grassTint": "#CFE0EE", "pad": "#5A8BA6", "tunnelFloor": "#162138", "tunnelWall": "#213254", "bench": "#2B4068", "shopFloor": "#162033", "shopWall": "#263654"},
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
        "surfaces": {"grassTint": "#D9B796", "pad": "#8D7D50", "tunnelFloor": "#2B1914", "tunnelWall": "#42271D", "bench": "#543123", "shopFloor": "#2B1811", "shopWall": "#45261A"},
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
        "surfaces": {"grassTint": "#B4C0E8", "pad": "#4E68A6", "tunnelFloor": "#171A40", "tunnelWall": "#23285E", "bench": "#2F3570", "shopFloor": "#191B3A", "shopWall": "#292B5C"},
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
        "surfaces": {"grassTint": "#D9A89C", "pad": "#8C6858", "tunnelFloor": "#2C1622", "tunnelWall": "#452334", "bench": "#562D3F", "shopFloor": "#2A151D", "shopWall": "#44232E"},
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
        "surfaces": {"grassTint": "#9ED4B6", "pad": "#3D7D5C", "tunnelFloor": "#122620", "tunnelWall": "#1B3B31", "bench": "#244A3D", "shopFloor": "#14241E", "shopWall": "#213A30"},
        "day": {"sun": "#F2FFE8", "hemiTop": "#6EC79E", "hemiBot": "#264F3E", "zen": "#1E6659", "hor": "#C8EBD9", "fog": "#B0DEC7"},
        "tunnel": {"zen": "#0C1F1A", "hor": "#1B4237", "fog": "#132E27", "amb": "#6BF2A6"},
        "shop": {"zen": "#10211A", "hor": "#234738", "fog": "#183026", "amb": "#8DF5BC"},
    },
]

ALLOWED_NPC_OUTFITS = ("suit", "tweed", "uniform", "apron", "overalls", "tunic", "waiter", "sport", "lady", "gent", "doctor", "sweeper")
ALLOWED_NPC_HATS = ("top", "bowler", "cap", "fedora", "workcap", "visor", "peaked", "chef", "porkpie", "none")
ALLOWED_NPC_PROPS = ("paper", "planner", "pointer", "mug", "sign", "book", "stick", "none")
FORBIDDEN_KIGGY_HEX = {"#f5d245", "#1e6b38", "#92c96b", "#83be3f"}
RIVAL_NAMES = ["Toby", "Tara", "Tarek", "Tessa", "Trevor", "Marcus", "Derek", "Victor", "Greg", "Hector", "Neil", "Owen", "Pete", "Frank", "Arthur", "Leo", "Sam"]
AUTHORITY_ROLES = [
    ("Mayor", "suit", "top", "#3A3F52", "#262A36", "#9E3A42"),
    ("Chief Inspector", "tweed", "bowler", "#6D5A4B", "#3B312A", "#B8843B"),
    ("Harbor Master", "uniform", "peaked", "#283850", "#1F2633", "#C89D46"),
    ("Director", "suit", "fedora", "#4A2E3B", "#262228", "#D4A359"),
    ("Foreman", "overalls", "workcap", "#4C5866", "#2E3640", "#C97A40"),
    ("Lead Judge", "gent", "top", "#3F3547", "#241E2B", "#C7A652"),
]
TOPIC_CAST_OVERRIDES = {
    "ep02-f1-skid-plank": ("Race Steward", "uniform", "cap", "#7A2828", "#2B2D36", "#E0B64A"),
    "ep03-anchor-chain": ("Harbor Master", "uniform", "peaked", "#243A52", "#1C2430", "#D1A34B"),
    "ep04-round-plane-windows": ("Air Inspector", "suit", "peaked", "#303D54", "#1F2633", "#C79B46"),
    "ep05-skyscraper-pendulum": ("City Mayor", "suit", "top", "#3D354A", "#25212E", "#C9963B"),
    "ep06-tiny-jeans-pocket": ("Factory Boss", "tweed", "bowler", "#6B5240", "#382D24", "#C78D4B"),
    "ep07-rumble-strips": ("Highway Chief", "overalls", "workcap", "#4F5A66", "#2E353D", "#D98A3C"),
    "ep08-lightening-holes": ("Wing Inspector", "tunic", "cap", "#434E5E", "#282E38", "#D1A04D"),
    "ep09-lighthouse-stripes": ("Coast Captain", "uniform", "peaked", "#223952", "#1A222E", "#DF6B52"),
    "ep10-spiral-stairs-clockwise": ("Castle Lord", "gent", "top", "#542B36", "#2B1E22", "#D4AE58"),
    "ep11-ground-pin-longer": ("Safety Chief", "suit", "fedora", "#3E4A5C", "#242A33", "#E0A84A"),
    "ep12-bulbous-bow": ("Fleet Admiral", "uniform", "peaked", "#23344D", "#19212E", "#D6B05A"),
    "ep13-coned-train-wheels": ("Rail Director", "suit", "peaked", "#3B3140", "#221D26", "#CF9C46"),
    "ep14-bridge-gaps": ("City Mayor", "suit", "top", "#393E52", "#242733", "#A63F45"),
    "ep15-crinkle-crankle-wall": ("Estate Boss", "tweed", "bowler", "#665242", "#3A2F26", "#B86E48"),
    "wr01-borrowed-shadows": ("Night Warden", "uniform", "peaked", "#2A2E3F", "#1B1D28", "#C48A5A"),
    "wr02-pause-button-debt": ("Head Judge", "gent", "top", "#4C3748", "#271E26", "#D9A44B"),
    "wr03-rented-laugh": ("Old Baker", "apron", "chef", "#6A5648", "#362D27", "#C89558"),
    "wr04-echo-doorbell": ("Landlord", "tweed", "bowler", "#4A3A3A", "#261E1E", "#B87A4B"),
    "wr05-gravity-tax": ("Town Mayor", "suit", "top", "#3B3E52", "#232533", "#C97A42"),
    "wr06-last-footstep": ("Harbor Master", "uniform", "peaked", "#243A52", "#1C2430", "#D1A34B"),
}
SAFE_HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")


def _safe_hex(val: str, fallback: str) -> str:
    v = (val or "").strip()
    if not SAFE_HEX_RE.match(v) or v.lower() in FORBIDDEN_KIGGY_HEX:
        return fallback
    return v.upper()


def build_default_cast(topic: dict, slot: int = 0) -> list[dict]:
    """Build 3 distinct themed NPCs guaranteed not to collide with Kiggy's hero look."""
    tid = topic.get("id", "")
    auth_role, auth_out, auth_hat, auth_coat, auth_tr, auth_acc = TOPIC_CAST_OVERRIDES.get(
        tid, AUTHORITY_ROLES[slot % len(AUTHORITY_ROLES)]
    )
    rival_name = RIVAL_NAMES[(slot * 3 + len(tid)) % len(RIVAL_NAMES)]
    rival_coats = ["#7A3636", "#4B4468", "#6B563E", "#3E4F6E", "#69384D"]
    crowd_coats = ["#586170", "#7D6A57", "#6B4E57", "#4D5561", "#6D5B47"]
    return [
        {
            "role": "authority",
            "name": auth_role,
            "outfit": auth_out,
            "hat": auth_hat,
            "coat": auth_coat,
            "trousers": auth_tr,
            "accent": auth_acc,
            "glasses": slot % 2 == 0,
            "mustache": True,
            "prop": "planner" if auth_out in ("suit", "tweed", "gent") else "pointer",
        },
        {
            "role": "rival",
            "name": rival_name,
            "outfit": "overalls" if slot % 2 == 0 else "sport",
            "hat": "cap" if slot % 2 == 0 else "porkpie",
            "coat": rival_coats[slot % len(rival_coats)],
            "trousers": "#2B2D36",
            "accent": "#C98D52",
            "glasses": slot % 3 == 0,
            "mustache": False,
            "prop": "paper",
        },
        {
            "role": "crowd",
            "name": "Local Witness",
            "outfit": "apron" if slot % 2 == 0 else "sweeper",
            "hat": "visor" if slot % 3 == 0 else "workcap",
            "coat": crowd_coats[slot % len(crowd_coats)],
            "trousers": "#36363D",
            "accent": "#D6C5B0",
            "glasses": False,
            "mustache": False,
            "prop": "mug",
        },
    ]


def sanitize_npc_cast(raw_cast: object, fallback: list[dict]) -> list[dict]:
    if not isinstance(raw_cast, list) or not raw_cast:
        return fallback
    roles = ["authority", "rival", "crowd"]
    out = []
    for idx, role in enumerate(roles):
        fb = fallback[idx]
        item = raw_cast[idx] if idx < len(raw_cast) and isinstance(raw_cast[idx], dict) else {}
        outfit = str(item.get("outfit") or fb["outfit"]).lower()
        if outfit not in ALLOWED_NPC_OUTFITS:
            outfit = fb["outfit"]
        hat = str(item.get("hat") or fb["hat"]).lower()
        if hat not in ALLOWED_NPC_HATS:
            hat = fb["hat"]
        prop = str(item.get("prop") or fb["prop"]).lower()
        if prop not in ALLOWED_NPC_PROPS:
            prop = fb["prop"]
        out.append({
            "role": role,
            "name": str(item.get("name") or fb["name"])[:24],
            "outfit": outfit,
            "hat": hat,
            "coat": _safe_hex(str(item.get("coat") or ""), fb["coat"]),
            "trousers": _safe_hex(str(item.get("trousers") or ""), fb["trousers"]),
            "accent": _safe_hex(str(item.get("accent") or ""), fb["accent"]),
            "glasses": bool(item.get("glasses", fb["glasses"])),
            "mustache": bool(item.get("mustache", fb["mustache"])),
            "prop": prop,
        })
    return out


def _short_upper(text: str, max_len: int = 15, default: str = "") -> str:
    clean = re.sub(r"[^\w\s&?!\-/:.]", "", (text or default)).strip().upper()
    if len(clean) <= max_len:
        return clean or default
    return clean[:max_len].rsplit(" ", 1)[0] or clean[:max_len]


def build_default_signs(topic: dict, rival_name: str = "RIVAL", track: str = "physics") -> dict:
    title_raw = (topic.get("short_title") or topic.get("title") or "KIGGY TEST")
    title_clean = _short_upper(title_raw, 13, "NEW TEST")
    next_raw = (topic.get("next_episode_teaser") or "next_trick").replace("_", " ")
    tid = topic.get("id", "")
    wr_match = re.match(r"wr(\d+)", tid, re.IGNORECASE)
    ep_match = re.match(r"ep(\d+)", tid, re.IGNORECASE)
    if track == "weird_rules" or wr_match:
        prefix = "WR"
        ep_num = int(wr_match.group(1)) if wr_match else 1
        s4_sub = _short_upper(topic.get("tone") or "WEIRD RULE", 13, "WEIRD RULE")
        s3_sub = "BROKE RULE"
    else:
        prefix = "EP"
        ep_num = int(ep_match.group(1)) if ep_match else 1
        s4_sub = "REAL PHYSICS"
        s3_sub = "FAILS TEST"
    return {
        "show_board": False,  # In-world signage is opt-in; never add a board by default.
        "board_title": f"{rival_name.upper()} VS KIGGY"[:15],
        "board_sub": title_clean,
        "s3_title": f"{rival_name.upper()}'S WAY"[:14],
        "s3_sub": s3_sub,
        "s4_title": "KIGGY'S MOVE" if prefix == "WR" else "KIGGY'S FIX",
        "s4_sub": s4_sub,
        "ep_label": f"{prefix} {ep_num:02d}",
        "ep_sub": title_clean,
        "next_label": f"NEXT: {prefix} {ep_num + 1:02d}",
        "next_sub": _short_upper(next_raw, 13, "NEXT TEST"),
    }


def sanitize_signs(raw_signs: object, fallback: dict) -> dict:
    if not isinstance(raw_signs, dict):
        return fallback
    limits = {
        "board_title": 16,
        "board_sub": 14,
        "s3_title": 14,
        "s3_sub": 14,
        "s4_title": 14,
        "s4_sub": 14,
        "ep_label": 10,
        "ep_sub": 14,
        "next_label": 13,
        "next_sub": 14,
    }
    out = {}
    for k, mx in limits.items():
        out[k] = _short_upper(str(raw_signs.get(k) or ""), mx, fallback[k])
    # Only show physical signage when the generated story explicitly needs it.
    out["show_board"] = raw_signs.get("show_board") is True
    return out


def get_rotation_slot(now_utc: dt.datetime | None = None) -> int:
    run_num = os.environ.get("GITHUB_RUN_NUMBER", "").strip()
    if run_num.isdigit():
        return int(run_num)
    now = now_utc or dt.datetime.now(dt.timezone.utc)
    return now.toordinal()


def select_daily_topic(
    topics: list[dict],
    now_utc: dt.datetime | None = None,
    slot_override: int | None = None,
    stride_div: int = 1,
) -> tuple[dict, int]:
    """Rotate strictly across queued topics so every scheduled OR manual Actions run gets a new episode."""
    queued = [t for t in topics if t.get("status") == "queued"] or topics
    slot = slot_override if slot_override is not None else get_rotation_slot(now_utc)
    idx = (slot // max(1, stride_div)) % len(queued)
    return queued[idx], slot


def select_daily_theme(slot: int | None = None, now_utc: dt.datetime | None = None) -> dict:
    """Pick a distinct visual background/surface/lighting theme for each run."""
    if slot is None:
        now = now_utc or dt.datetime.now(dt.timezone.utc)
        slot = now.toordinal()
    return THEME_PRESETS[slot % len(THEME_PRESETS)]


STORYTELLING_STYLES: list[dict] = [
    {
        "id": "investigative_mystery",
        "label": "Forensic Mystery",
        "tracks": ("physics", "weird_rules"),
        "narrative_lens": "Unfold the episode like a crisp clue-by-clue investigation where one physical anomaly or rule crack exposes the truth.",
        "opening_hook_style": "Open directly on a puzzling clue, broken readout, or impossible aftermath that begs 'how did that happen?'",
        "pacing_rhythm": "Steady curiosity → false lead eliminated → sharp clue discovery → decisive reveal.",
        "dialogue_flavor": "Short observational questions, skeptical double-takes, and understated realizations.",
        "visual_motif": "Close-ups on evidence marks, gauges, chalk diagrams, or overlooked small details.",
    },
    {
        "id": "ticking_clock_race",
        "label": "Ticking Clock",
        "tracks": ("physics", "weird_rules"),
        "narrative_lens": "Frame every beat as a shrinking countdown where delay, hesitation, or wasted effort causes immediate visible cost.",
        "opening_hook_style": "Open mid-countdown with a hard deadline, warning signal, or collapsing window of time.",
        "pacing_rhythm": "Urgent brisk beats that shorten as the deadline closes in, then a crisp dead-stop pause before the turn.",
        "dialogue_flavor": "Clipped, practical exchanges under pressure; zero rambling explanations.",
        "visual_motif": "Timers, rising tide/load lines, narrowing gaps, and rapid reaction cuts.",
    },
    {
        "id": "underdog_workshop",
        "label": "Underdog Workshop",
        "tracks": ("physics", "weird_rules"),
        "narrative_lens": "Contrast a flashy, expensive, over-engineered approach with Kiggy's scrappy, unexpectedly smart minimal fix.",
        "opening_hook_style": "Open on the crowd admiring the gleaming conventional solution while laughing off Kiggy's odd setup.",
        "pacing_rhythm": "Confidence gap → staged stress test → shiny method cracks → quiet underdog reversal.",
        "dialogue_flavor": "Polished boasting from the rival contrasted with dry, calm two-word answers from Kiggy.",
        "visual_motif": "Side-by-side split staging comparing complex glossy gear against one clever simple shape.",
    },
    {
        "id": "public_trial",
        "label": "Public Trial",
        "tracks": ("physics", "weird_rules"),
        "narrative_lens": "Stage the conflict like a live civic hearing or community challenge where witnesses weigh competing claims until the live test renders the verdict.",
        "opening_hook_style": "Open on an accusation, contested bet, or public rule ruling with witnesses already taking sides.",
        "pacing_rhythm": "Claim → counter-claim → witness murmur → live demonstration verdict.",
        "dialogue_flavor": "Formal authority verdicts undercut by sharp witness remarks and honest crowd reactions.",
        "visual_motif": "Wide crowd framing, authority podium/board, and a clear center stage where the truth plays out.",
    },
    {
        "id": "field_expedition",
        "label": "Storm & Field Test",
        "tracks": ("physics", "weird_rules"),
        "narrative_lens": "Treat the environment itself (wind, heat, water, terrain, or civic rule enforcement) as an unforgiving opponent that forces honesty.",
        "opening_hook_style": "Open inside active environmental stress—gusts, rising water, heat shimmer, or a harsh rule kicking in.",
        "pacing_rhythm": "Calm prep shattered by harsher waves/rounds until only the resilient idea stays standing.",
        "dialogue_flavor": "Grounded, vivid sensory lines about force, sound, weight, and sudden silence.",
        "visual_motif": "Dynamic weather/motion streaks, shifting shadows, and stressed props bending or vibrating.",
    },
    {
        "id": "reverse_aftermath",
        "label": "Aftermath First",
        "tracks": ("physics", "weird_rules"),
        "narrative_lens": "Flash the surprising end-state in the opening line, then snap right back to explain the chain of choices that made it inevitable.",
        "opening_hook_style": "Open with the impossible-looking outcome already on screen, then jump straight into 'Here is the mistake that caused it.'",
        "pacing_rhythm": "Bold visual shock → rewind into tight escalation → loop cleanly back to the payoff beat.",
        "dialogue_flavor": "Tight narrator momentum paired with memorable one-line character reactions.",
        "visual_motif": "Match-cut transition from final prop state back to the untouched starting setup.",
    },
    {
        "id": "quiet_human_dilemma",
        "label": "Quiet Human Dilemma",
        "tracks": ("weird_rules",),
        "narrative_lens": "Keep the scale intimate and emotionally resonant—one ordinary relationship or promise collides with the town's strange rule.",
        "opening_hook_style": "Open on a small personal sacrifice or awkward choice that immediately reveals the rule's human price.",
        "pacing_rhythm": "Gentle tension tightening into an unforgettable emotional or bittersweet turn.",
        "dialogue_flavor": "Warm, honest, sparse dialogue where what characters hold back matters as much as what they say.",
        "visual_motif": "Warm practical lighting, close-up eye-lines, and a recurring personal keepsake prop.",
    },
    {
        "id": "myth_vs_measurement",
        "label": "Myth vs Measurement",
        "tracks": ("physics",),
        "narrative_lens": "Pit confident textbook intuition or loud workshop superstition directly against a clean, undeniable live measurement.",
        "opening_hook_style": "Open with someone declaring an 'obvious' rule that sounds 100% right—immediately followed by the measurement proving them wrong.",
        "pacing_rhythm": "Intuition feels right → first test surprises everyone → second test confirms → simple analogy clicks.",
        "dialogue_flavor": "Confident predictions turning into stunned silence and honest curiosity.",
        "visual_motif": "High-contrast callout numbers, side-by-side arrow overlays, and unmistakable cause-and-effect motion.",
    },
]


def select_storytelling_style(topic: dict, track: str = "physics", slot: int = 0) -> dict:
    """Pick a rotating storytelling style lens compatible with the track so consecutive episodes vary."""
    explicit = str(topic.get("storytelling_style") or "").strip().lower()
    if explicit:
        for style in STORYTELLING_STYLES:
            if style["id"] == explicit:
                return style
    compatible = [s for s in STORYTELLING_STYLES if track in s["tracks"]] or STORYTELLING_STYLES
    # Offset by track length parity so physics and weird_rules don't mirror each other on the same day.
    offset = 0 if track == "physics" else 3
    return compatible[(slot + offset) % len(compatible)]


def _format_style_block(style: dict | None) -> str:
    if not style:
        return ""
    return (
        f"- **Selected Storytelling Style:** `{style['id']}` — **{style['label']}**\n"
        f"- **Narrative Lens:** {style['narrative_lens']}\n"
        f"- **Opening Hook Flavor:** {style['opening_hook_style']}\n"
        f"- **Pacing Rhythm:** {style['pacing_rhythm']}\n"
        f"- **Dialogue Flavor:** {style['dialogue_flavor']}\n"
        f"- **Visual Motif:** {style['visual_motif']}\n"
        "- Follow this storytelling lens naturally so this episode feels distinct from adjacent episodes."
    )


def clean_narration_plain(text: str) -> str:
    """Remove accidental inline timestamps, [emotion] tags, or (visual cues) so Edge TTS speaks only dialogue."""
    if not text:
        return ""
    cleaned = re.sub(r"\[[^\]]*\]", " ", text)
    cleaned = re.sub(r"\((?:\d+:\d+|\s*visual|\s*cut|\s*sfx|\s*camera)[^)]*\)", " ", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\b\d{1,2}:\d{2}\s*[–-]\s*\d{1,2}:\d{2}\b", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def _first_sentence(text: str) -> str:
    cleaned = clean_narration_plain(text)
    match = re.match(r"(.+?[.!?])(?:\s|$)", cleaned)
    return match.group(1).strip() if match else cleaned


def _spoken_words(text: str) -> list[str]:
    return re.findall(r"[^\W_]+(?:['’][^\W_]+)*", text.casefold())


def valid_opening_hook(hook: str, narration: str, max_words: int = 12) -> bool:
    """Require a short hook to match the narration's exact first spoken words."""
    cleaned_hook = clean_narration_plain(hook)
    first = _first_sentence(cleaned_hook)
    expected = _spoken_words(first)
    actual = _spoken_words(_first_sentence(narration))
    return bool(
        expected
        and _spoken_words(cleaned_hook) == expected
        and first.endswith((".", "?", "!"))
        and len(expected) <= max_words
        and actual == expected
    )



def validate_daily_short_script(narration_plain: str, narration_directed: str, track: str) -> None:
    """Reject under-length daily scripts before they can reach rendering/upload."""
    clean = clean_narration_plain(narration_plain)
    words = _spoken_words(clean)
    minimum, maximum = (180, 280) if track == "weird_rules" else (145, 245)
    if not minimum <= len(words) <= maximum:
        raise ValueError(
            f"Daily {track} script has {len(words)} spoken words; expected {minimum}-{maximum}. "
            "Refusing to render an underwritten or overlong episode."
        )
    if "kiggy" not in clean.casefold():
        raise ValueError("Daily script does not identify the locked Kiggy protagonist.")
    if track == "weird_rules":
        pauses = re.findall(r"\[pause\s+0\.4s\]", narration_directed or "", flags=re.IGNORECASE)
        if len(pauses) != 1:
            raise ValueError(
                f"Weird Rules script must contain exactly one directed [pause 0.4s] beat; found {len(pauses)}."
            )


def build_fallback_hook(cast: list[dict], track: str) -> str:
    rival = cast[1]["name"]
    if track == "weird_rules":
        return f"The town's rule turned {rival}'s shortcut into a disaster."
    return f"The stress test began, and {rival}'s perfect design buckled."


def _request_json_with_retry(
    request,
    timeout: int,
    retries: int = 4,
    retryable_statuses: set[int] | None = None,
) -> dict:
    """Make a JSON HTTP request with bounded exponential backoff for transient failures."""
    last_error = None
    if retryable_statuses is None:
        retryable_statuses = {408, 409, 425, 429, 500, 502, 503, 504}
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                payload = response.read().decode("utf-8")
            data = json.loads(payload)
            if not isinstance(data, dict):
                raise ValueError("API returned JSON that was not an object.")
            return data
        except HTTPError as exc:
            last_error = exc
            if exc.code not in retryable_statuses or attempt == retries - 1:
                raise
        except (URLError, TimeoutError, OSError, json.JSONDecodeError, UnicodeDecodeError, ValueError) as exc:
            last_error = exc
            if attempt == retries - 1:
                raise
        retry_after = None
        if isinstance(last_error, HTTPError):
            raw_retry_after = last_error.headers.get("Retry-After") if last_error.headers else None
            if raw_retry_after:
                try:
                    retry_after = max(0.0, float(raw_retry_after))
                except (TypeError, ValueError):
                    try:
                        retry_date = dt.datetime.strptime(
                            raw_retry_after, "%a, %d %b %Y %H:%M:%S %Z"
                        ).replace(tzinfo=dt.timezone.utc)
                        retry_after = max(
                            0.0,
                            (retry_date - dt.datetime.now(dt.timezone.utc)).total_seconds(),
                        )
                    except ValueError:
                        retry_after = None
        delay = retry_after if retry_after is not None else float(min(30, 2 ** attempt))
        print(
            f"WARN: transient Gemini request failure ({type(last_error).__name__}); "
            f"retrying in {delay:.1f}s ({attempt + 1}/{retries - 1}).",
            file=sys.stderr,
        )
        time.sleep(delay)
    raise RuntimeError(f"Gemini request failed after retries: {last_error}")


def discover_flash_model(api_key: str) -> list[str]:
    url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"
    try:
        data = _request_json_with_retry(url, timeout=30)
    except Exception as exc:
        print(f"WARN: Gemini ListModels failed after retries: {type(exc).__name__}", file=sys.stderr)
        return []
    candidates = []
    for m in data.get("models", []):
        name = m.get("name", "").replace("models/", "")
        methods = m.get("supportedGenerationMethods", [])
        if "generateContent" not in methods or "flash" not in name.lower():
            continue
        if any(skip in name.lower() for skip in ("image", "tts", "audio", "embedding", "exp", "preview", "omni")):
            continue
        candidates.append(name)
    if not candidates:
        candidates = [
            m.get("name", "").replace("models/", "")
            for m in data.get("models", [])
            if "generateContent" in m.get("supportedGenerationMethods", []) and "gemini" in m.get("name", "").lower()
            and not any(skip in m["name"].lower() for skip in ("image", "tts", "audio", "embedding", "omni"))
        ]
    # Prefer verified flash-lite and flash models; never drop flash-lite quotas with a tiny [:4] cap.
    stable = sorted([n for n in candidates if "lite" not in n.lower()], reverse=True)
    lites = sorted([n for n in candidates if "lite" in n.lower()], reverse=True)
    return (lites + stable)[:12]


def _parse_json_object(raw: str, required_keys: tuple[str, ...] = ()) -> dict:
    """Parse model JSON safely and reject non-object, empty, or incomplete responses."""
    text = (raw or "").strip()
    if not text:
        raise ValueError("Model returned an empty response.")
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.IGNORECASE)
        text = re.sub(r"\s*```$", "", text).strip()

    decoder = json.JSONDecoder()
    parsed = None
    errors = []
    # Accept a JSON object surrounded by harmless prose, but never use a greedy brace slice.
    for match in re.finditer(r"\{", text):
        try:
            candidate, _ = decoder.raw_decode(text[match.start():])
        except json.JSONDecodeError as exc:
            errors.append(exc)
            continue
        if isinstance(candidate, dict):
            parsed = candidate
            break
    if not isinstance(parsed, dict) or not parsed:
        detail = f" ({errors[-1]})" if errors else ""
        raise ValueError(f"Model response did not contain a valid non-empty JSON object{detail}.")
    missing = [key for key in required_keys if key not in parsed]
    if missing:
        raise ValueError(f"Model JSON is missing required field(s): {', '.join(missing)}.")
    return parsed


def _post_gemini(
    api_key: str,
    model: str,
    prompt: str,
    timeout: int = 55,
    max_output_tokens: int = 8192,
) -> str:
    from urllib.error import HTTPError

    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model}:generateContent?key={api_key}"
    )

    def _send(include_thinking: bool) -> str:
        gen_cfg: dict = {
            "responseMimeType": "application/json",
            "temperature": 0.85,
            "maxOutputTokens": max_output_tokens,
        }
        if include_thinking and ("2.5" in model or "flash" in model):
            gen_cfg["thinkingConfig"] = {"thinkingBudget": 0}
        payload = {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": gen_cfg}
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        data = _request_json_with_retry(
            req,
            timeout=timeout,
            retries=3,
            # Exclude 429 so per-model quota exhaustion switches immediately to the next model.
            retryable_statuses={408, 409, 425, 500, 502, 503, 504},
        )
        try:
            parts = data["candidates"][0]["content"]["parts"]
            response_text = next(part["text"] for part in parts if isinstance(part, dict) and isinstance(part.get("text"), str))
        except (KeyError, IndexError, TypeError, StopIteration) as exc:
            raise ValueError("Gemini response is missing candidates[0].content.parts[].text.") from exc
        if not response_text.strip():
            raise ValueError("Gemini returned an empty text candidate.")
        return response_text

    try:
        return _send(include_thinking=True)
    except HTTPError as err:
        # Older/preview models may reject thinkingConfig with HTTP 400; retry cleanly without it.
        if err.code == 400:
            return _send(include_thinking=False)
        raise


OPENROUTER_DEFAULT_MODELS = (
    "openrouter/free",
    "google/gemma-4-31b-it:free",
    "z-ai/glm-5.3:free",
    "nvidia/nemotron-3-ultra-550b-a55b:free",
    "google/gemma-4-26b-a4b-it:free",
    "nvidia/nemotron-3.5-lightning:free",
)


def discover_openrouter_free_models(limit: int = 10) -> list[str]:
    """Fetch currently available :free text models from OpenRouter so retired slugs don't break fallback."""
    try:
        req = urllib.request.Request(
            "https://openrouter.ai/api/v1/models",
            headers={"User-Agent": "wiggy-kiwi-pipeline/1.0"},
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        found: list[tuple[int, str]] = []
        for m in data.get("data", []):
            mid = str(m.get("id", "")).strip()
            if not mid.endswith(":free"):
                continue
            low = mid.lower()
            if any(skip in low for skip in ("vl:", "omni", "audio", "image", "lyria", "embed", "toolcall")):
                continue
            ctx = int(m.get("context_length") or 0)
            found.append((ctx, mid))
        found.sort(reverse=True)
        return [mid for _, mid in found[:limit]]
    except Exception:
        return []


def _get_openrouter_api_key() -> str:
    return (
        os.environ.get("OPENROUTER_API_KEY", "").strip()
        or os.environ.get("OPENROUTERAPIKEY", "").strip()
    )


def _post_openrouter(
    api_key: str,
    model: str,
    prompt: str,
    timeout: int = 75,
    max_output_tokens: int = 8192,
    use_json_format: bool = True,
) -> str:
    url = "https://openrouter.ai/api/v1/chat/completions"
    payload: dict = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.85,
        "max_tokens": max_output_tokens,
    }
    if use_json_format:
        payload["response_format"] = {"type": "json_object"}
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/pulkit3489-crypto/youtube-shorts-pipeline",
            "X-Title": "Wiggy Kiwi Shorts Pipeline",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    content = data["choices"][0]["message"]["content"]
    if isinstance(content, list):
        content = "".join(str(part.get("text", "")) for part in content if isinstance(part, dict))
    text = str(content or "").strip()
    if not text:
        raise ValueError(f"OpenRouter model '{model}' returned empty content.")
    return text


def _get_groq_api_key() -> str:
    return os.environ.get("GROQ_API_KEY", "").strip()


def _post_groq(
    api_key: str,
    prompt: str,
    timeout: int = 45,
    max_output_tokens: int = 8192,
) -> str:
    """Make one bounded Groq request; no model roulette or repeated retries."""
    payload = {
        "model": os.environ.get("GROQ_MODEL", "openai/gpt-oss-20b").strip(),
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.7,
        "max_tokens": max_output_tokens,
        "response_format": {"type": "json_object"},
    }
    req = urllib.request.Request(
        "https://api.groq.com/openai/v1/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    content = data["choices"][0]["message"]["content"]
    text = str(content or "").strip()
    if not text:
        raise ValueError("Groq returned empty content.")
    return text


def call_groq(
    prompt: str,
    max_output_tokens: int = 8192,
    timeout: int = 45,
    required_keys: tuple[str, ...] = (),
    validator=None,
) -> str:
    """Try Groq once as the first backup; fail quickly to the next provider."""
    api_key = _get_groq_api_key()
    if not api_key:
        raise RuntimeError("Missing GROQ_API_KEY environment variable.")
    model = os.environ.get("GROQ_MODEL", "openai/gpt-oss-20b").strip()
    print(f"Trying Groq backup model once: {model}", file=sys.stderr)
    text = _post_groq(api_key, prompt, timeout=timeout, max_output_tokens=max_output_tokens)
    if required_keys or validator is not None:
        parsed = _parse_json_object(text, required_keys=required_keys)
        if validator is not None:
            validator(parsed)
    return text


def call_openrouter(
    prompt: str,
    model: str = "",
    max_output_tokens: int = 8192,
    timeout: int = 75,
    required_keys: tuple[str, ...] = (),
    validator=None,
) -> str:
    api_key = _get_openrouter_api_key()
    if not api_key:
        raise RuntimeError("Missing OPENROUTER_API_KEY / OPENROUTERAPIKEY environment variable.")
    env_model = os.environ.get("OPENROUTER_MODEL", "").strip()

    # Prefer the explicitly configured model, then the current free-text catalog.
    # Models that failed in the 2026-12-31 trial are deliberately demoted: some
    # returned 429/empty content and one returned incomplete episode JSON.
    previously_unreliable = (
        "openrouter/free",
        "nvidia/nemotron-3-ultra-550b-a55b:free",
        "google/gemma-4-31b-it:free",
        "z-ai/glm-5.3:free",
        "google/gemma-4-26b-a4b-it:free",
        "nvidia/nemotron-3.5-lightning:free",
        "~z-ai/glm-latest:free",
        "prime-intellect/intellect-4:free",
        "particle-ai/particle-1:free",
        "~recursive/flint-latest:free",
        "recursive/flint-v1.1:free",
    )
    discovered_free = discover_openrouter_free_models(limit=12)
    candidates = []
    for item in (model, env_model, *discovered_free, *OPENROUTER_DEFAULT_MODELS, *previously_unreliable):
        item = str(item or "").strip()
        if item and item not in candidates:
            candidates.append(item)

    # Keep the fallback bounded while allowing several free providers a chance.
    # The full daily workflow has a 90-minute job limit; this reserves up to
    # 15 minutes for OpenRouter after Gemini has exhausted its own model list.
    try:
        budget_seconds = int(os.environ.get("OPENROUTER_FALLBACK_BUDGET_SECONDS", "900"))
    except ValueError:
        budget_seconds = 900
    budget_seconds = max(60, min(budget_seconds, 900))
    try:
        max_attempts = int(os.environ.get("OPENROUTER_MAX_MODEL_ATTEMPTS", "12"))
    except ValueError:
        max_attempts = 12
    max_attempts = max(1, min(max_attempts, 16))
    deadline = time.monotonic() + budget_seconds
    tried: list[str] = []
    last_err: Exception | None = None

    for candidate in candidates[:max_attempts]:
        remaining = deadline - time.monotonic()
        if remaining < 10:
            print("WARN: OpenRouter fallback time budget exhausted; stopping model attempts.", file=sys.stderr)
            break
        tried.append(candidate)
        request_timeout = max(10, min(timeout, 90, int(remaining)))
        print(
            f"Trying OpenRouter backup model: {candidate} "
            f"(attempt {len(tried)}/{min(len(candidates), max_attempts)}, timeout={request_timeout}s)",
            file=sys.stderr,
        )
        try:
            text = _post_openrouter(
                api_key,
                candidate,
                prompt,
                timeout=request_timeout,
                max_output_tokens=max_output_tokens,
                use_json_format=True,
            )
            if required_keys or validator is not None:
                parsed = _parse_json_object(text, required_keys=required_keys)
                if validator is not None:
                    validator(parsed)
            return text
        except HTTPError as err:
            last_err = err
            if err.code == 400 and time.monotonic() < deadline:
                try:
                    retry_timeout = max(10, min(timeout, 90, int(deadline - time.monotonic())))
                    text = _post_openrouter(
                        api_key,
                        candidate,
                        prompt,
                        timeout=retry_timeout,
                        max_output_tokens=max_output_tokens,
                        use_json_format=False,
                    )
                    if required_keys or validator is not None:
                        parsed = _parse_json_object(text, required_keys=required_keys)
                        if validator is not None:
                            validator(parsed)
                    return text
                except Exception as retry_err:
                    last_err = retry_err
                    print(
                        f"WARN: OpenRouter model '{candidate}' retry without json_object failed "
                        f"({type(retry_err).__name__}); switching model.",
                        file=sys.stderr,
                    )
                    continue
            if err.code in (402, 404, 429, 500, 502, 503, 504):
                print(
                    f"WARN: OpenRouter model '{candidate}' returned HTTP {err.code}; "
                    "switching to the next backup model.",
                    file=sys.stderr,
                )
                continue
            raise
        except (TimeoutError, OSError, URLError, ValueError, KeyError, IndexError) as err:
            last_err = err
            print(
                f"WARN: OpenRouter model '{candidate}' failed "
                f"({type(err).__name__}: {err}); switching model.",
                file=sys.stderr,
            )
    raise RuntimeError(
        f"No working OpenRouter model found within the fallback budget "
        f"(tried: {tried}, last_err: {last_err})."
    )


GEMINI_DEFAULT_MODELS = (
    "gemini-3-flash-preview",
    "gemini-3.5-flash-lite",
    "gemini-flash-lite-latest",
    "gemini-3.1-flash-lite",
    "gemini-3.1-flash-lite-preview",
    "gemini-flash-latest",
    "gemini-3.8-flash",
    "gemini-3.7-flash",
    "gemini-3.6-flash",
)


def call_gemini(
    prompt: str,
    model: str = "",
    max_output_tokens: int = 8192,
    timeout: int = 55,
    required_keys: tuple[str, ...] = (),
    validator=None,
) -> str:
    # One-shot provider override: when AI_PROVIDER=openrouter, never call Gemini.
    provider = os.environ.get("AI_PROVIDER", "").strip().lower()
    if provider == "openrouter":
        print("AI_PROVIDER=openrouter: using OpenRouter only; Gemini is disabled for this run.", file=sys.stderr)
        return call_openrouter(
            prompt,
            model=model,
            max_output_tokens=max_output_tokens,
            timeout=max(timeout, 75),
            required_keys=required_keys,
            validator=validator,
        )
    if provider not in ("", "gemini"):
        raise RuntimeError(f"Unsupported AI_PROVIDER '{provider}'. Use 'gemini' or 'openrouter'.")

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    gemini_err: Exception | None = None
    if api_key:
        tried = []
        discovered = discover_flash_model(api_key)
        candidates = [c for c in [model, *GEMINI_DEFAULT_MODELS, *discovered] if c]
        for candidate in candidates:
            if candidate in tried:
                continue
            tried.append(candidate)
            try:
                print(f"Trying Gemini model: {candidate} (with bounded exponential-backoff retries)", file=sys.stderr)
                text = _post_gemini(api_key, candidate, prompt, timeout=timeout, max_output_tokens=max_output_tokens)
                if required_keys or validator is not None:
                    parsed = _parse_json_object(text, required_keys=required_keys)
                    if validator is not None:
                        validator(parsed)
                return text
            except HTTPError as err:
                gemini_err = err
                if err.code in (404, 429, 500, 502, 503, 504):
                    print(f"WARN: Gemini model '{candidate}' returned HTTP {err.code}; switching model.", file=sys.stderr)
                    continue
                raise
            except (TimeoutError, OSError, URLError, ValueError) as err:
                gemini_err = err
                print(f"WARN: Gemini model '{candidate}' failed ({type(err).__name__}: {err}); switching model.", file=sys.stderr)
        gemini_err = RuntimeError(f"No working Gemini generateContent model found (tried: {tried}, last_err: {gemini_err}).")
    else:
        gemini_err = RuntimeError("Missing GEMINI_API_KEY environment variable.")

    # Backup order: Gemini (primary) -> one bounded Groq request -> OpenRouter.
    if _get_groq_api_key():
        try:
            print(f"WARN: Gemini exhausted; trying Groq once before OpenRouter ({gemini_err}).", file=sys.stderr)
            return call_groq(
                prompt,
                max_output_tokens=max_output_tokens,
                timeout=45,
                required_keys=required_keys,
                validator=validator,
            )
        except Exception as groq_err:
            print(f"WARN: Groq backup failed ({type(groq_err).__name__}: {groq_err}); continuing to OpenRouter.", file=sys.stderr)
            gemini_err = RuntimeError(f"Gemini failed ({gemini_err}); Groq failed ({groq_err}).")

    if _get_openrouter_api_key():
        print(f"WARN: Falling back to OpenRouter last-resort API ({gemini_err}).", file=sys.stderr)
        return call_openrouter(
            prompt,
            max_output_tokens=max_output_tokens,
            timeout=max(timeout, 75),
            required_keys=required_keys,
            validator=validator,
        )
    raise gemini_err


def build_story_fallback(topic: dict, cast: list[dict], track: str = "physics") -> str:
    """Create a human-paced Authority-vs-Rival-vs-Kiggy story fallback when Gemini hits quota."""
    authority = cast[0]["name"]
    rival = cast[1]["name"]
    if track == "weird_rules":
        rule = (topic.get("weird_rule") or "Every choice in this town came with an impossible price").rstrip(".")
        looks = (topic.get("looks_wrong") or "Kiggy prepared for the rule in a way everyone mocked").rstrip(".")
        stakes = (topic.get("stakes") or f"Soon {rival} pushed the rule too far right in front of the {authority}").rstrip(".")
        twist = (topic.get("twist") or f"The rule snapped back on {rival} while Kiggy stayed calm").rstrip(".")
        return (
            f"{build_fallback_hook(cast, track)} "
            f"{rule}. "
            f"So {looks}. "
            f"The {authority} laughed out loud while {rival} smirked at the crowd. "
            f"{stakes}. "
            f"Everybody went dead quiet. "
            f"{twist}. "
            f"Weird rule. Real consequences."
        )
    raw_looks = (topic.get("looks_wrong") or "building something that looked completely backwards").rstrip(".")
    looks = raw_looks[0].lower() + raw_looks[1:] if len(raw_looks) > 1 else raw_looks.lower()
    mech = (topic.get("hidden_mechanism") or "").rstrip(".")
    return (
        f"{build_fallback_hook(cast, track)} "
        f"Minutes earlier, the {authority} hired two builders for one huge contract: {rival} and Kiggy. "
        f"{rival} finished first with the sleek textbook version everyone praised. "
        f"Kiggy did the opposite, {looks}. "
        f"The whole crowd burst out laughing. "
        f"The {authority} squinted and said, I paid for a real fix, not a joke! "
        f"Then came the brutal real-world stress test. "
        f"{rival}'s clean textbook build failed straight away under pressure. "
        f"Everybody went dead quiet. "
        f"Kiggy's weird build held rock solid. "
        f"Here is why it worked in plain English. "
        f"{mech}. "
        f"Right there on the spot, the {authority} handed the entire contract to Kiggy. "
        f"Looks stupid. Works."
    )


def build_fallback_shots(topic: dict, cast: list[dict], scene_assets: dict, backdrop: str) -> list[dict]:
    """Five render-ready fallback shots so API outages never produce an asset-less Short."""
    prop_id = str(scene_assets.get("heroProp") or "generic_beam")
    def _txt(value: object) -> str:
        if isinstance(value, (list, tuple)):
            return "; ".join(str(part) for part in value if part is not None)
        return str(value or "").strip()
    prop_catalog = {
        "dented_golf_ball": ("golf ball", "a regulation-size white urethane golf ball with a spherical silhouette, precisely spaced recessed dimples, a smooth control sample beside a rough dimpled sample, clean molded seam and subtle scuffs", "cast urethane polymer", "microscopic dimples, shallow mould seam, tiny abrasion marks and soft satin highlights"),
        "wooden_f1_plank": ("F1 skid plank", "a long low rectangular composite plank with chamfered edges, countersunk fasteners, a steel wear plate and visible layered cross-section", "Jabroc laminated beechwood and brushed steel", "directional wood grain, compressed fibres, scrape grooves, exposed fasteners and metallic abrasion"),
        "heavy_anchor_chain": ("anchor chain", "a heavy fluke anchor connected to individually articulated oval steel chain links, with visible shank, crown, flukes and joining shackles", "forged steel with marine oxidation", "brushed wear on link crowns, dark recesses, rust freckles, forged seams and salt staining"),
        "round_plane_window": ("aircraft cabin window", "a thick rounded-rectangle aircraft window assembly with a layered pressure pane, recessed frame, gasket, fasteners and curved fuselage panel", "painted aluminium, laminated acrylic and rubber seal", "brushed aluminium, paint chips around screws, subtle glass reflections, gasket compression and stress crazing"),
        "tuned_mass_damper": ("tuned mass damper", "a miniature skyscraper cutaway with steel guide rails, cross-braces, suspension rods and a heavy spherical counterweight hanging on a defined pivot", "structural steel, polished alloy and glass", "brushed metal, bolted joints, glass reflections, tiny weld seams and edge wear"),
        "brass_pocket_watch": ("pocket watch", "a round hinged pocket watch with a stepped brass case, crown, bow ring, glass crystal, dial, twelve indices and two separate hands", "polished brass, enamel dial, glass crystal and denim", "fine radial machining, tarnish in grooves, hairline crystal scratches, fabric weave and visible stitching"),
        "rumble_strip_block": ("road rumble strip", "a section of asphalt shoulder with raised transverse ribs, painted safety edge and a rubber tyre with tread blocks", "asphalt aggregate, thermoplastic paint and vulcanised rubber", "exposed aggregate, tar seams, chipped paint, tyre mould lines and fine tread sipes"),
        "aircraft_wing_rib": ("aircraft wing rib", "a tapered aluminium airfoil rib with web, upper and lower flanges, lightening holes, rolled edges and rivet rows", "aircraft-grade aluminium alloy", "brushed machining lines, rivet heads, deburred hole edges, shallow scratches and stress marks"),
        "striped_lighthouse_model": ("lighthouse", "a tapered masonry tower with alternating painted bands, a glazed lantern room, metal gallery rail and rotating beacon assembly", "painted masonry, cast iron and glass", "rough mineral render, chipped stripe edges, oxidised rail joints, glass glare and salt weathering"),
        "stone_stair_wedge": ("spiral stone stair", "a central newel column with individually cut wedge-shaped treads climbing in a defined clockwise or counter-clockwise helix", "cut limestone", "layered mineral grain, chipped nosings, fine branching fractures, pitted pores and dusty joints"),
        "earth_pin_plug": ("electrical plug", "a moulded plug body with strain-relief cable entry, three separately sized metal pins, recessed pin shoulders and a defined earth-pin length", "moulded polymer and plated brass", "matte plastic grain, mould parting line, pin machining marks and small edge scuffs"),
        "ship_bulbous_bow": ("ship bow", "a scale cargo-ship bow with upper hull, red anti-fouling lower hull, waterline, flared shoulders and a distinct underwater bulbous bow", "painted marine steel and seawater", "weld seams, salt streaks, paint scuffs, waterline staining and glossy moving highlights"),
        "train_coned_wheel": ("railway wheelset", "two tapered steel wheel profiles fixed to a common axle, with wheel flanges, rail heads and visible contact patches", "forged steel", "lathe machining rings, polished contact bands, grease near bearings and small rust flecks"),
        "bridge_expansion_comb": ("bridge expansion joint", "two reinforced concrete deck ends with interlocking steel finger plates, anchor bolts, a visible movement gap and support bearings", "reinforced concrete and stainless steel", "aggregate pores, hairline concrete cracks, exposed bolt heads, brushed plate grain and rubber seal compression"),
        "wavy_brick_wall": ("crinkle-crankle brick wall", "a one-brick-thick serpentine wall with alternating curved bays, staggered mortar joints, visible brick faces and a continuous footing", "fired clay brick and lime mortar", "individual brick pores, chipped corners, uneven mortar squeeze-out, soot variation and fine hairline cracks"),
    }
    name, geometry, material, micro = prop_catalog.get(
        prop_id, ("mechanical hero prop", "a topic-specific engineered object with a readable silhouette, bevelled edges, joints, fasteners and a visible working mechanism", "painted steel and machined alloy", "brushed grain, small scratches, edge wear, fasteners and surface relief")
    )
    weird_prop_specs = {
        "wr01-borrowed-shadows": ("glowing chest lantern", "a compact brass-and-glass lantern with a warm visible flame chamber, protective frame, top handle and chest strap attachment", "brass, frosted glass and dark leather", "warm emissive glow, fine brass scratches and leather stitching"),
        "wr02-pause-button-debt": ("pepper shaker", "a small cylindrical metal pepper shaker with a perforated screw cap, visible pepper grains and a hinged flip lid", "brushed stainless steel and dark peppercorn", "tiny drilled holes, fingerprint smudges and brushed radial grain"),
        "wr03-rented-laugh": ("joke book", "a small worn hardback joke book with rounded corners, visible spine, layered paper pages and a cloth bookmark", "aged cloth, paper and ink", "creased cover, softened page edges and visible paper fibres"),
        "wr04-echo-doorbell": ("brass doorbell", "a round brass doorbell button mounted on a small rectangular backplate with two screws and a shallow bell housing", "aged brass and dark enamel", "finger polish around the button, tarnish in recesses and screw slots"),
        "wr05-gravity-tax": ("heavy steel boot", "a single oversized work boot with thick steel toe, tall leather shaft, laces, treaded sole and visible heavy metal inserts", "worn leather, steel and rubber", "creased leather, scratched toe cap and deep sole tread"),
        "wr06-last-footstep": ("paper lighthouse", "a hand-folded paper lighthouse model with tapered tower, alternating painted bands, tiny paper lantern room and folded base", "painted cardstock and paper", "fold creases, slightly frayed paper edges and brush-stroke bands"),
        "wr07-quiet-coins": ("shouting coin", "a thick brass coin with raised rim, embossed centre emblem and fine edge ridges", "brass", "radial minting marks, worn raised relief and tiny edge nicks"),
        "wr08-memory-receipt": ("coffee receipt", "a narrow thermal-paper receipt with curled lower edge, printed rows and a small folded corner", "thermal paper and black ink", "faint print banding, curled paper fibres and a small coffee stain"),
        "wr09-borrowed-height": ("measuring ruler", "a rigid folding measuring ruler with engraved inch marks, brass hinge and two linked wooden sections", "painted hardwood and brass", "worn measurement marks, fine wood grain and hinge scratches"),
        "wr10-night-bus-stops": ("night bus", "a compact city bus with front windscreen, side windows, two axles, destination panel and visible door seam", "painted steel, rubber and glass", "road dust, rubber tyre wear and soft window reflections"),
        "wr11-truth-elevator": ("elevator doors", "a pair of brushed-metal elevator doors inside a deep frame with call button, floor indicator and central seam", "brushed stainless steel and glass", "vertical metal grain, button fingerprints and small edge scuffs"),
        "wr12-rain-umbrella-swap": ("open umbrella", "an open umbrella with eight radial ribs, curved canopy panels, central shaft and hooked handle", "waterproof fabric, steel ribs and wood", "wet fabric sheen, stitched panel seams and tiny droplets"),
        "wr13-honest-mirror": ("delayed mirror", "a tall framed mirror with thick glass, dark timber surround and a visible reflected hallway", "silvered glass and dark timber", "soft glass haze, fine edge wear and wood grain"),
    }
    if track_is_weird := str(topic.get("track") or "").lower() == "weird_rules":
        if topic.get("id") in weird_prop_specs:
            name, geometry, material, micro = weird_prop_specs[topic["id"]]
    setting = backdrop.replace("_", " ")
    authority, rival, crowd = cast[0], cast[1], cast[2]
    base_bg = {
        "description": f"A purpose-built {setting} set with a readable horizon and a clear stage for the {name}; it must feel like a real miniature 3D location, not a flat painted backdrop.",
        "dominant_colors": ["#263B4D", "#D4A76A", "#6E8790"],
        "style": "master-animated-shorts layered 3D diorama inspired by master-animated-shorts/references/nature/img/ and google/three-live parametric kits, with warm key + blue-violet shadows and strong rim lighting",
        "materials_and_textures": ["weathered architectural surfaces", "fine ground aggregate", "painted metal trims", "soft atmospheric haze"],
        "lighting": "one motivated warm key from upper camera-left, cool environmental fill and a narrow rim light; shadows fall consistently to camera-right",
        "depth_layers_and_details": ["foreground framing prop with visible parallax", "midground stage and hero prop", "far architecture with atmospheric perspective and readable silhouettes"],
        "architecture_and_landmarks": [f"recognisable {setting} architecture, scale references and topic-relevant practical structures"],
        "environmental_motion": ["subtle wind response in foliage or hanging elements where present", "slow ambient dust drift; no random motion on rigid structures"],
    }
    character = lambda item, role: {
        "asset_id": f"character-{str(item.get('role') or role).lower()}",
        "name_or_role": str(item.get("name") or role),
        "appearance_and_proportions": "Use expressive ink-outlined 2.5D rounded-bean LitCard character proportions (draw.ts + rimcard.tsx + lightkit.tsx); preserve the locked Kiggy master design exactly when the role is Kiggy.",
        "clothing_and_colors": f"{item.get('outfit', 'topic-appropriate outfit')} with coat {item.get('coat', '#48566A')}, trousers {item.get('trousers', '#30343D')} and accent {item.get('accent', '#C99B52')}; keep all NPC colours distinct from Kiggy.",
        "style": "polished stylized 3D toy character, not photorealistic",
        "surface_texture": "matte molded-plastic skin, subtle roughness, clean fabric weave and visible seams on clothing",
        "pose_and_expression": "clear readable silhouette, expressive eyebrows and hands; pose is specified per shot animation beat",
        "screen_position": "vertical safe area, full head and hands visible, never cover the hero prop",
        "rig_and_animation": "root, torso, head, shoulder, elbow, wrist, hip, knee and ankle pivots; anticipation, action, follow-through and settle; feet maintain ground contact",
    }
    shot_templates = [
        ("Hook: show the impossible result immediately", "extreme close-up from low front-left, camera at prop height; fast controlled push-in ending on the key defect", "hero prop jolts into frame, Kiggy recoils half a step, rival points at the flaw", "0.0-2.0s", "sharp impact, short whoosh, crowd gasp"),
        ("Show the conventional attempt failing", "side-on medium two-shot at waist height; lateral tracking move from rival to the failing mechanism", "rival applies force, the weak part bends or slips, loose pieces vibrate and settle", "2.0-4.0s", "mechanical strain, creak, clatter"),
        ("Reveal the hidden mechanism", "bird's-eye macro insert, camera directly above the mechanism; slow 20-degree orbit and rack-focus-style attention shift", "Kiggy exposes the working feature; moving parts separate visibly and the internal geometry is readable", "4.0-6.5s", "low reveal swell, precise clicks"),
        ("Run the decisive stress test", "worm's-eye low angle from the test side; short dolly-in with a clean cut to the contact point", "the mechanism compresses, flexes or redirects force; particles and secondary motion follow the contact", "6.5-9.0s", "rising tension, impact transient, debris or air rush"),
        ("Payoff and reaction", "wide three-quarter rear orbit rising to eye level; smooth pull-back reveals the complete set and character reactions", "the successful prop settles; Kiggy celebrates, rival reacts, authority changes expression", "9.0-12.0s", "release hit, warm musical resolve, crowd reaction"),
    ]
    shot_worlds = [
        ("impact reveal", "camera-near foreground framing from a real location-specific object; open midground around the hero prop; far landmarks remain visible above the horizon", "foreground edge detail, hero prop contact surface, distinct distant landmark silhouettes", "tight controlled push-in; no decorative signs or floating panels"),
        ("failed attempt", "same location geography from a side-on angle; show the actual surface the rival stands on and the structure behind the mechanism", "foreground floor texture, midground rival and mechanism, far architecture with scale cues", "lateral track reveals the force path; keep the complete mechanism in frame"),
        ("hidden mechanism", "overhead or steep three-quarter view that exposes the mechanism interior while retaining enough surrounding location to establish place", "near camera framing edge, exposed internal mechanism in midground, recognizable far-location anchor", "slow 20-degree orbit and focus attention on the working feature"),
        ("stress test", "low test-side angle with a strong ground plane and visible contact point; preserve the same location's spatial orientation", "foreground contact debris, midground stress-test rig, distant structural silhouettes", "short dolly-in synchronized to compression and recoil"),
        ("payoff", "wide three-quarter view that reconnects the hero prop, characters and the established location in one readable composition", "foreground environmental frame, full midground set, far skyline or landscape depth", "smooth pull-back; finish on a clean reaction and loop-friendly visual echo"),
    ]
    shots = []
    for idx, (visual, camera, action, timing, sfx) in enumerate(shot_templates, start=1):
        world_beat, depth_plan, landmarks, camera_rule = shot_worlds[idx - 1]
        shot_bg = {
            **base_bg,
            "description": f"{base_bg['description']} Shot {idx} is the {world_beat} view of the SAME coherent {setting} location. Build visible foreground, midground and far-background geometry; this is not a flat backdrop.",
            "depth_layers_and_details": [depth_plan, landmarks, f"Ground plane: {base_bg['materials_and_textures'][0]} with visible texture, bevelled edges and grounded contact shadows.", f"Camera composition: {camera_rule}"],
            "architecture_and_landmarks": [f"Keep the same recognizable {setting} landmarks and spatial geography across adjacent shots; change only the camera-visible side and framing.", "Show at least two location-specific structures with real scale cues; no generic cubes or floating signage."],
            "environmental_motion": [*base_bg["environmental_motion"], "Animate only motivated environmental elements visible from this camera angle; water, foliage, cloth or machinery must have a clear physical cause and subtle bounded motion."],
        }
        chars = [character({"role": "hero", "name": "Kiggy"}, "Kiggy")]
        if idx in (1, 2, 4, 5):
            chars.append(character(rival, "Rival"))
        if idx in (2, 5):
            chars.append(character(authority, "Authority"))
        if idx == 5:
            chars.append(character(crowd, "Crowd"))
        obj = {
            "asset_id": f"hero-{prop_id}",
            "name": name,
            "asset_type": "hero_mechanism",
            "shape_and_details": geometry,
            "geometry_and_construction": "Model as connected bevelled 3D subassemblies with real thickness, visible joints, attachment points and a readable front/back orientation. Avoid a single flat box or decal.",
            "colors": ["#D5D9DE", "#66717E", "#C78A4C"],
            "style": "high-detail procedural 3D hero prop built with google/three-live parametric kits (third_party/google-three-live/three-live/src/kit-*.ts)",
            "materials_and_textures": [material],
            "surface_microdetail": micro,
            "wear_and_damage": "Wear is localized to contact edges and high-stress zones; show fine scratches, chips and dirt only where physically plausible.",
            "optics_and_reflections": "Use broad soft reflections from the key light and a restrained cool rim; transparent surfaces must show a real scene reflection and visible depth.",
            "interaction_mechanics": "All moving parts have explicit pivots, clear contact surfaces and visible constraints; preserve the correct direction of force and attachment.",
            "scale_and_position": "Hero prop is approximately 0.5-1.2 m relative to Kiggy; keep it large enough to read in vertical 9:16 and do not crop the critical mechanism.",
            "condition_or_motion": action,
            "animation": action,
        }
        shots.append({
            "shot": idx, "timestamp": timing, "visual": f"{visual}. {action}.",
            "xray_or_cue": _txt(topic.get("hidden_mechanism") or topic.get("weird_rule") or topic.get("looks_wrong")),
            "camera": camera, "kiggy_mood": ["shock", "curiosity", "focus", "determination", "delight"][idx - 1],
            "npc_reactions": "Readable, individually timed reaction; no frozen crowd.",
            "asset_count": 1 + len(chars) + 1,
            "animation": {"beats": [
                {
                    "time": "opening third of shot", "subject_asset_id": "character-hero",
                    "start_pose": "neutral anticipation", "end_pose": "weight shifts toward the action",
                    "movement": "Kiggy turns to inspect the mechanism and prepares the next action",
                    "duration_and_easing": "slow anticipation over the first third; smooth ease-in",
                    "secondary_motion": "head and hands settle after the turn; feet stay grounded",
                    "physics_and_contact": "preserve balance and contact with the floor",
                    "camera_sync": "begin with the authored camera move, keep the subject readable",
                    "sound_cue": "quiet cloth rustle and a light mechanical tick"
                },
                {
                    "time": "middle third of shot", "subject_asset_id": f"hero-{prop_id}",
                    "start_pose": "pre-action pose", "end_pose": "decisive action pose",
                    "movement": action, "duration_and_easing": "quick readable action with ease-in, fast central movement and controlled ease-out",
                    "secondary_motion": "subtle follow-through in straps, chain links, loose parts and character limbs where applicable",
                    "physics_and_contact": "show contact, compression, rebound, friction or fluid response; no teleporting parts",
                    "camera_sync": camera, "sound_cue": sfx
                },
                {
                    "time": "final third of shot", "subject_asset_id": "character-hero",
                    "start_pose": "action completed", "end_pose": "clear reaction and held payoff pose",
                    "movement": "Kiggy points out the result while the rival recoils or reacts and the prop settles",
                    "duration_and_easing": "follow-through then a short stable hold; ease-out",
                    "secondary_motion": "loose pieces and clothing finish settling; no perpetual idle wobble",
                    "physics_and_contact": "all moving pieces come to rest with believable damping",
                    "camera_sync": "finish on a readable reaction angle",
                    "sound_cue": "short payoff accent followed by a clean reaction beat"
                }
            ]},
            "sound_design": {"ambience": f"subtle {setting} room tone", "foley": [sfx], "impact_sfx": [sfx], "music_change": "build tension into a short payoff accent"},
            "asset_specifications": {"background": shot_bg, "characters": chars, "objects": [obj]},
        })
    return shots


def enrich_shots_with_fallback(
    raw_shots: object, topic: dict, cast: list[dict], scene_assets: dict, backdrop: str
) -> list[dict]:
    """Fill missing per-shot assets/animation while preserving model-authored detail."""
    fallback = build_fallback_shots(topic, cast, scene_assets, backdrop)
    if isinstance(raw_shots, list) and raw_shots:
        shots = raw_shots[:5]
        while len(shots) < 5:
            shots.append(fallback[len(shots)])
    else:
        shots = fallback
    enriched: list[dict] = []
    for index, raw in enumerate(shots):
        if not isinstance(raw, dict):
            continue
        base = fallback[index % len(fallback)]
        shot = dict(raw)
        shot.setdefault("shot", index + 1)
        shot.setdefault("timestamp", base["timestamp"])
        shot.setdefault("visual", base["visual"])
        shot.setdefault("camera", base["camera"])
        shot.setdefault("xray_or_cue", base["xray_or_cue"])
        shot.setdefault("kiggy_mood", base["kiggy_mood"])
        shot.setdefault("npc_reactions", base["npc_reactions"])
        animation = shot.get("animation")
        authored_beats = animation.get("beats") if isinstance(animation, dict) else None
        if not isinstance(authored_beats, list):
            shot["animation"] = base["animation"]
        elif len(authored_beats) < 2:
            shot["animation"] = {"beats": authored_beats + base["animation"]["beats"][len(authored_beats):]}
        shot.setdefault("sound_design", base["sound_design"])
        spec = shot.get("asset_specifications")
        if not isinstance(spec, dict):
            spec = {}
        base_spec = base["asset_specifications"]
        for key in ("background", "characters", "objects"):
            if not spec.get(key):
                spec[key] = base_spec[key]
        # Complete weak background briefs with renderer-readable, shot-specific layers.
        bg = spec.get("background")
        fallback_bg = base_spec["background"]
        if not isinstance(bg, dict):
            bg = dict(fallback_bg)
        else:
            bg = dict(bg)
            for field in ("description", "style", "lighting", "materials_and_textures", "dominant_colors"):
                if not bg.get(field):
                    bg[field] = fallback_bg[field]
            for field in ("depth_layers_and_details", "architecture_and_landmarks", "environmental_motion"):
                authored = bg.get(field) if isinstance(bg.get(field), list) else []
                if len(authored) < 2:
                    bg[field] = [*authored, *fallback_bg[field]][:4]
        spec["background"] = bg
        # Every character needs an actionable, readable pose and a grounded articulated rig.
        for char in spec.get("characters") or []:
            if isinstance(char, dict):
                char.setdefault("pose_and_expression", "Use a distinct, readable action pose tied to this shot's beat; show hands, face and body direction clearly.")
                char.setdefault("screen_position", "Keep the full head, hands and feet inside the 9:16 safe frame; preserve clear separation from the hero prop.")
                char.setdefault("rig_and_animation", "Articulate torso, head, shoulders, elbows, wrists, hips, knees and ankles; use anticipation, a clear action, follow-through and a grounded settle.")
        shot["asset_specifications"] = spec
        asset_count = shot.get("asset_count")
        actual_count = 1 + len(spec.get("characters") or []) + len(spec.get("objects") or [])
        shot["asset_count"] = max(actual_count, asset_count if isinstance(asset_count, int) else 0)
        for obj_index, obj in enumerate(spec.get("objects") or [], start=1):
            if isinstance(obj, dict):
                obj.setdefault("asset_id", f"shot-{index + 1:02d}-object-{obj_index:02d}")
                obj.setdefault("geometry_and_construction", "Distinct bevelled 3D subassemblies with visible joints, thickness and attachment points.")
                obj.setdefault("surface_microdetail", "Material-specific grain, pores, fine scratches, edge wear and physically localized defects.")
                obj.setdefault("wear_and_damage", "Localized wear at contact edges and stressed joints.")
                obj.setdefault("optics_and_reflections", "Reflections follow the scene key light and the object's actual surface orientation.")
                obj.setdefault("interaction_mechanics", "Moving parts use explicit pivots and physically plausible contact.")
                obj.setdefault("animation", "Use the shot animation beat; static objects remain still.")
        for char_index, char in enumerate(spec.get("characters") or [], start=1):
            if isinstance(char, dict):
                char.setdefault("asset_id", f"character-{char_index:02d}")
                char.setdefault("rig_and_animation", "Use articulated torso, head, shoulder, elbow, wrist, hip, knee and ankle pivots with anticipation, follow-through and grounded feet.")
        enriched.append(shot)
    return enriched


def build_prompt(
    topic: dict,
    brand: dict,
    skill_excerpt: str,
    channel_skill: str = "",
    avoid_topics: list[dict] | None = None,
    theme: dict | None = None,
    mode: str = "short",
    default_cast: list[dict] | None = None,
    track: str = "physics",
    storytelling_style: dict | None = None,
    production_skill: str = "",
) -> str:
    avoid_summary = [
        {"id": t.get("id"), "title": t.get("title"), "story_type": t.get("story_type"), "hook_formula": t.get("hook_formula")}
        for t in (avoid_topics or [])[:14]
        if t.get("id") != topic.get("id")
    ]
    theme_summary = {k: v for k, v in (theme or {}).items() if k in ("id", "label", "accent")}
    style_block = _format_style_block(storytelling_style)
    cast_seed = default_cast or build_default_cast(topic)
    if mode == "longform":
        target_spec = "90-110s multi-stage walkthrough (~300-360 spoken words, 3 escalating tests before the final reveal)"
    else:
        target_spec = "55-65s vertical Short (~165-195 spoken words, calibrated to Edge TTS en-US-AndrewNeural --rate=+12%)"
    if track == "weird_rules":
        tone = str(topic.get("tone") or "comedy").lower()
        mood = pick_music_mood(topic, track)
        wr_spec = "75-120s (1-2 min) full vertical story (~260-390 spoken words, calibrated to Edge TTS en-US-AndrewNeural --rate=+12%)"
        return f"""You are the Head Storyteller for {brand.get('channel', {}).get('name', 'Wiggy Kiwi')} ({brand.get('channel', {}).get('handle', '@wiggykiwi')}) —
Track 2: **"Weird Rules"** (fictional 1-2 minute high-concept stories spanning comedy, emotional, bittersweet, horror, and thriller tones) starring the EXACT SAME recurring hero **Kiggy** as the Real Physics track.

EPISODE MODE: {wr_spec}
TARGET TONE: {tone} | DEFAULT MUSIC MOOD: {mood}

# HIGH-RETENTION OPENING CONTRACT (MANDATORY)
- Return "opening_hook" as the exact first spoken sentence of "narration_plain"; keep it to 12 words or fewer.
- Start inside an active conflict or an immediate consequence. The first 5-7 words must make the viewer ask what happens next.
- No greetings, introductory framing, definitions, or backstory before the hook. Reveal context after the hook.
- **Pacing target:** after the first conflict, add a new consequence, action, clue, reaction, or reversal every 2-3 seconds. Cut exposition that does not change what the viewer understands or expects.

# STORY QUALITY GATE — WRITE A STORY, NOT A CHECKLIST
- Before drafting, silently invent three genuinely different rule premises and choose the strongest by originality, visual clarity, emotional stakes, and a payoff that can be understood instantly. Do not output the discarded ideas.
- Build one causal chain: rule → character goal → first mistake → escalating cost → overlooked clue → difficult choice → consequence. Every beat must cause the next; remove events that could be rearranged without changing the story.
- Give Kiggy a concrete personal objective and a relationship at risk. The rival must pursue a believable opposing objective, not merely mock Kiggy. The authority must enforce or challenge the rule for a reason that affects the outcome.
- Make the rule demonstrable in a single visible action. State its boundary and price clearly; never rely on unexplained magic, vague "the town punished him" narration, or a twist that changes the rule retroactively.
- Make the three escalation beats structurally different: (1) a reasonable attempt fails for a visible reason, (2) a workaround creates a worse cost, (3) a new piece of evidence closes the obvious escape route. Do not repeat the same failure with different props.
- The solution must be prepared by an earlier clue. Kiggy should actively choose it, and the choice should carry a cost, risk, or emotional trade-off. The ending must show the consequence rather than explain the moral.
- Keep dialogue character-specific and short. Avoid generic lines such as "What's happening?", "We have to stop this", and "I have an idea" unless the line is made specific by the immediate action.
- Read the narration aloud mentally: use plain conversational English, concrete nouns, active verbs, and varied sentence lengths. Replace abstract exposition with something a viewer can picture.
- Do not pad to reach the word target. If the causal story cannot sustain the required length, reject the premise and invent a stronger one.
- Final self-review: can a viewer explain the rule, the danger, Kiggy's mistake, the hidden clue, and why the solution works after one watch? If not, rewrite before returning JSON.

# DYNAMIC STORYTELLING STYLE (ANTI-REPETITION LENS)
{style_block or '- Choose a fresh narrative lens distinct from recent episodes.'}

# REFERENCE GUIDELINE (TONE, STRUCTURE & PACING ONLY — ZERO PLOT REPETITION!)
{WEIRD_RULES_REFERENCE_GUIDELINE}

# WEIRD RULES STORYTELLING BLUEPRINT — BASEPLATE-INSPIRED RHYTHM, ORIGINAL IDEAS
Build a highly watchable fictional micro-drama around ONE strange rule that feels instantly understandable and then becomes increasingly dangerous, costly, awkward, or emotionally complicated. Use the pacing grammar below as inspiration only; do not imitate any specific Baseplate video, plot, wording, character, setting, prop, or signature twist.

1. **Conflict in the first 1.5 seconds (NON-NEGOTIABLE):** The first spoken sentence must already contain an active problem, confrontation, impossible consequence, urgent demand, or a character breaking the rule. The viewer should understand what is going wrong before 1.5 seconds have elapsed. No greetings, slow establishing exposition, generic "In this world..." throat-clearing, definitions, or setup before the conflict. Reveal the rule naturally inside that opening conflict or the immediate next line.
2. **Invent a genuinely out-of-the-box rule:** Generate a fresh rule by combining an ordinary human behavior, object, social custom, physical condition, or civic system with one unexpected consequence. Explore unusual domains beyond the familiar "can't say a word", apology limits, number counters, shadows, mirrors, names, time pauses, or generic wishes. Ask: what if a mundane thing became a binding law, traded resource, public signal, debt, physical force, or social obligation? Make the rule specific, visual, easy to repeat in one sentence, and capable of producing several different consequences. It must have consistent internal logic; avoid random surreal events that cannot be understood or dramatized. Reject the first obvious idea and generate a less predictable alternative.
3. **Demonstrate the rule through action, not an explanation dump:** Show at least one ordinary person suffering or adapting to it while Kiggy is already caught in the conflict. Establish the rule's boundary and cost through visible cause-and-effect. The audience should be able to predict what might happen next, but not how Kiggy will respond.
4. **Sustain and escalate tension across the whole middle:** Do not solve the problem immediately. Build a clear escalation ladder of at least three distinct attempts, complications, or consequences. Each beat must change the situation: raise the personal stakes, narrow the available choices, expose a hidden cost, turn an ally into a liability, or make the rule harder to exploit. Let pauses, reactions, reversals, and visual reveals breathe. Avoid repetitive examples that merely restate the same rule. The conflict should feel like it is tightening toward a point where Kiggy may lose something important.
5. **Make the Mayor, rival, and witnesses matter to the conflict:** The Mayor or local authority must appear or be directly involved, but must not feel like a mandatory cameo. Give the authority a personal stake or a consequential decision. Include a fresh named rival or opposing team and a reacting witness/crowd with distinct motives and concise natural dialogue. Do not use the name Bob. Avoid defaulting to a competition unless it genuinely strengthens this particular premise; vary the dramatic engine (public dispute, family obligation, rescue, deadline, investigation, bargain, community crisis, or personal dilemma).
6. **Earn a counterintuitive Kiggy solution:** Kiggy should notice a hidden implication, loophole, relationship, or cost in the rule and make a surprising choice that follows the rule's own logic. The solution must not simply cancel the rule, introduce arbitrary magic, or depend on information never shown to the audience. Foreshadow the key insight with a small earlier detail.
7. **Strict 0.4-second silence beat immediately before the decisive turn:** In "narration_directed", insert exactly one clear [pause 0.4s] immediately before the decisive reveal, choice, or twist. The music and ambience should cut to silence for that exact 0.4-second beat; no dialogue, SFX, or other audio should overlap it. Resume with the reveal/payoff. Do not place the beat at the opening or use it as a substitute for escalation. In "narration_plain", include no pause tag or stage direction; the silence is represented only in the directed version.
8. **Payoff and hard stop:** Deliver a logical, emotionally satisfying, funny, eerie, or unsettling consequence that recontextualizes the rule or Kiggy's choice. Let the characters' reactions land. End on one memorable line of fewer than 12 words; no verbal like/subscribe/comment CTA.
9. **Tone and audio:** Match the selected tone `{tone}` without forcing comedy into horror or melodrama into comedy. Use dialogue sparingly but distinctly. Let music build with the escalating stakes, thin out as the decisive moment approaches, then fully drop for the strict 0.4-second silence before the reveal. Choose the best matching "music_mood" from {list(ALLOWED_MUSIC_MOODS)}.

PACING CHECK (must pass before returning the script):
- Conflict is audible within the first 1.5 seconds.
- The rule is understandable early, but its full implications unfold through action.
- The middle contains at least three materially different escalation beats; tension keeps rising rather than resetting.
- Add a new clue, consequence, decision, or visual reversal roughly every 8-12 seconds; every beat must advance the story.
- The central solution is surprising but obeys the established rule.
- Exactly one deliberate 0.4-second full-audio silence beat occurs immediately before the decisive reveal in the directed narration.
- The final line is under 12 words and ends the story cleanly.

ANTI-REPETITION: Never reproduce or lightly reskin any reference story. Do not reuse the same rule mechanism, opening conflict, escalation sequence, loophole, emotional payoff, or ending across episodes. Treat sibling episode summaries below as exclusions, not templates.

# DAILY UNIQUENESS & VISUAL THEME
- Assigned visual theme preset: {json.dumps(theme_summary)}
- Suggested default cast seed (customize names/clothes/colors to match SELECTED TOPIC — NEVER match Kiggy's colors/hair): {json.dumps(cast_seed)}
- Do NOT mirror sibling episodes:
{json.dumps(avoid_summary, indent=2)}

# LOCKED KIGGY & NPC SEPARATION RULES
{json.dumps(brand, indent=2)}

# SELECTED WEIRD-RULE TOPIC
{json.dumps(topic, indent=2)}

# CHANNEL SCRIPT SKILL (excerpt)
{channel_skill[:2400]}

# CORE ANIMATION RULES (excerpt)
{skill_excerpt[:1400]}

# PRODUCTION QUALITY SKILLS (MIT reference excerpts)
{production_skill[:5200]}

# PROJECT COST, STYLE & AUTOMATION GUARDRAILS
- Do not recommend or invoke paid APIs, paid image generation, paid stock assets, or any new subscription. Keep the current free Edge TTS + Remotion + Three.js pipeline.
- Do not add Blender, a local 3D authoring application, a new rendering service, or a new runtime dependency.
- Build procedural geometry, material textures, parallax layers and deterministic animation inside the existing renderer. No runtime network downloads or remote HDRIs.
- Every animation value must be deterministic from the Remotion timeline; never use wall-clock time or unseeded randomness.
- Preserve the locked Kiggy master design and the existing upload/scheduler configuration.

# VIEWER ATTACHMENT & CHARACTER CONTINUITY (MANDATORY)
- Make viewers care about a person, not only a clever mechanism. Give Kiggy one clear human-readable want, fear, promise, loyalty, embarrassment, or responsibility that drives the choice in this episode.
- Let the audience see the cost through a specific relationship: a friend, rival, family member, witness, teammate, or community member must have a distinct stake and react in a way that changes the situation. Avoid generic crowd reactions.
- Keep Kiggy recognisably curious, kind-hearted, inventive and imperfect. Let him make a believable mistake, notice a small overlooked detail, and choose a solution that reveals character. Do not make him magically correct in every scene.
- Build an emotional progression (for example confidence → doubt → pressure → choice → relief/regret/wonder). Show it through face, posture, hands, eye-line and timing, not narration alone.
- Give recurring characters consistent motivations and memorable behaviour when they return. Do not force a recurring NPC into every story if it weakens the premise.
- End with a small emotional after-effect or memorable character beat, not only an explanation of how the trick works. The final moment should make viewers want to see Kiggy again.
- Keep the story understandable to a viewer who has never seen the channel. Avoid lore dumps, manipulative melodrama, random tragedy, and engagement bait.

# SCENE ISOLATION & NARRATION-DRIVEN CINEMATOGRAPHY (NON-NEGOTIABLE)
- Treat every numbered shot/scene as a newly art-directed miniature set. Give EACH scene its own unmistakably different background environment, composition/layout, dominant colour palette (valid #RRGGBB values), lighting design, and supporting prop set. Do not recycle, clone, mirror, recolour, or lightly rearrange a previous scene's background, layout, palette, or non-continuity props.
- Enforce a per-scene asset manifest: assign scene-scoped asset_ids to that scene's background, set dressing and props. Before returning JSON, compare all scenes and replace any duplicated background description, layout, palette, or supporting prop combination. Similarity must be avoided at the design level, not hidden by changing names.
- Continuity exception: a story-critical physical object (such as the same prototype) may appear in more than one scene ONLY when the narration explicitly follows that same object through time. Preserve its identity and physical condition; do not create a second copy. All other props and all environments remain scene-unique. Recurring character identity and approved character design must remain consistent; do not redesign the hero to create variety.
- Build the camera plan from the exact narration beat and physical subject. When narration first introduces, describes, tests, or reveals a prototype/mechanism, OPEN that beat on an extreme close-up or tight macro of the prototype's relevant feature. Show the actual component being discussed, with readable scale, contact points and material detail; do not begin with a default wide front-facing master shot.
- Every scene must specify a distinct camera setup AND a distinct motivated camera move (for example: macro push-in, low-angle tracking move, overhead tilt/orbit, side dolly, rack-focus-style attention shift, controlled pull-back, or brief handheld-like impact jolt). Do not repeat the same camera angle/move pattern in consecutive scenes. Camera movement must physically follow the narrated action and keep the active subject readable inside the 9:16 safe frame.
- Camera causality: show the cause before the consequence; follow hands, tools and moving parts during interaction; cut to the affected component for a mechanism explanation; widen only when spatial scale, danger, relationship or payoff genuinely requires it. Never use a wide shot merely to establish the scene if the narration is already describing a specific object or action.
- Give every scene its own motivated lighting arrangement, direction, contrast, colour temperature and shadow behaviour, tied to its unique environment and emotional beat. Do not reuse one global lighting recipe across every scene. Preserve readable faces, hands, hero props and depth; lighting variety must not obscure the action.
- Scene isolation must not break story geography or object continuity: use a new environment only when the story beat/location supports it. If the same location must persist, create a genuinely different camera-visible set zone with a distinct physical layout, palette, lighting and unique supporting props; do not pretend a small camera pan is a new scene.
- Reject any shot whose camera, lighting, background, palette or prop set could be swapped with another shot without changing the story. Each scene must have a visually specific reason to exist and must communicate the exact narrated beat at a glance.

# VISUAL WORLD & ART-DIRECTION CONTRACT (MANDATORY)
- Every shot must have a concrete, story-specific location. Describe a complete place, not a colour gradient or generic stage: foreground occluders, usable midground set, far-background landmarks, ground plane, ceiling/sky where visible, and atmospheric depth.
- The environment must visibly change when the story moves to a new location or the action demands it. Do not reuse a generic town/lab/workshop set merely because it is available.
- Describe what the camera can actually see from its chosen angle. Place major landmarks and environmental layers inside the 9:16 frame; never put all scenery behind the camera or hidden behind characters.
- No blank white/grey floor, empty cyclorama, floating text, random billboard, chalkboard, poster, UI panel or decorative lettering. In-world text/signage is forbidden unless a physical sign is essential to the plot; set show_board=true only in that case and specify its exact real-world placement and purpose.
- Use grounded contact shadows, ambient occlusion cues, material variation, bevels, edge wear, reflections where appropriate, and foreground/midground/background separation. Keep the ground material and colour appropriate to the actual location.
- Environmental motion must be specific and subtle (wind direction and response, moving water, rotating machinery, drifting dust, flickering practical lights, passing vehicles); do not animate everything at once.
- Every shot should have one dominant visual idea and one readable action. Avoid clutter, repeated generic props, and decorative assets that do not support story or mood.
- **Renderer-action compatibility is mandatory:** write each animation beat with a named subject and concrete verbs the character rig can perform (point, reveal, expose, push, pull, lift, open, close, turn, carry, grip, recoil, flinch, stumble, jump, panic, gasp, react). Do not use abstract-only directions such as "understands", "realizes", "feels tension" or "the scene becomes dramatic".
- **No repeated character posing:** Kiggy, rival and authority must each have a different role-specific pose in every shot; specify arm direction, body lean, head/eye target and facial reaction. Across five shots, show at least three distinct action families, not merely different facial expressions.
- **No generic or repeated backgrounds:** write a camera-visible, location-specific foreground/midground/far-background plan for every shot. Keep physical geography coherent when the location is unchanged, but change visible depth layers and framing with the camera. Name at least two recognizable physical landmarks; do not substitute colour gradients, abstract blocks, text boards or random props.
- **Asset completeness:** every narrated physical feature must appear on the correct prop in the correct shot. Give the hero prop a readable silhouette, real thickness, visible joints/fasteners and physically plausible contact; remove assets that do not support the current action.
- **Visual acceptance target:** compose for an honest 8.5/10 or higher across character consistency, background depth/materials, composition, narration-to-scene match, captions and polish. Never game or bypass the QA gate; if a render is weak, correct the assets and render again.

# DARK MINIMAL CINEMATIC DIRECTION — WEIRD RULES
- Use a high-contrast moody visual language for this fictional track: deep slate-blue/charcoal shadows paired with crisp sky/horizon depth, one motivated warm practical light or soft key, cool colored shadows, and a single warm danger accent. Keep silhouettes readable and layered environments clearly visible—never pitch-black #09090D voids where backgrounds disappear. Keep the world stylized 2.5D/3D and consistent with the approved Kiggy LitCard model.
- Design each scene around ONE strong physical metaphor or story-critical prop. Alternate intimate macro/close shots with wide shots that make Kiggy feel small against the environment. Keep silhouettes readable and leave negative space around the action.
- Change the visual idea every 1.8–2.5 seconds through a meaningful action, reaction, prop reveal, camera move, or scale change. Avoid static still-image backgrounds, generic empty stages, decorative boards, random signage, and unrelated floating UI.
- Use motivated slow push-ins during tension, a controlled close-up for the hidden clue, and a brief clean dark beat immediately before the decisive turn. The final composition should visually echo the opening so the ending can loop naturally.
- Keep captions, voice generation, word timing, and the existing audio pipeline unchanged. Convey the dark style through scene lighting, materials, camera composition, and physical props—not by adding a new overlay system.


# COMPREHENSIVE ASSET SPECIFICATIONS (MANDATORY FOR EVERY SHOT)
For every element visibly appearing in each scene — every character, prop/object, and background/environment — provide a detailed, render-ready visual description. Do not use vague phrases such as "normal street" or "a man"; specify the actual visible design. Treat every distinct visible prop, set dressing element, and character as an individually planned asset with a stable asset_id reused consistently across shots. State the exact asset_count per shot and list every asset; never collapse several visible objects into one vague description.

# HIGH-END ASSET BUILD SPEC (MANDATORY, ALL TOPICS)
- Objects: specify silhouette, dimensions/proportions, cross-section, topology, bevels, thickness, openings, seams, fasteners, hinges, handles, supports, internal parts, attachment points, and how parts connect. If a door, lid, panel, drawer, window, mirror, machine or mechanism appears, specify hinge side, opening direction and arc, handle position, frame depth, glass thickness, and what is visible behind it.
- Materials: name the physical material and finish for every visible surface (stone, concrete, wood species/grain, brushed/cast metal, painted metal, rubber, fabric, ceramic, glass, water, etc.). Describe microtexture, roughness, bump/normal relief, pores, grain direction, cracks, chips, scratches, dents, rust, dust, fingerprints, seams, edge wear and dirt placement. Do not describe stone as a flat grey box: give fracture lines, chipped corners, layered strata and individual pits.
- Optics: for glass, water, polished metal and mirrors, state reflection direction/source, reflection sharpness, tint, transparency, refraction/distortion and visible reflected objects. For mirrors, state exactly what is reflected and from which side; never use an empty generic reflection.
- Scale and layout: provide approximate real-world dimensions or clear character-relative scale, foreground/midground/background placement, screen position, orientation, contact points, shadow direction and safe-frame visibility.
- Animation: every visible moving object and character gets a physically readable action, start pose, end pose, direction, speed, duration, easing, secondary motion, collision/contact response and the reason it moves. Hinges rotate around their actual pivot; wheels roll around their axle; chains sag and swing link-by-link; water ripples; cloth and foliage respond to wind; impacts produce compression, recoil, particles and settling. Static objects should explicitly say static.
- Environment: describe foreground, midground and far background as separate buildable layers; name architecture, terrain, plants, machinery, sky, atmosphere and environmental motion. Specify surface materials and texture detail for each important layer, not just a color palette.
- Animation style: follow master-animated-shorts (SKILL.md, LIGHT.md, ACTING.md, LOOK_MOTION.md, NATURE.md, and references/nature/img/) with expressive ink-outlined 2.5D LitCard characters inside richly textured procedural 3D worlds built with Google three-live parametric kits (third_party/google-three-live/three-live/src/kit-*.ts). Never blocky cube avatars or photorealistic humans.
- Never invent a prop that contradicts the narration. If narration mentions a physical feature or action, the corresponding feature must be modeled and visible in the correct shot.
- Produce exactly five renderer-aligned shots. Inside each shot, provide two or three distinct timed animation beats so the story still changes visually every 2-3 seconds without creating unsupported extra scene slots.
- The first object in each shot's objects array must be the primary hero prop used by the renderer; list every additional visible prop after it. Count the background, each character and each distinct object in asset_count.
- Use valid six-digit hexadecimal strings (#RRGGBB) for every dominant_colors entry so the generated palette can drive real 3D set materials.
Inside EVERY object in the "shots" array, include:
"asset_specifications": {{
  "background": {{"description": str, "dominant_colors": [str], "style": str, "materials_and_textures": [str], "lighting": str, "depth_layers_and_details": [str], "architecture_and_landmarks": [str], "environmental_motion": [str]}},
  "characters": [{{"asset_id": str, "name_or_role": str, "appearance_and_proportions": str, "clothing_and_colors": str, "style": str, "surface_texture": str, "pose_and_expression": str, "screen_position": str, "rig_and_animation": str}}],
  "objects": [{{"asset_id": str, "name": str, "asset_type": str, "shape_and_details": str, "geometry_and_construction": str, "colors": [str], "style": str, "materials_and_textures": [str], "surface_microdetail": str, "wear_and_damage": str, "optics_and_reflections": str, "interaction_mechanics": str, "scale_and_position": str, "condition_or_motion": str, "animation": str}}]
}}
List ALL visible scene elements; use empty arrays only when none are present. Keep Kiggy's approved master-reference face, hair, proportions, outfit and exact headwear consistent in every shot; never add a leaf or alter the master design. NPCs must remain visually distinct from Kiggy. Maintain the master-animated-shorts 2.5D LitCard + nature/img + google/three-live procedural 3D look, never blocky cube avatars or photorealistic humans. Descriptions must be specific enough for an artist or renderer to reproduce the shot without guessing. Repeat shared asset details consistently across shots; only describe a change when the asset actually changes.

Return STRICT JSON with keys:
- "title": 1-3 punchy intrigue words + 1 trailing emoji, zero spoiler (e.g. "Loose Shadow 🕯️")
- "description": 1 short human hook line + concise hashtags ending with #Shorts #WeirdRules #WiggyKiwi
- "opening_hook": exact first spoken sentence from "narration_plain" (12 words or fewer)
- "tags": list of 6-10 relevant tags
- "music_mood": one of {list(ALLOWED_MUSIC_MOODS)}
- "first_comment": short punchy choice/what-would-you-do question for viewers
- "narration_plain": clean spoken script ONLY (ZERO timestamps, ZERO parenthetical visual cues, ZERO [emotion] tags, ZERO verbal CTA). MUST be 200-245 spoken words (hard minimum 180 words; maximum 280 words—tight, crisp storytelling with zero filler so the Short lands cleanly around 70-85 seconds).
- "narration_directed": same script with inline [emotion] and [pause 0.4s] direction
- "uniqueness_fingerprint": {{"setting": str, "authority": str, "rival": str, "wager_or_stakes": str, "tone": str, "hook_formula": str}}
- "npc_cast": array of EXACTLY 3 objects in order [authority, rival, crowd], each with:
  {{"role": "authority"|"rival"|"crowd", "name": str, "outfit": one of {list(ALLOWED_NPC_OUTFITS)}, "hat": one of {list(ALLOWED_NPC_HATS)}, "coat": "#RRGGBB", "trousers": "#RRGGBB", "accent": "#RRGGBB", "glasses": bool, "mustache": bool, "prop": one of {list(ALLOWED_NPC_PROPS)}}}
  (NEVER use #F5D245, #1E6B38, #92C96B, or #83BE3F for any NPC!)
- "signs": object with "show_board": bool (default false; true ONLY when a physical sign is essential to the plot), plus short UPPERCASE strings (max 14 chars each) for in-world boards & plaques:
  {{"show_board": bool, "board_title": str, "s3_title": str, "s3_sub": str, "s4_title": str, "s4_sub": str, "ep_label": str, "ep_sub": str, "next_label": str, "next_sub": str}}
- "backdrop": one of ["town", "track", "harbor", "airport", "city", "highway", "castle"] matching the setting
# AUTOMATED VISUAL-QA PASS STANDARD (MUST BE VISIBLE IN THE FINAL RENDER)
The finished frames are assessed against six categories: character consistency, background quality, composition, scene/story match, caption quality, and visual polish. Design every shot to satisfy all six:
- CHARACTER CONSISTENCY: Kiggy must retain the same master-reference face, hair/headwear silhouette, body proportions, jacket, shirt, trousers and shoes in all five shots. Do not redesign him between shots. Keep face and hands visible during important actions; use the same stable asset_id for Kiggy in every shot.
- BACKGROUND QUALITY: never use an empty gradient, flat colour plane, generic blurred image, repeated interchangeable backdrop, or text-board as the main environment. Build a topic-specific miniature 3D location with foreground, midground and far-background geometry, recognisable landmarks, material detail, atmospheric depth and motivated lighting. Each shot must show a meaningful change in location detail, camera position or environmental state.
- COMPOSITION: keep Kiggy and the active hero prop large enough to read on a phone. Keep the full action, hands and contact point inside the 9:16 safe frame. Do not hide the mechanism behind the character, crop the head/feet accidentally, or place important details under captions. Give the main subject clear visual priority.
- SCENE/STORY MATCH: every visible object, character pose, background feature and camera choice must directly support the exact narration beat. Show the physical cause before the consequence and show the consequence clearly. Do not add unrelated signs, props, scenery or decorative text.
- CAPTION QUALITY: use short phrase groups, consistent typography and strong contrast; keep captions within the central safe area and away from faces, hands and the hero prop. Avoid single-word flicker, excessive line length and punctuation clutter.
- VISUAL POLISH: follow master-animated-shorts/references/light-kit/LIGHT.md and references/nature/img/ with Google three-live parametric kit geometry (third_party/google-three-live/), rich surface textures, contact shadows, warm key + blue-violet shadow fill + rim crescents, layered depth and clean silhouettes. No blocky cube avatars, visibly intersecting geometry, floating props, or unmotivated lighting.
- MOTION MUST BE DESIGNED, NOT IMPLIED: every shot needs visible primary character/prop movement plus at least one appropriate secondary motion (cloth, foliage, water, dust, machinery, particles or crowd reaction). Specify start/end poses, easing, contact, recoil and settling. Do not claim a still contact sheet proves smooth motion.
- SELF-CHECK BEFORE RETURNING JSON: mentally score all six categories from 0-10. Rewrite weak shot descriptions until each category would plausibly score at least 8. Never sacrifice story accuracy or character identity to add visual decoration.

# FAST, FILMIC PACING + FULL CAMERA COVERAGE (MANDATORY)
- Keep the opening conflict immediate. After the hook, introduce a meaningful visual/story change every 2-3 seconds: new action, reaction, reveal, prop interaction, consequence, or location detail. Remove repeated explanations and filler; keep narration punchy and easy to follow.
- The narrator should sound energetic, clear, confident, and conversational. Use short-to-medium sentences, active verbs, varied sentence lengths, and intentional brief pauses only before a reveal or impact. Do not cram words so tightly that comprehension suffers.
- Every shot's "camera" field must specify BOTH framing and angle, plus movement and subject. Rotate deliberately across the sequence; do not repeat the same front-facing eye-level shot.
- Use a broad cinematic vocabulary where motivated by the action: extreme wide/establishing, wide, full-body, medium, medium-close, close-up, extreme close-up/macro; eye-level, high-angle, bird's-eye/top-down, overhead, low-angle, worm's-eye/floor-level; left and right profile, three-quarter front, three-quarter rear, rear/behind-the-character, over-the-shoulder, POV/subjective, reverse angle, two-shot, insert/detail, Dutch tilt, tracking side-on, orbit/arc, crane up/down, tilt up/down, pan left/right, dolly/push-in/pull-out, rack-focus-style attention shift, and controlled whip-pan only for a motivated transition.
- Treat camera direction as visual storytelling, not a checklist: use elevated three-quarter angles for layout, macro only when the mechanism fills the frame, low angle for scale, over-shoulder/POV for discovery, profile for movement, reverse for reactions, and wide shots to re-establish geography. Avoid vertical 90-degree top-down views unless the layout itself is the subject; keep faces, hero props and environmental depth readable.
- Within a single shot, specify ONE camera angle/framing and one smooth primary move. Do not write a sequence of different angles (for example, 'overhead then macro') inside one shot; use a new shot for a new angle. Avoid chaotic spins, random shake, or motion sickness. Keep the hero prop, faces and location readable throughout.
- Keep vertical 9:16 composition readable: hero face, hands, and key prop stay inside safe framing; preserve foreground/midground/background separation and leave caption-safe space.
- Each shot must explicitly mention camera height, side/orientation, framing, movement direction/speed, and focus target. Make all camera choices different across adjacent shots unless a deliberate match cut is explained.

- "shots": array of exactly 5 objects with {{"shot": int, "timestamp": str, "visual": str, "xray_or_cue": str, "camera": str, "kiggy_mood": str, "npc_reactions": str, "asset_count": int, "animation": {{"beats": [{{"time": str, "subject_asset_id": str, "start_pose": str, "end_pose": str, "movement": str, "duration_and_easing": str, "secondary_motion": str, "physics_and_contact": str, "camera_sync": str, "sound_cue": str}}]}}, "sound_design": {{"ambience": str, "foley": [str], "impact_sfx": [str], "music_change": str}}, "asset_specifications": {{"background": object, "characters": array, "objects": array}}}}
- "honesty_note": list clearly stating this is an imagined fictional Weird Rules scenario separate from Real Physics topics
- "ro_studio_lua_notes": concise scene & camera spec
"""
    return f"""You are the Head Storyteller for {brand.get('channel', {}).get('name', 'Wiggy Kiwi')} ({brand.get('channel', {}).get('handle', '@wiggykiwi')}) —
series "Looks Stupid. Works." starring the exact same recurring hero **Kiggy** and the exact same fast, curious, friendly human narrator voice.

EPISODE MODE: {target_spec}

# HIGH-RETENTION OPENING CONTRACT (MANDATORY)
- Return "opening_hook" as the exact first spoken sentence of "narration_plain"; keep it to 12 words or fewer.
- Start with an active failure, confrontation, impossible result, or urgent consequence—not a topic introduction.
- Put the conflict in the first 5-7 words; give viewers a clear unanswered question before any explanation.

# DYNAMIC STORYTELLING STYLE (ANTI-REPETITION LENS)
{style_block or '- Choose a fresh narrative lens distinct from recent episodes.'}

# GOLD-STANDARD STORYTELLING BLUEPRINT — TWO STORY ENGINES
Choose ONE primary structure below based on the selected real-physics topic. Do not mechanically combine them. Both must feel like a vivid, human story with a clear objective, escalating pressure, visible cause-and-effect, and a satisfying physics-led payoff. The physics must be real and accurately explained; fictional characters, dialogue, stakes, and staging may be dramatized.

## STRUCTURE A — COMPETITION & PHYSICS
Use when the topic naturally supports two people, teams, designs, or methods trying to achieve the same measurable goal.
1. **One shared goal, two different methods:** Establish a direct contest between Kiggy and a fresh rival. Both must solve the exact same problem or reach the same objective, but their approaches must be meaningfully different. Make the objective and stakes concrete (safety, a deadline, a contract, a record, a rescue, or public trust).
2. **Show both approaches clearly:** Let the rival choose the conventional, polished, or intuitive method; Kiggy chooses a counterintuitive method grounded in the selected topic's actual physics. Neither method should be a straw man: explain why each initially seems plausible.
3. **Escalating stress test:** Build anticipation toward a fair, visible test that applies the relevant physical force or condition (load, pressure, airflow, vibration, impact, heat, water, friction, or another topic-appropriate factor). Raise the intensity in stages and show the consequences building. The test—not an arbitrary judge's preference—must determine which method succeeds.
4. **Physics decides the winner:** Reveal the result through observable cause and effect. Explain the real physical principle in plain language and connect it directly to what the viewer just saw. The rival may fail, adapt, or concede, but the outcome must follow the science rather than luck.
5. **Human payoff:** Give the authority and crowd distinct reactions, let Kiggy's success feel earned, and end with a memorable hard-stop line under 12 words.

## STRUCTURE B — CONSTRAINT LOOP & UNEXPECTED PHYSICS SOLUTION
Use when the topic is better expressed as a trapped problem than as a fair contest.
1. **An unbreakable constraint or strict deadline:** Put Kiggy inside a clearly defined physical limit or ticking deadline. Make the boundary concrete and unavoidable (for example, a maximum space, fixed material, limited force, one-way flow, immovable load, narrow opening, fixed temperature, or a deadline before a real consequence). State what happens if the constraint is not overcome.
2. **Conventional fixes fail for specific reasons:** Show at least two sensible, distinct attempts that fail because of the established constraint. Each failure must teach the audience something about the problem; do not repeat the same failed attempt with cosmetic changes.
3. **Close the trap progressively:** Add pressure as time, space, resources, or safe options run out. Make the viewer feel that the obvious solutions are exhausted. Keep the physical rules consistent; do not secretly relax the constraint.
4. **Reverse-use a hidden physical principle:** Kiggy notices an overlooked property, force, geometry, material behavior, or side effect and uses it in an unexpected direction. The solution should feel out-of-the-box but inevitable in hindsight. It must work within the original constraint, not bypass it with magic, coincidence, a new tool, or an unintroduced fact.
5. **Prove and explain the solution:** Demonstrate the key action visually, show why it works, and name the real physical principle once in simple language. Include one everyday analogy that makes the mechanism intuitive without replacing the actual explanation.
6. **Human payoff:** Let the authority, rival, or witnesses react naturally to the reversal. End with a concise, satisfying hard-stop line under 12 words.

## SHARED STORY AND PACING RULES
1. **Immediate human stakes:** Start with the problem, contest, or deadline—not a generic introduction. Give viewers a reason to care within the opening moments. Avoid robotic hype language such as "unleash", "fascinating", "revolutionize", "in a world where", or "buckle up".
2. **Fresh cast and motives:** Introduce a fresh named rival or opposing team when the chosen structure needs one, plus an authority figure and reacting witnesses when useful. Never use the name "Bob". Do not force a Mayor or competition into a premise where it does not belong.
3. **Escalation, not repetition:** Each story beat must change the situation, increase the stakes, reveal a new consequence, or narrow the available choices. Avoid padding the middle with repeated demonstrations of the same fact.
4. **Fair, topic-specific stress:** Make the decisive test understandable and visually legible. The relevant physical principle must genuinely explain the outcome; do not invent fake science or overstate certainty.
5. **0.4s silence beat:** In "narration_directed", include exactly one [pause 0.4s] immediately before the decisive result, reveal, or counterintuitive move. The music and ambience must fully cut out for that beat; no dialogue or SFX may overlap. In "narration_plain", include no pause tag or stage direction. Do not use the silence as a substitute for building tension.
6. **Everyday explanation:** After the reveal, explain the real concept plainly and use one simple analogy a 10-year-old can picture. Name the physical principle once. Keep the analogy accurate.
7. **Earned ending:** End on a punchy line of fewer than 12 words. No verbal like/subscribe/comment CTA in "narration_plain".
8. **Human comment hook:** Use "first_comment" to invite viewers to suggest a real-world problem, strange design, or physics challenge for Kiggy to test next.

Before returning, verify that exactly one primary structure is clearly driving the episode; its beats are present; the physical constraint or shared objective is unambiguous; the stress test is fair; and the outcome is caused by the stated physics. Keep attention moving with a new clue, consequence, decision, or visual reversal roughly every 8-12 seconds; do not repeat a fact or delay the payoff with filler.

# DAILY UNIQUENESS & VISUAL THEME
- Assigned visual theme preset: {json.dumps(theme_summary)}
- Suggested default cast seed (customize names/clothes/colors to match SELECTED TOPIC — NEVER match Kiggy's colors/hair): {json.dumps(cast_seed)}
- Do NOT mirror the hooks or setups of sibling episodes:
{json.dumps(avoid_summary, indent=2)}

# LOCKED KIGGY & NPC SEPARATION RULES
{json.dumps(brand, indent=2)}

# SELECTED TOPIC
{json.dumps(topic, indent=2)}

# CHANNEL SCRIPT SKILL (excerpt)
{channel_skill[:3200]}

# CORE ANIMATION RULES (excerpt)
{skill_excerpt[:1800]}

# PRODUCTION QUALITY SKILLS (MIT reference excerpts)
{production_skill[:5200]}

# PROJECT COST, STYLE & AUTOMATION GUARDRAILS
- Do not recommend or invoke paid APIs, paid image generation, paid stock assets, or any new subscription. Keep the current free Edge TTS + Remotion + Three.js pipeline.
- Do not add Blender, a local 3D authoring application, a new rendering service, or a new runtime dependency.
- Build procedural geometry, material textures, parallax layers and deterministic animation inside the existing renderer. No runtime network downloads or remote HDRIs.
- Every animation value must be deterministic from the Remotion timeline; never use wall-clock time or unseeded randomness.
- Preserve the locked Kiggy master design and the existing upload/scheduler configuration.

# VIEWER ATTACHMENT & CHARACTER CONTINUITY (MANDATORY)
- Give Kiggy a clear human-readable want, fear, promise, loyalty, embarrassment, or responsibility that drives the episode; the clever mechanism alone is not the emotional story.
- Give at least one other character a specific personal stake. Their reaction or decision must change what Kiggy can do; avoid interchangeable crowd reactions.
- Let Kiggy be curious, kind-hearted, inventive and imperfect. Show a believable mistake, a clue he notices, and a choice that reveals character.
- Build an emotional progression (confidence → doubt → pressure → choice → relief, regret or wonder) through facial expression, posture, hands, eye-line and timing.
- End with a small character after-effect that makes viewers want to see Kiggy again, not only a technical explanation.
- Keep each episode accessible to first-time viewers. No lore dump, forced melodrama, or engagement bait.

# SCENE ISOLATION & NARRATION-DRIVEN CINEMATOGRAPHY (NON-NEGOTIABLE)
- Treat every numbered shot/scene as a newly art-directed miniature set. Give EACH scene its own unmistakably different background environment, composition/layout, dominant colour palette (valid #RRGGBB values), lighting design, and supporting prop set. Do not recycle, clone, mirror, recolour, or lightly rearrange a previous scene's background, layout, palette, or non-continuity props.
- Enforce a per-scene asset manifest: assign scene-scoped asset_ids to that scene's background, set dressing and props. Before returning JSON, compare all scenes and replace any duplicated background description, layout, palette, or supporting prop combination. Similarity must be avoided at the design level, not hidden by changing names.
- Continuity exception: a story-critical physical object (such as the same prototype) may appear in more than one scene ONLY when the narration explicitly follows that same object through time. Preserve its identity and physical condition; do not create a second copy. All other props and all environments remain scene-unique. Recurring character identity and approved character design must remain consistent; do not redesign the hero to create variety.
- Build the camera plan from the exact narration beat and physical subject. When narration first introduces, describes, tests, or reveals a prototype/mechanism, OPEN that beat on an extreme close-up or tight macro of the prototype's relevant feature. Show the actual component being discussed, with readable scale, contact points and material detail; do not begin with a default wide front-facing master shot.
- Every scene must specify a distinct camera setup AND a distinct motivated camera move (for example: macro push-in, low-angle tracking move, overhead tilt/orbit, side dolly, rack-focus-style attention shift, controlled pull-back, or brief handheld-like impact jolt). Do not repeat the same camera angle/move pattern in consecutive scenes. Camera movement must physically follow the narrated action and keep the active subject readable inside the 9:16 safe frame.
- Camera causality: show the cause before the consequence; follow hands, tools and moving parts during interaction; cut to the affected component for a mechanism explanation; widen only when spatial scale, danger, relationship or payoff genuinely requires it. Never use a wide shot merely to establish the scene if the narration is already describing a specific object or action.
- Give every scene its own motivated lighting arrangement, direction, contrast, colour temperature and shadow behaviour, tied to its unique environment and emotional beat. Do not reuse one global lighting recipe across every scene. Preserve readable faces, hands, hero props and depth; lighting variety must not obscure the action.
- Scene isolation must not break story geography or object continuity: use a new environment only when the story beat/location supports it. If the same location must persist, create a genuinely different camera-visible set zone with a distinct physical layout, palette, lighting and unique supporting props; do not pretend a small camera pan is a new scene.
- Reject any shot whose camera, lighting, background, palette or prop set could be swapped with another shot without changing the story. Each scene must have a visually specific reason to exist and must communicate the exact narrated beat at a glance.

# VISUAL WORLD & ART-DIRECTION CONTRACT (MANDATORY)
- Every shot needs a concrete story-specific place, not a generic stage: foreground framing, usable midground set, far-background landmarks, a grounded floor, and visible sky/ceiling where appropriate.
- Describe the actual camera-visible view. Keep landmarks inside the 9:16 frame and preserve foreground/midground/background separation.
- No blank white/grey floor, empty cyclorama, floating text, random billboard, chalkboard, poster, UI panel or decorative lettering. Set signs.show_board=true only when a physical sign is essential to the plot; otherwise false.
- Match ground colour/material to the location. Use contact shadows, ambient occlusion, bevels, localized wear, believable reflections and atmospheric perspective.
- Animate only motivated environmental elements: wind response, moving water, rotating machinery, drifting dust, practical lights or passing vehicles. Avoid random perpetual motion.
- Each shot needs one dominant visual idea and one readable action. Do not add clutter or props that do not support story, character or mood.

# MASTER ANIMATED SHORTS DIRECTION — REAL PHYSICS
- Choose the story structure that best fits the topic from the Master Animated Shorts types A–E: ridiculed genius, inside the system, weird recipe, escalating trickster, or build chain. Do not force Build Chain when the topic cannot support a causal chain of real problems and visible fixes.
- Open on the strange physical result or active failure; move quickly into a clear hook → proof → reveal. For mechanism stories, make the proof event visually undeniable and give the reveal a wider view that explains the shape or mechanism.
- Build a real, specific location rather than a generic stage: foreground framing, an active midground where the action happens, and far-background landmarks/sky. Give every important surface a distinct physical material and texture. Avoid blank white/grey floors, empty cycloramas, random billboards, decorative text, and flat still-image backdrops.
- Use one coherent complementary palette, warm motivated key light with cooler coloured shadows, visible practical lights where appropriate, atmospheric depth, and depth of field that keeps the acting subject and proof object sharp. Shift time-of-day or colour only when the story beat motivates it.
- Keep the camera low and cinematic where useful; use a different motivated scale or angle for adjacent beats. Prefer tracking, push-ins, fly-throughs, foreground wipes, or shape-match transitions over arbitrary cuts. Every camera move must preserve the face, hands, and proof object in the vertical frame.
- Keep explanations inside the world: physical demonstrations, cutaways, cross-sections, in-world labels only when essential. No infographic cards or floating text overlays. Every spoken physical claim must have its matching object/action visible at that moment.
- All motion must have a cause and a readable finish: wind moves foliage, water ripples, machinery rotates around its axis, impacts compress and settle, and loose debris lands and stays. No random perpetual motion or idle character loops.
- Use the approved master Kiggy design exactly. Do not alter face, hair, headwear, proportions, or outfit; no leaf on the head or cap. NPCs remain visually distinct.

# COMPREHENSIVE ASSET SPECIFICATIONS (MANDATORY FOR EVERY SHOT)
For every element visibly appearing in each scene — every character, prop/object, and background/environment — provide a detailed, render-ready visual description. Do not use vague phrases such as "normal street" or "a man"; specify the actual visible design. Treat every distinct visible prop, set dressing element, and character as an individually planned asset with a stable asset_id reused consistently across shots. State the exact asset_count per shot and list every asset; never collapse several visible objects into one vague description.

# HIGH-END ASSET BUILD SPEC (MANDATORY, ALL TOPICS)
- Objects: specify silhouette, dimensions/proportions, cross-section, topology, bevels, thickness, openings, seams, fasteners, hinges, handles, supports, internal parts, attachment points, and how parts connect. If a door, lid, panel, drawer, window, mirror, machine or mechanism appears, specify hinge side, opening direction and arc, handle position, frame depth, glass thickness, and what is visible behind it.
- Materials: name the physical material and finish for every visible surface (stone, concrete, wood species/grain, brushed/cast metal, painted metal, rubber, fabric, ceramic, glass, water, etc.). Describe microtexture, roughness, bump/normal relief, pores, grain direction, cracks, chips, scratches, dents, rust, dust, fingerprints, seams, edge wear and dirt placement. Do not describe stone as a flat grey box: give fracture lines, chipped corners, layered strata and individual pits.
- Optics: for glass, water, polished metal and mirrors, state reflection direction/source, reflection sharpness, tint, transparency, refraction/distortion and visible reflected objects. For mirrors, state exactly what is reflected and from which side; never use an empty generic reflection.
- Scale and layout: provide approximate real-world dimensions or clear character-relative scale, foreground/midground/background placement, screen position, orientation, contact points, shadow direction and safe-frame visibility.
- Animation: every visible moving object and character gets a physically readable action, start pose, end pose, direction, speed, duration, easing, secondary motion, collision/contact response and the reason it moves. Hinges rotate around their actual pivot; wheels roll around their axle; chains sag and swing link-by-link; water ripples; cloth and foliage respond to wind; impacts produce compression, recoil, particles and settling. Static objects should explicitly say static.
- Environment: describe foreground, midground and far background as separate buildable layers; name architecture, terrain, plants, machinery, sky, atmosphere and environmental motion. Specify surface materials and texture detail for each important layer, not just a color palette.
- Animation style: follow master-animated-shorts (SKILL.md, LIGHT.md, ACTING.md, LOOK_MOTION.md, NATURE.md, and references/nature/img/) with expressive ink-outlined 2.5D LitCard characters inside richly textured procedural 3D worlds built with Google three-live parametric kits (third_party/google-three-live/three-live/src/kit-*.ts). Never blocky cube avatars or photorealistic humans.
- Never invent a prop that contradicts the narration. If narration mentions a physical feature or action, the corresponding feature must be modeled and visible in the correct shot.
- Produce exactly five renderer-aligned shots. Inside each shot, provide two or three distinct timed animation beats so the story still changes visually every 2-3 seconds without creating unsupported extra scene slots.
- The first object in each shot's objects array must be the primary hero prop used by the renderer; list every additional visible prop after it. Count the background, each character and each distinct object in asset_count.
- Use valid six-digit hexadecimal strings (#RRGGBB) for every dominant_colors entry so the generated palette can drive real 3D set materials.
Inside EVERY object in the "shots" array, include:
"asset_specifications": {{
  "background": {{"description": str, "dominant_colors": [str], "style": str, "materials_and_textures": [str], "lighting": str, "depth_layers_and_details": [str], "architecture_and_landmarks": [str], "environmental_motion": [str]}},
  "characters": [{{"asset_id": str, "name_or_role": str, "appearance_and_proportions": str, "clothing_and_colors": str, "style": str, "surface_texture": str, "pose_and_expression": str, "screen_position": str, "rig_and_animation": str}}],
  "objects": [{{"asset_id": str, "name": str, "asset_type": str, "shape_and_details": str, "geometry_and_construction": str, "colors": [str], "style": str, "materials_and_textures": [str], "surface_microdetail": str, "wear_and_damage": str, "optics_and_reflections": str, "interaction_mechanics": str, "scale_and_position": str, "condition_or_motion": str, "animation": str}}]
}}
List ALL visible scene elements; use empty arrays only when none are present. Keep Kiggy's approved master-reference face, hair, proportions, outfit and exact headwear consistent in every shot; never add a leaf or alter the master design. NPCs must remain visually distinct from Kiggy. Maintain the master-animated-shorts 2.5D LitCard + nature/img + google/three-live procedural 3D look, never blocky cube avatars or photorealistic humans. Descriptions must be specific enough for an artist or renderer to reproduce the shot without guessing. Repeat shared asset details consistently across shots; only describe a change when the asset actually changes.

Return STRICT JSON with keys:
- "title": 1-3 punchy intrigue words + 1 trailing emoji, zero spoiler (e.g. "Wooden Speed 🪵")
- "description": 1 short human hook line + concise hashtags ending with #Shorts #WiggyKiwi
- "opening_hook": exact first spoken sentence from "narration_plain" (12 words or fewer)
- "tags": list of 6-10 relevant tags
- "music_mood": one of {list(ALLOWED_MUSIC_MOODS)} (use "curious" for Real Physics unless a lighter/tenser tone fits better)
- "first_comment": short natural reality anchor + challenge asking viewers what weird trick/problem Kiggy should test next
- "narration_plain": clean spoken script ONLY (ZERO timestamps, ZERO parenthetical visual cues, ZERO [emotion] tags, ZERO quotes formatting tricks that confuse TTS, ZERO verbal CTA). MUST be 165-205 spoken words (hard minimum 145 words; maximum 245 words—include hook, failed test, physical mechanism proof, reveal, and crisp ending so the Short lands cleanly around 58-72 seconds).
- "narration_directed": same script with inline [emotion] and [pause 0.4s] direction
- "uniqueness_fingerprint": {{"setting": str, "authority": str, "rival": str, "wager_or_stakes": str, "everyday_analogy": str, "hook_formula": str}}
- "npc_cast": array of EXACTLY 3 objects in order [authority, rival, crowd], each with:
  {{"role": "authority"|"rival"|"crowd", "name": str, "outfit": one of {list(ALLOWED_NPC_OUTFITS)}, "hat": one of {list(ALLOWED_NPC_HATS)}, "coat": "#RRGGBB", "trousers": "#RRGGBB", "accent": "#RRGGBB", "glasses": bool, "mustache": bool, "prop": one of {list(ALLOWED_NPC_PROPS)}}}
  (NEVER use #F5D245, #1E6B38, #92C96B, or #83BE3F for any NPC!)
- "signs": object with "show_board": bool (default false; true ONLY when a physical sign is essential to the plot), plus short UPPERCASE strings (max 14 chars each) for in-world boards & plaques:
  {{"show_board": bool, "board_title": str, "board_sub": str, "s3_title": str, "s3_sub": str, "s4_title": str, "s4_sub": str, "ep_label": str, "ep_sub": str, "next_label": str, "next_sub": str}}
- "backdrop": one of ["town", "track", "harbor", "airport", "city", "highway", "castle"] matching the setting (houses/village -> "town", bridges/roads -> "highway", ships/coast -> "harbor", planes -> "airport", racing -> "track", towers -> "city", medieval -> "castle")
- "scene_assets": object choosing the matching 3D stage ground, hero prop, stress-test effect, and Kiggy's S1 tool for THIS script:
  {{"heroProp": one of {list(HERO_PROP_PRESETS)}, "groundStyle": one of {list(GROUND_STYLE_PRESETS)}, "stressFx": one of {list(STRESS_FX_PRESETS)}, "kiggyTool": one of {list(ALLOWED_KIGGY_TOOLS)}}}
# FAST, FILMIC PACING + FULL CAMERA COVERAGE (MANDATORY)
- Keep the opening conflict immediate. After the hook, introduce a meaningful visual/story change every 2-3 seconds: new action, reaction, reveal, prop interaction, consequence, or location detail. Remove repeated explanations and filler; keep narration punchy and easy to follow.
- The narrator should sound energetic, clear, confident, and conversational. Use short-to-medium sentences, active verbs, varied sentence lengths, and intentional brief pauses only before a reveal or impact. Do not cram words so tightly that comprehension suffers.
- Every shot's "camera" field must specify BOTH framing and angle, plus movement and subject. Rotate deliberately across the sequence; do not repeat the same front-facing eye-level shot.
- Use a broad cinematic vocabulary where motivated by the action: extreme wide/establishing, wide, full-body, medium, medium-close, close-up, extreme close-up/macro; eye-level, high-angle, bird's-eye/top-down, overhead, low-angle, worm's-eye/floor-level; left and right profile, three-quarter front, three-quarter rear, rear/behind-the-character, over-the-shoulder, POV/subjective, reverse angle, two-shot, insert/detail, Dutch tilt, tracking side-on, orbit/arc, crane up/down, tilt up/down, pan left/right, dolly/push-in/pull-out, rack-focus-style attention shift, and controlled whip-pan only for a motivated transition.
- Treat camera direction as visual storytelling, not a checklist: use overhead for layout/mechanism, macro for tiny prop details, low angle for scale/power, over-shoulder/POV for discovery, profile/tracking for movement, reverse angle for reactions, and wide shots to re-establish geography. Never force an angle that hides the hero prop or makes the action unreadable.
- Within a single shot, describe one smooth primary camera move; avoid simultaneous chaotic spins, random shake, or motion-sickness-inducing movement. Use fast cuts only on clear action/reaction beats; hold long enough to read the visual.
- Keep vertical 9:16 composition readable: hero face, hands, and key prop stay inside safe framing; preserve foreground/midground/background separation and leave caption-safe space.
- Each shot must explicitly mention camera height, side/orientation, framing, movement direction/speed, and focus target. Make all camera choices different across adjacent shots unless a deliberate match cut is explained.

- "shots": array of exactly 5 objects with {{"shot": int, "timestamp": str, "visual": str, "xray_or_cue": str, "camera": str, "kiggy_mood": str, "npc_reactions": str, "asset_count": int, "animation": {{"beats": [{{"time": str, "subject_asset_id": str, "start_pose": str, "end_pose": str, "movement": str, "duration_and_easing": str, "secondary_motion": str, "physics_and_contact": str, "camera_sync": str, "sound_cue": str}}]}}, "sound_design": {{"ambience": str, "foley": [str], "impact_sfx": [str], "music_change": str}}, "asset_specifications": {{"background": object, "characters": array, "objects": array}}}}
- "honesty_note": list separating real verifiable facts from dramatized Kiggy/Rival framing
- "ro_studio_lua_notes": concise scene & camera spec
"""


BACKDROP_PRESETS = ("town", "track", "harbor", "airport", "city", "highway", "castle")
GROUND_STYLE_PRESETS = ("fairway", "asphalt", "dock", "runway", "plaza", "cobble", "street")
STRESS_FX_PRESETS = ("airflow", "load", "wave", "electric", "vibration", "visibility")
ALLOWED_KIGGY_TOOLS = ("gavel", "pointer", "telescope", "rope", "pencil", "chalk", "bucket", "stick", "planner", "flag", "book", "paper")
HERO_PROP_PRESETS = (
    "dented_golf_ball",
    "wooden_f1_plank",
    "heavy_anchor_chain",
    "round_plane_window",
    "tuned_mass_damper",
    "brass_pocket_watch",
    "rumble_strip_block",
    "aircraft_wing_rib",
    "striped_lighthouse_model",
    "stone_stair_wedge",
    "earth_pin_plug",
    "ship_bulbous_bow",
    "train_coned_wheel",
    "bridge_expansion_comb",
    "wavy_brick_wall",
    "generic_beam",
    "generic_wheel",
    "generic_tower",
)
DEFAULT_GROUND_BY_BACKDROP = {
    "town": "street",
    "highway": "asphalt",
    "track": "asphalt",
    "harbor": "dock",
    "airport": "runway",
    "city": "plaza",
    "castle": "cobble",
}
TOPIC_BACKDROPS = {
    "ep01-golf-dimples": "town",
    "ep02-f1-skid-plank": "track",
    "ep03-anchor-chain": "harbor",
    "ep04-round-plane-windows": "airport",
    "ep05-skyscraper-pendulum": "city",
    "ep06-tiny-jeans-pocket": "town",
    "ep07-rumble-strips": "highway",
    "ep08-lightening-holes": "airport",
    "ep09-lighthouse-stripes": "harbor",
    "ep10-spiral-stairs-clockwise": "castle",
    "ep11-ground-pin-longer": "town",
    "ep12-bulbous-bow": "harbor",
    "ep13-coned-train-wheels": "highway",
    "ep14-bridge-gaps": "highway",
    "ep15-crinkle-crankle-wall": "town",
    "wr01-borrowed-shadows": "city",
    "wr02-pause-button-debt": "town",
    "wr03-rented-laugh": "town",
    "wr04-echo-doorbell": "castle",
    "wr05-gravity-tax": "highway",
    "wr06-last-footstep": "harbor",
}
TOPIC_SCENE_ASSETS = {
    "ep01-golf-dimples": {"heroProp": "dented_golf_ball", "groundStyle": "fairway", "stressFx": "airflow", "kiggyTool": "gavel"},
    "ep02-f1-skid-plank": {"heroProp": "wooden_f1_plank", "groundStyle": "asphalt", "stressFx": "load", "kiggyTool": "pointer"},
    "ep03-anchor-chain": {"heroProp": "heavy_anchor_chain", "groundStyle": "dock", "stressFx": "wave", "kiggyTool": "rope"},
    "ep04-round-plane-windows": {"heroProp": "round_plane_window", "groundStyle": "runway", "stressFx": "load", "kiggyTool": "pencil"},
    "ep05-skyscraper-pendulum": {"heroProp": "tuned_mass_damper", "groundStyle": "plaza", "stressFx": "vibration", "kiggyTool": "pointer"},
    "ep06-tiny-jeans-pocket": {"heroProp": "brass_pocket_watch", "groundStyle": "street", "stressFx": "load", "kiggyTool": "pencil"},
    "ep07-rumble-strips": {"heroProp": "rumble_strip_block", "groundStyle": "asphalt", "stressFx": "vibration", "kiggyTool": "gavel"},
    "ep08-lightening-holes": {"heroProp": "aircraft_wing_rib", "groundStyle": "runway", "stressFx": "load", "kiggyTool": "pencil"},
    "ep09-lighthouse-stripes": {"heroProp": "striped_lighthouse_model", "groundStyle": "dock", "stressFx": "visibility", "kiggyTool": "telescope"},
    "ep10-spiral-stairs-clockwise": {"heroProp": "stone_stair_wedge", "groundStyle": "cobble", "stressFx": "load", "kiggyTool": "pointer"},
    "ep11-ground-pin-longer": {"heroProp": "earth_pin_plug", "groundStyle": "street", "stressFx": "electric", "kiggyTool": "pointer"},
    "ep12-bulbous-bow": {"heroProp": "ship_bulbous_bow", "groundStyle": "dock", "stressFx": "wave", "kiggyTool": "telescope"},
    "ep13-coned-train-wheels": {"heroProp": "train_coned_wheel", "groundStyle": "asphalt", "stressFx": "vibration", "kiggyTool": "pointer"},
    "ep14-bridge-gaps": {"heroProp": "bridge_expansion_comb", "groundStyle": "asphalt", "stressFx": "load", "kiggyTool": "gavel"},
    "ep15-crinkle-crankle-wall": {"heroProp": "wavy_brick_wall", "groundStyle": "fairway", "stressFx": "load", "kiggyTool": "gavel"},
}


def pick_backdrop(topic: dict, slot: int = 0) -> str:
    explicit = str(topic.get("backdrop") or "").lower().strip()
    if explicit in BACKDROP_PRESETS:
        return explicit
    return TOPIC_BACKDROPS.get(topic.get("id", ""), BACKDROP_PRESETS[slot % len(BACKDROP_PRESETS)])


def pick_music_mood(topic: dict, track: str = "physics", raw_mood: str | None = None) -> str:
    for candidate in (raw_mood, topic.get("music_mood"), topic.get("tone")):
        m = str(candidate or "").lower().strip()
        if m in ALLOWED_MUSIC_MOODS:
            return m
    return "curious" if track == "physics" else "comedy"


def choose_track(
    requested: str,
    episode_id: str | None,
    physics_topics: list[dict],
    weird_topics: list[dict],
    slot: int,
) -> str:
    req = (requested or "auto").lower().strip()
    if req in ("physics", "weird_rules"):
        return req
    if episode_id:
        if any(t.get("id") == episode_id for t in weird_topics):
            return "weird_rules"
        if any(t.get("id") == episode_id for t in physics_topics):
            return "physics"
    if weird_topics and (slot % 2 == 1):
        return "weird_rules"
    return "physics"


def generate_longform_episode(
    topic: dict,
    brand: dict,
    default_cast: list[dict],
    default_signs: dict,
    default_backdrop: str,
    default_mood: str,
    default_tags: list[str],
    default_desc: str,
    default_honesty: list[str],
    theme: dict,
    slot: int,
    track: str,
    target_minutes: int,
    num_chapters: int,
    model: str,
    dry_run: bool = False,
    storytelling_style: dict | None = None,
) -> dict:
    """Build a 1-hour (~9,500-10,500 word) chaptered script with deep character building starring Kiggy."""
    words_per_min = 160  # Natural long-form Edge TTS rate (+5%)
    total_target_words = target_minutes * words_per_min
    words_per_chapter = max(700, total_target_words // max(1, num_chapters))
    tone = str(topic.get("tone") or ("curious" if track == "physics" else "comedy")).lower()
    style = storytelling_style or select_storytelling_style(topic, track=track, slot=slot)
    style_block = _format_style_block(style)

    if dry_run:
        chapters = [
            {
                "chapter": i,
                "title": f"Chapter {i}: {'Setup' if i == 1 else 'Climax' if i == num_chapters else f'Escalation {i - 1}'}",
                "summary": f"Dry-run beat for chapter {i} (~{words_per_chapter} words) starring Kiggy and cast.",
                "narration_plain": f"(Dry-run placeholder for chapter {i} — target ~{words_per_chapter} words.)",
                "music_mood": default_mood,
            }
            for i in range(1, num_chapters + 1)
        ]
        return {
            "id": topic["id"],
            "track": track,
            "music_mood": default_mood,
            "mode": "longform",
            "target_minutes": target_minutes,
            "estimated_minutes": target_minutes,
            "word_count": 0,
            "opening_hook": build_fallback_hook(default_cast, track),
            "rotation_slot": slot,
            "visual_theme": theme,
            "storytelling_style": style,
            "backdrop": default_backdrop,
            "npc_cast": default_cast,
            "signs": default_signs,
            "title": f"{topic.get('title')} (Full 1-Hour Story)",
            "description": default_desc,
            "tags": default_tags,
            "first_comment": topic["pinned_comment_draft"],
            "character_sheets": [
                {"name": "Kiggy", "role": "protagonist", "arc": "Calm observer tested across the full hour."},
                *[{"name": c["name"], "role": c["role"], "arc": f"Evolves across {num_chapters} chapters."} for c in default_cast],
            ],
            "chapters": chapters,
            "narration_plain": "(Dry-run placeholder — provide GEMINI_API_KEY to generate full 1-hour chaptered script.)",
            "narration_directed": "[steady long-form narrator] (Dry-run placeholder.)",
            "uniqueness_fingerprint": {
                "track": track,
                "tone": tone,
                "storytelling_style": style["id"],
                "chapters": num_chapters,
                "target_minutes": target_minutes,
            },
            "shots": [],
            "honesty_note": default_honesty,
            "topic": topic,
        }

    # Step 1: Master Outline & Deep Character Building Bible
    rule_note = (
        WEIRD_RULES_REFERENCE_GUIDELINE
        if track == "weird_rules"
        else "Keep every technical claim grounded in real verifiable physics/engineering; weave history, real-world failures, human rivalries, and intuitive analogies into a gripping documentary-fable."
    )
    outline_prompt = f"""You are the Showrunner for {brand.get('channel', {}).get('name', 'Wiggy Kiwi')} ({brand.get('channel', {}).get('handle', '@wiggykiwi')}).
Design a COMPLETE {target_minutes}-minute ({num_chapters}-chapter, ~{words_per_chapter} words/chapter) long-form script blueprint starring **Kiggy**.

TRACK: {track} | TONE: {tone} | DEFAULT MUSIC MOOD: {default_mood}
{rule_note}

# DYNAMIC STORYTELLING STYLE (ANTI-REPETITION LENS)
{style_block}

NARRATIVE TYPE (use as a flexible structure, never copy one example verbatim):
- Chapter 1 opens inside the crisis: its first spoken sentence is an active, high-stakes hook of 12 words or fewer. Reveal the human backstory and concrete prize (e.g., city contract, safety, reputation, rescue, ticking deadline) after the hook.
- Do not front-load exposition. Establish an unanswered question immediately, then pay it off through discoveries rather than a long explanation.
- Give every chapter a new development, complication, decision, or reveal. Plant a question or unresolved consequence before each chapter transition; avoid repeating prior chapter summaries.
- Use short reversals, visual tests, character choices, and concrete progress markers throughout the runtime. Deliver a meaningful mini-turn at least once per chapter and reserve the central explanation/payoff for the final act.
- Most stories (~75–85%) should use a **varied competition/rivalry arc** — rotate across rival companies, contractors, cities, governments/agencies, or engineering teams (keep ~15–25% non-competition such as mystery investigations, stubborn-boss warnings, or emotional journeys for variety).
- **Never use the rival name `Bob`.** Rotate fresh rival/team names across episodes (frequently including T-initial names like `Toby`, `Tara`, `Tarek`, `Tessa`, `Trevor`, `Titan Works`, etc.).

TOPIC:
{json.dumps(topic, indent=2)}

DEFAULT SUPPORTING CAST SEED (customize names/clothes, never use Kiggy's colors/hair):
{json.dumps(default_cast, indent=2)}

# COMPREHENSIVE ASSET SPECIFICATIONS (MANDATORY FOR EVERY SHOT)
For every element visibly appearing in each scene — every character, prop/object, and background/environment — provide a detailed, render-ready visual description. Do not use vague phrases such as "normal street" or "a man"; specify the actual visible design. Treat every distinct visible prop, set dressing element, and character as an individually planned asset with a stable asset_id reused consistently across shots. State the exact asset_count per shot and list every asset; never collapse several visible objects into one vague description.

# HIGH-END ASSET BUILD SPEC (MANDATORY, ALL TOPICS)
- Objects: specify silhouette, dimensions/proportions, cross-section, topology, bevels, thickness, openings, seams, fasteners, hinges, handles, supports, internal parts, attachment points, and how parts connect. If a door, lid, panel, drawer, window, mirror, machine or mechanism appears, specify hinge side, opening direction and arc, handle position, frame depth, glass thickness, and what is visible behind it.
- Materials: name the physical material and finish for every visible surface (stone, concrete, wood species/grain, brushed/cast metal, painted metal, rubber, fabric, ceramic, glass, water, etc.). Describe microtexture, roughness, bump/normal relief, pores, grain direction, cracks, chips, scratches, dents, rust, dust, fingerprints, seams, edge wear and dirt placement. Do not describe stone as a flat grey box: give fracture lines, chipped corners, layered strata and individual pits.
- Optics: for glass, water, polished metal and mirrors, state reflection direction/source, reflection sharpness, tint, transparency, refraction/distortion and visible reflected objects. For mirrors, state exactly what is reflected and from which side; never use an empty generic reflection.
- Scale and layout: provide approximate real-world dimensions or clear character-relative scale, foreground/midground/background placement, screen position, orientation, contact points, shadow direction and safe-frame visibility.
- Animation: every visible moving object and character gets a physically readable action, start pose, end pose, direction, speed, duration, easing, secondary motion, collision/contact response and the reason it moves. Hinges rotate around their actual pivot; wheels roll around their axle; chains sag and swing link-by-link; water ripples; cloth and foliage respond to wind; impacts produce compression, recoil, particles and settling. Static objects should explicitly say static.
- Environment: describe foreground, midground and far background as separate buildable layers; name architecture, terrain, plants, machinery, sky, atmosphere and environmental motion. Specify surface materials and texture detail for each important layer, not just a color palette.
- Animation style: follow master-animated-shorts (SKILL.md, LIGHT.md, ACTING.md, LOOK_MOTION.md, NATURE.md, and references/nature/img/) with expressive ink-outlined 2.5D LitCard characters inside richly textured procedural 3D worlds built with Google three-live parametric kits (third_party/google-three-live/three-live/src/kit-*.ts). Never blocky cube avatars or photorealistic humans.
- Never invent a prop that contradicts the narration. If narration mentions a physical feature or action, the corresponding feature must be modeled and visible in the correct shot.
- Produce exactly five renderer-aligned shots. Inside each shot, provide two or three distinct timed animation beats so the story still changes visually every 2-3 seconds without creating unsupported extra scene slots.
- The first object in each shot's objects array must be the primary hero prop used by the renderer; list every additional visible prop after it. Count the background, each character and each distinct object in asset_count.
- Use valid six-digit hexadecimal strings (#RRGGBB) for every dominant_colors entry so the generated palette can drive real 3D set materials.
Inside EVERY object in the "shots" array, include:
"asset_specifications": {{
  "background": {{"description": str, "dominant_colors": [str], "style": str, "materials_and_textures": [str], "lighting": str, "depth_layers_and_details": [str], "architecture_and_landmarks": [str], "environmental_motion": [str]}},
  "characters": [{{"asset_id": str, "name_or_role": str, "appearance_and_proportions": str, "clothing_and_colors": str, "style": str, "surface_texture": str, "pose_and_expression": str, "screen_position": str, "rig_and_animation": str}}],
  "objects": [{{"asset_id": str, "name": str, "asset_type": str, "shape_and_details": str, "geometry_and_construction": str, "colors": [str], "style": str, "materials_and_textures": [str], "surface_microdetail": str, "wear_and_damage": str, "optics_and_reflections": str, "interaction_mechanics": str, "scale_and_position": str, "condition_or_motion": str, "animation": str}}]
}}
List ALL visible scene elements; use empty arrays only when none are present. Keep Kiggy's approved master-reference face, hair, proportions, outfit and exact headwear consistent in every shot; never add a leaf or alter the master design. NPCs must remain visually distinct from Kiggy. Maintain the master-animated-shorts 2.5D LitCard + nature/img + google/three-live procedural 3D look, never blocky cube avatars or photorealistic humans. Descriptions must be specific enough for an artist or renderer to reproduce the shot without guessing. Repeat shared asset details consistently across shots; only describe a change when the asset actually changes.

Return STRICT JSON with keys:
- "title": compelling YouTube long-form title (max 85 chars)
- "description": 2-line hook + chapters note + hashtags
- "tags": list of 8-12 tags
- "music_mood": one of {list(ALLOWED_MUSIC_MOODS)}
- "first_comment": engaging discussion prompt for viewers
- "character_sheets": array of 4-6 detailed objects {{"name": str, "role": str, "flaw": str, "motivation": str, "relationship_to_kiggy": str, "arc": str}} (must include Kiggy!)
- "opening_hook": exact first spoken sentence for Chapter 1 (12 words or fewer)
- "chapters_plan": array of EXACTLY {num_chapters} objects {{"chapter": int, "title": str, "setting": str, "music_mood": one of {list(ALLOWED_MUSIC_MOODS)}, "beat_goal": str, "retention_turn": str, "cliffhanger_or_turn": str}}
- "honesty_note": list separating real facts vs dramatized framing
"""
    try:
        outline = _parse_json_object(
            call_gemini(outline_prompt, model=model, max_output_tokens=6144, timeout=75),
            required_keys=("title", "opening_hook", "chapters_plan", "character_sheets"),
        )
        if not isinstance(outline["chapters_plan"], list):
            raise ValueError("Longform outline 'chapters_plan' must be an array.")
        if not isinstance(outline["character_sheets"], list):
            raise ValueError("Longform outline 'character_sheets' must be an array.")
        if not isinstance(outline["title"], str) or not outline["title"].strip():
            raise ValueError("Longform outline 'title' must be a non-empty string.")
    except Exception as exc:
        print(f"WARN: Longform outline failed validation ({type(exc).__name__}: {exc}); using a safe chapter plan.", file=sys.stderr)
        outline = {
            "title": str(topic.get("title") or "Kiggy's Physics Challenge"),
            "opening_hook": build_fallback_hook(default_cast, track),
            "character_sheets": [],
            "chapters_plan": [],
        }
    char_sheets = outline.get("character_sheets") or []
    plan = (outline.get("chapters_plan") or [])[:num_chapters]
    while len(plan) < num_chapters:
        n = len(plan) + 1
        plan.append({
            "chapter": n,
            "title": f"Chapter {n}",
            "setting": default_backdrop,
            "music_mood": default_mood,
            "beat_goal": f"Continue character escalation and deepen stakes toward chapter {num_chapters}.",
            "retention_turn": "Reveal a new consequence or decision that changes the audience's understanding.",
            "cliffhanger_or_turn": "Sharp turn leading smoothly into the next chapter.",
        })
    for chapter_number, chapter_plan in enumerate(plan, start=1):
        chapter_plan.setdefault(
            "retention_turn",
            f"Reveal a new consequence or decision in chapter {chapter_number}.",
        )
    opening_hook = str(outline.get("opening_hook") or "").strip()
    if not valid_opening_hook(opening_hook, opening_hook):
        opening_hook = build_fallback_hook(default_cast, track)

    # Step 2: Write each chapter sequentially with recap continuity (~950-1,050 words each -> ~60+ min total)
    chapters: list[dict] = []
    recap_lines: list[str] = []
    for ch in plan:
        ch_num = int(ch.get("chapter") or (len(chapters) + 1))
        ch_prompt = f"""Write CHAPTER {ch_num} of {num_chapters} for the {target_minutes}-minute YouTube story "{outline.get('title', topic.get('title'))}" starring **Kiggy**.

TRACK: {track} | TARGET LENGTH: {words_per_chapter} spoken words (range {int(words_per_chapter * 0.9)}-{int(words_per_chapter * 1.1)} words — do NOT summarize, write full rich scenes, dialogue, pacing, sensory detail, and character growth!).
CHAPTER MOOD: {ch.get('music_mood', default_mood)}
STORYTELLING STYLE: {style['label']} — {style['narrative_lens']}
{rule_note}
RETENTION: Give this chapter a distinct turn based on its plan, keep cause-and-effect moving, and end on its promised cliffhanger or consequence. Do not recap information the audience already knows.
{"OPENING CHAPTER: The exact first spoken sentence must be this hook: " + opening_hook if ch_num == 1 else "Continue from the prior chapter's unresolved consequence without repeating its recap."}

CHARACTER BIBLE:
{json.dumps(char_sheets, indent=2)}

PREVIOUS CHAPTER RECAPS:
{chr(10).join(recap_lines[-4:]) if recap_lines else '(Opening chapter — hook immediately with zero greetings or filler.)'}

THIS CHAPTER PLAN:
{json.dumps(ch, indent=2)}

RULES:
- Clean spoken narration ONLY in "narration_plain" (ZERO timestamps, ZERO [emotion] tags, ZERO stage directions, ZERO verbal like/subscribe CTAs).
- Keep dialogue natural and punchy so every supporting character sounds distinct from Kiggy.
- End with the chapter's turn/cliffhanger (except final chapter {num_chapters}, which delivers the earned climax and crisp hard-stop closer).

# VIEWER ATTACHMENT & CHARACTER CONTINUITY (MANDATORY)
- Give Kiggy a clear human-readable want, fear, promise, loyalty, embarrassment, or responsibility that drives the episode; the clever mechanism alone is not the emotional story.
- Give at least one other character a specific personal stake. Their reaction or decision must change what Kiggy can do; avoid interchangeable crowd reactions.
- Let Kiggy be curious, kind-hearted, inventive and imperfect. Show a believable mistake, a clue he notices, and a choice that reveals character.
- Build an emotional progression (confidence → doubt → pressure → choice → relief, regret or wonder) through facial expression, posture, hands, eye-line and timing.
- End with a small character after-effect that makes viewers want to see Kiggy again, not only a technical explanation.
- Keep each episode accessible to first-time viewers. No lore dump, forced melodrama, or engagement bait.

# SCENE ISOLATION & NARRATION-DRIVEN CINEMATOGRAPHY (NON-NEGOTIABLE)
- Treat every numbered shot/scene as a newly art-directed miniature set. Give EACH scene its own unmistakably different background environment, composition/layout, dominant colour palette (valid #RRGGBB values), lighting design, and supporting prop set. Do not recycle, clone, mirror, recolour, or lightly rearrange a previous scene's background, layout, palette, or non-continuity props.
- Enforce a per-scene asset manifest: assign scene-scoped asset_ids to that scene's background, set dressing and props. Before returning JSON, compare all scenes and replace any duplicated background description, layout, palette, or supporting prop combination. Similarity must be avoided at the design level, not hidden by changing names.
- Continuity exception: a story-critical physical object (such as the same prototype) may appear in more than one scene ONLY when the narration explicitly follows that same object through time. Preserve its identity and physical condition; do not create a second copy. All other props and all environments remain scene-unique. Recurring character identity and approved character design must remain consistent; do not redesign the hero to create variety.
- Build the camera plan from the exact narration beat and physical subject. When narration first introduces, describes, tests, or reveals a prototype/mechanism, OPEN that beat on an extreme close-up or tight macro of the prototype's relevant feature. Show the actual component being discussed, with readable scale, contact points and material detail; do not begin with a default wide front-facing master shot.
- Every scene must specify a distinct camera setup AND a distinct motivated camera move (for example: macro push-in, low-angle tracking move, overhead tilt/orbit, side dolly, rack-focus-style attention shift, controlled pull-back, or brief handheld-like impact jolt). Do not repeat the same camera angle/move pattern in consecutive scenes. Camera movement must physically follow the narrated action and keep the active subject readable inside the 9:16 safe frame.
- Camera causality: show the cause before the consequence; follow hands, tools and moving parts during interaction; cut to the affected component for a mechanism explanation; widen only when spatial scale, danger, relationship or payoff genuinely requires it. Never use a wide shot merely to establish the scene if the narration is already describing a specific object or action.
- Give every scene its own motivated lighting arrangement, direction, contrast, colour temperature and shadow behaviour, tied to its unique environment and emotional beat. Do not reuse one global lighting recipe across every scene. Preserve readable faces, hands, hero props and depth; lighting variety must not obscure the action.
- Scene isolation must not break story geography or object continuity: use a new environment only when the story beat/location supports it. If the same location must persist, create a genuinely different camera-visible set zone with a distinct physical layout, palette, lighting and unique supporting props; do not pretend a small camera pan is a new scene.
- Reject any shot whose camera, lighting, background, palette or prop set could be swapped with another shot without changing the story. Each scene must have a visually specific reason to exist and must communicate the exact narrated beat at a glance.

# VISUAL WORLD & ART-DIRECTION CONTRACT (MANDATORY)
- Every shot needs a concrete story-specific place, not a generic stage: foreground framing, usable midground set, far-background landmarks, a grounded floor, and visible sky/ceiling where appropriate.
- Describe the actual camera-visible view. Keep landmarks inside the 9:16 frame and preserve foreground/midground/background separation.
- No blank white/grey floor, empty cyclorama, floating text, random billboard, chalkboard, poster, UI panel or decorative lettering. Set signs.show_board=true only when a physical sign is essential to the plot; otherwise false.
- Match ground colour/material to the location. Use contact shadows, ambient occlusion, bevels, localized wear, believable reflections and atmospheric perspective.
- Animate only motivated environmental elements: wind response, moving water, rotating machinery, drifting dust, practical lights or passing vehicles. Avoid random perpetual motion.
- Each shot needs one dominant visual idea and one readable action. Do not add clutter or props that do not support story, character or mood.

# COMPREHENSIVE ASSET SPECIFICATIONS (MANDATORY FOR EVERY SHOT)
For every element visibly appearing in each scene — every character, prop/object, and background/environment — provide a detailed, render-ready visual description. Do not use vague phrases such as "normal street" or "a man"; specify the actual visible design. Treat every distinct visible prop, set dressing element, and character as an individually planned asset with a stable asset_id reused consistently across shots. State the exact asset_count per shot and list every asset; never collapse several visible objects into one vague description.

# HIGH-END ASSET BUILD SPEC (MANDATORY, ALL TOPICS)
- Objects: specify silhouette, dimensions/proportions, cross-section, topology, bevels, thickness, openings, seams, fasteners, hinges, handles, supports, internal parts, attachment points, and how parts connect. If a door, lid, panel, drawer, window, mirror, machine or mechanism appears, specify hinge side, opening direction and arc, handle position, frame depth, glass thickness, and what is visible behind it.
- Materials: name the physical material and finish for every visible surface (stone, concrete, wood species/grain, brushed/cast metal, painted metal, rubber, fabric, ceramic, glass, water, etc.). Describe microtexture, roughness, bump/normal relief, pores, grain direction, cracks, chips, scratches, dents, rust, dust, fingerprints, seams, edge wear and dirt placement. Do not describe stone as a flat grey box: give fracture lines, chipped corners, layered strata and individual pits.
- Optics: for glass, water, polished metal and mirrors, state reflection direction/source, reflection sharpness, tint, transparency, refraction/distortion and visible reflected objects. For mirrors, state exactly what is reflected and from which side; never use an empty generic reflection.
- Scale and layout: provide approximate real-world dimensions or clear character-relative scale, foreground/midground/background placement, screen position, orientation, contact points, shadow direction and safe-frame visibility.
- Animation: every visible moving object and character gets a physically readable action, start pose, end pose, direction, speed, duration, easing, secondary motion, collision/contact response and the reason it moves. Hinges rotate around their actual pivot; wheels roll around their axle; chains sag and swing link-by-link; water ripples; cloth and foliage respond to wind; impacts produce compression, recoil, particles and settling. Static objects should explicitly say static.
- Environment: describe foreground, midground and far background as separate buildable layers; name architecture, terrain, plants, machinery, sky, atmosphere and environmental motion. Specify surface materials and texture detail for each important layer, not just a color palette.
- Animation style: follow master-animated-shorts (SKILL.md, LIGHT.md, ACTING.md, LOOK_MOTION.md, NATURE.md, and references/nature/img/) with expressive ink-outlined 2.5D LitCard characters inside richly textured procedural 3D worlds built with Google three-live parametric kits (third_party/google-three-live/three-live/src/kit-*.ts). Never blocky cube avatars or photorealistic humans.
- Never invent a prop that contradicts the narration. If narration mentions a physical feature or action, the corresponding feature must be modeled and visible in the correct shot.
- Produce exactly five renderer-aligned shots. Inside each shot, provide two or three distinct timed animation beats so the story still changes visually every 2-3 seconds without creating unsupported extra scene slots.
- The first object in each shot's objects array must be the primary hero prop used by the renderer; list every additional visible prop after it. Count the background, each character and each distinct object in asset_count.
- Use valid six-digit hexadecimal strings (#RRGGBB) for every dominant_colors entry so the generated palette can drive real 3D set materials.
Inside EVERY object in the "shots" array, include:
"asset_specifications": {{
  "background": {{"description": str, "dominant_colors": [str], "style": str, "materials_and_textures": [str], "lighting": str, "depth_layers_and_details": [str], "architecture_and_landmarks": [str], "environmental_motion": [str]}},
  "characters": [{{"asset_id": str, "name_or_role": str, "appearance_and_proportions": str, "clothing_and_colors": str, "style": str, "surface_texture": str, "pose_and_expression": str, "screen_position": str, "rig_and_animation": str}}],
  "objects": [{{"asset_id": str, "name": str, "asset_type": str, "shape_and_details": str, "geometry_and_construction": str, "colors": [str], "style": str, "materials_and_textures": [str], "surface_microdetail": str, "wear_and_damage": str, "optics_and_reflections": str, "interaction_mechanics": str, "scale_and_position": str, "condition_or_motion": str, "animation": str}}]
}}
List ALL visible scene elements; use empty arrays only when none are present. Keep Kiggy's approved master-reference face, hair, proportions, outfit and exact headwear consistent in every shot; never add a leaf or alter the master design. NPCs must remain visually distinct from Kiggy. Maintain the master-animated-shorts 2.5D LitCard + nature/img + google/three-live procedural 3D look, never blocky cube avatars or photorealistic humans. Descriptions must be specific enough for an artist or renderer to reproduce the shot without guessing. Repeat shared asset details consistently across shots; only describe a change when the asset actually changes.

Return STRICT JSON:
- "title": str
- "music_mood": one of {list(ALLOWED_MUSIC_MOODS)}
- "recap": 2-sentence summary for next chapter continuity
- "narration_plain": full spoken text (~{words_per_chapter} words)
"""
        try:
            ch_data = _parse_json_object(
                call_gemini(ch_prompt, model=model, max_output_tokens=8192, timeout=90),
                required_keys=("title", "narration_plain", "recap"),
            )
            if not isinstance(ch_data["narration_plain"], str) or not ch_data["narration_plain"].strip():
                raise ValueError(f"Longform chapter {ch_num} has empty or invalid narration_plain.")
            plain = clean_narration_plain(ch_data["narration_plain"])
            if ch_num == 1 and not valid_opening_hook(opening_hook, plain):
                raise ValueError("Long-form opening chapter did not begin with its required hook.")
            recap = str(ch_data.get("recap") or ch.get("beat_goal") or "")
            ch_mood = pick_music_mood(topic, track, ch_data.get("music_mood") or ch.get("music_mood"))
            ch_title = str(ch_data.get("title") or ch.get("title") or f"Chapter {ch_num}")
        except Exception as exc:
            print(f"WARN: Longform chapter {ch_num} failed ({type(exc).__name__}: {exc}); writing compact fallback.", file=sys.stderr)
            plain = clean_narration_plain(build_story_fallback(topic, default_cast, track=track))
            if ch_num == 1 and not valid_opening_hook(opening_hook, plain):
                fallback_tail = re.sub(r"^.*?[.!?]\s*", "", plain, count=1)
                plain = f"{opening_hook} {fallback_tail}".strip()
            recap = str(ch.get("beat_goal") or f"Chapter {ch_num} fallback.")
            ch_mood = pick_music_mood(topic, track, ch.get("music_mood"))
            ch_title = str(ch.get("title") or f"Chapter {ch_num}")
        chapters.append({
            "chapter": ch_num,
            "title": ch_title,
            "music_mood": ch_mood,
            "summary": recap,
            "word_count": len(plain.split()),
            "narration_plain": plain,
        })
        recap_lines.append(f"Ch {ch_num} ({ch_title}): {recap}")

    full_plain = "\n\n".join(c["narration_plain"] for c in chapters if c["narration_plain"])
    total_words = len(full_plain.split())
    est_min = round(total_words / float(words_per_min), 1)
    return {
        "id": topic["id"],
        "track": track,
        "music_mood": pick_music_mood(topic, track, outline.get("music_mood")),
        "mode": "longform",
        "target_minutes": target_minutes,
        "estimated_minutes": est_min,
        "word_count": total_words,
        "opening_hook": opening_hook,
        "rotation_slot": slot,
        "visual_theme": theme,
        "storytelling_style": style,
        "backdrop": default_backdrop,
        "npc_cast": default_cast,
        "signs": default_signs,
        "title": str(outline.get("title") or topic.get("title"))[:95],
        "description": str(outline.get("description") or default_desc),
        "tags": outline.get("tags") or default_tags,
        "first_comment": str(outline.get("first_comment") or topic["pinned_comment_draft"]),
        "character_sheets": char_sheets,
        "chapters": chapters,
        "narration_plain": full_plain,
        "narration_directed": "\n\n".join(f"=== Chapter {c['chapter']}: {c['title']} [mood: {c['music_mood']}] ===\n{c['narration_plain']}" for c in chapters),
        "uniqueness_fingerprint": {
            "track": track,
            "tone": tone,
            "storytelling_style": style["id"],
            "chapters": len(chapters),
            "target_minutes": target_minutes,
            "word_count": total_words,
        },
        "shots": [],
        "honesty_note": outline.get("honesty_note") or default_honesty,
        "topic": topic,
    }


PROP_ALIASES = {
    "lighthouse_spiral_paint": "striped_lighthouse_model",
    "spiral_stair_step": "stone_stair_wedge",
}


def _resolve_prop_alias(name: object) -> str | None:
    if not name:
        return None
    k = str(name).strip().lower()
    return PROP_ALIASES.get(k, k)


def build_default_scene_assets(topic: dict, backdrop: str) -> dict:
    tid = topic.get("id", "")
    preset = TOPIC_SCENE_ASSETS.get(tid, {})
    hero = _resolve_prop_alias(preset.get("heroProp") or topic.get("new_trophy_prop")) or "generic_beam"
    if hero not in HERO_PROP_PRESETS:
        hero = "generic_beam"
    prev_p = _resolve_prop_alias(topic.get("previous_trophy_prop"))
    if prev_p and prev_p not in HERO_PROP_PRESETS:
        prev_p = None
    next_p = _resolve_prop_alias(topic.get("next_episode_teaser"))
    if not next_p or next_p not in HERO_PROP_PRESETS:
        next_p = "wooden_f1_plank" if hero == "dented_golf_ball" else "dented_golf_ball"
    ground = preset.get("groundStyle") or DEFAULT_GROUND_BY_BACKDROP.get(backdrop, "street")
    stress = preset.get("stressFx") or "load"
    tool = preset.get("kiggyTool") or "pointer"
    return {
        "heroProp": hero,
        "previousProp": prev_p,
        "nextProp": next_p,
        "groundStyle": ground,
        "stressFx": stress,
        "kiggyTool": tool,
    }


def sanitize_scene_assets(raw: object, fallback: dict, backdrop: str) -> dict:
    if not isinstance(raw, dict):
        return fallback
    hero = _resolve_prop_alias(raw.get("heroProp") or fallback["heroProp"]) or fallback["heroProp"]
    if hero not in HERO_PROP_PRESETS:
        hero = fallback["heroProp"]
    ground = str(raw.get("groundStyle") or "").strip().lower()
    if ground not in GROUND_STYLE_PRESETS:
        ground = DEFAULT_GROUND_BY_BACKDROP.get(backdrop, fallback["groundStyle"])
    stress = str(raw.get("stressFx") or fallback["stressFx"]).strip().lower()
    if stress not in STRESS_FX_PRESETS:
        stress = fallback["stressFx"]
    tool = str(raw.get("kiggyTool") or fallback["kiggyTool"]).strip().lower()
    if tool not in ALLOWED_KIGGY_TOOLS:
        tool = fallback["kiggyTool"]
    return {
        "heroProp": hero,
        "previousProp": fallback["previousProp"],
        "nextProp": fallback["nextProp"],
        "groundStyle": ground,
        "stressFx": stress,
        "kiggyTool": tool,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--track", choices=list(TRACK_CHOICES), default="auto", help="physics, weird_rules, or auto (alternates daily)")
    ap.add_argument("--episode-id", help="Specific topic id from topics.json or weird_rules_topics.json")
    ap.add_argument("--mode", choices=["short", "longform"], default="short", help="short (55-65s) or longform (chaptered 60-min draft)")
    ap.add_argument("--target-minutes", type=int, default=60, help="Target runtime in minutes for longform mode (default: 60)")
    ap.add_argument("--chapters", type=int, default=10, help="Number of chapters for longform mode (default: 10)")
    ap.add_argument("--out-dir", default=str(ROOT / "build" / "current_episode"))
    ap.add_argument("--dry-run", action="store_true", help="Write draft from queue without calling LLM API")
    args = ap.parse_args()

    physics_topics = json.loads(TOPICS_PATH.read_text(encoding="utf-8"))
    weird_topics = (
        json.loads(WEIRD_RULES_TOPICS_PATH.read_text(encoding="utf-8"))
        if WEIRD_RULES_TOPICS_PATH.exists()
        else []
    )
    brand = json.loads(BRAND_PATH.read_text(encoding="utf-8"))
    skill_text = SKILL_PATH.read_text(encoding="utf-8") if SKILL_PATH.exists() else ""
    channel_skill_path = ROOT / "skills" / "wiggy-kiwi-script-skill" / "SKILL.md"
    channel_skill_text = channel_skill_path.read_text(encoding="utf-8") if channel_skill_path.exists() else ""
    production_skill_parts = []
    for skill_path in (
        ROOT / "references" / "skills" / "remotion-killer" / "remotion-3d" / "SKILL.md",
        ROOT / "references" / "skills" / "remotion-killer" / "remotion-audio-sync" / "SKILL.md",
        ROOT / "references" / "skills" / "remotion-killer" / "remotion-video-qa" / "SKILL.md",
        ROOT / "references" / "skills" / "remotion-killer" / "remotion-rendering" / "SKILL.md",
    ):
        if skill_path.exists():
            production_skill_parts.append(skill_path.read_text(encoding="utf-8")[:2600])
    production_skill_text = "\n\n".join(production_skill_parts)
    # Owner-supplied reference-video style guide is mandatory for both story tracks.
    reference_guide_path = ROOT / "references" / "videos" / "REFERENCE_STYLE_GUIDE.md"
    if reference_guide_path.exists():
        production_skill_parts.append(
            "# OWNER-SUPPLIED REFERENCE VIDEO STYLE GUIDE (MANDATORY)\n"
            + reference_guide_path.read_text(encoding="utf-8")[:9000]
        )
    else:
        print("WARN: reference-video style guide missing; using built-in visual contracts only.", file=sys.stderr)
    production_skill_text = "\n\n".join(production_skill_parts)

    base_slot = get_rotation_slot()
    track = choose_track(args.track, args.episode_id, physics_topics, weird_topics, base_slot)
    topics = weird_topics if (track == "weird_rules" and weird_topics) else physics_topics
    if track == "weird_rules" and not weird_topics:
        print("WARN: weird_rules_topics.json missing/empty; falling back to physics topics.json.", file=sys.stderr)
        track = "physics"

    slot = base_slot
    if args.episode_id:
        topic = next((t for t in topics if t["id"] == args.episode_id), None)
        idx = next((i for i, t in enumerate(topics) if t["id"] == args.episode_id), 0)
        slot = idx
        theme = select_daily_theme(idx)
    else:
        stride = 2 if (args.track == "auto" and weird_topics) else 1
        topic, slot = select_daily_topic(topics, slot_override=base_slot, stride_div=stride)
        theme = select_daily_theme(slot)
    if not topic:
        print(f"No matching topic found for track={track} (episode_id={args.episode_id})", file=sys.stderr)
        return 1

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    default_cast = build_default_cast(topic, slot)
    default_signs = build_default_signs(topic, rival_name=default_cast[1]["name"], track=track)
    default_backdrop = pick_backdrop(topic, slot)
    default_mood = pick_music_mood(topic, track)
    default_tags = (
        ["shorts", "weirdrules", "animation", str(topic.get("tone") or "comedy"), "Kiggy", "WiggyKiwi"]
        if track == "weird_rules"
        else ["shorts", "science", "engineering", "animation", "Kiggy", "WiggyKiwi"]
    )
    default_desc = (
        f"{topic.get('weird_rule') or topic.get('looks_wrong', '')} #Shorts #WeirdRules #Animation #WiggyKiwi"
        if track == "weird_rules"
        else f"{topic.get('looks_wrong', '')} #Shorts #Animation #Science #WiggyKiwi"
    )
    default_honesty = (
        [f"Imagined scenario (Weird Rules Track 2, tone={topic.get('tone', 'mixed')}): fictional story starring Kiggy, separate from Real Physics topics.json."]
        if track == "weird_rules"
        else topic.get("facts_to_verify_before_publish", [])
    )
    default_scene_assets = build_default_scene_assets(topic, default_backdrop)

    storytelling_style = select_storytelling_style(topic, track=track, slot=slot)
    fallback_fingerprint = {
        "track": track,
        "setting": f"{topic.get('id', 'unknown')} ({default_backdrop})",
        "authority": default_cast[0]["name"],
        "rival": default_cast[1]["name"],
        "wager_or_stakes": topic.get("stakes") or topic.get("looks_wrong", ""),
        "tone": topic.get("tone") or "curious",
        "storytelling_style": storytelling_style["id"],
        "hook_formula": topic.get("hook_formula", ""),
    }

    template_fallback_used = False
    if args.mode == "longform":
        model = os.environ.get("GEMINI_MODEL", "").strip()
        episode = generate_longform_episode(
            topic=topic,
            brand=brand,
            default_cast=default_cast,
            default_signs=default_signs,
            default_backdrop=default_backdrop,
            default_mood=default_mood,
            default_tags=default_tags,
            default_desc=default_desc,
            default_honesty=default_honesty,
            theme=theme,
            slot=slot,
            track=track,
            target_minutes=max(10, args.target_minutes),
            num_chapters=max(3, args.chapters),
            model=model,
            dry_run=args.dry_run,
            storytelling_style=storytelling_style,
        )
    elif args.dry_run:
        fallback_story = build_story_fallback(topic, default_cast, track=track)
        episode = {
            "id": topic["id"],
            "track": track,
            "music_mood": default_mood,
            "mode": args.mode,
            "rotation_slot": slot,
            "visual_theme": theme,
            "storytelling_style": storytelling_style,
            "backdrop": default_backdrop,
            "scene_assets": default_scene_assets,
            "npc_cast": default_cast,
            "signs": default_signs,
            "title": topic.get("short_title") or topic["title"],
            "description": default_desc,
            "tags": default_tags,
            "first_comment": topic["pinned_comment_draft"],
            "opening_hook": build_fallback_hook(default_cast, track),
            "narration_plain": clean_narration_plain(fallback_story),
            "narration_directed": fallback_story,
            "uniqueness_fingerprint": fallback_fingerprint,
            "shots": build_fallback_shots(topic, default_cast, default_scene_assets, default_backdrop),
            "honesty_note": default_honesty,
            "topic": topic,
        }
    else:
        model = os.environ.get("GEMINI_MODEL", "").strip()
        try:
            raw = call_gemini(
                build_prompt(
                    topic,
                    brand,
                    skill_text,
                    channel_skill_text,
                    avoid_topics=topics,
                    theme=theme,
                    mode=args.mode,
                    default_cast=default_cast,
                    track=track,
                    storytelling_style=storytelling_style,
                    production_skill=production_skill_text,
                ),
                model=model,
                max_output_tokens=8192,
                timeout=75,
                required_keys=("title", "opening_hook", "narration_plain", "narration_directed"),
                validator=(
                    lambda ep: (
                        validate_daily_short_script(
                            str(ep.get("narration_plain", "")),
                            str(ep.get("narration_directed", "")),
                            track,
                        ),
                        None if valid_opening_hook(str(ep.get("opening_hook", "")), str(ep.get("narration_plain", "")))
                        or valid_opening_hook(
                            _first_sentence(clean_narration_plain(str(ep.get("narration_plain", "")))),
                            clean_narration_plain(str(ep.get("narration_plain", ""))),
                        )
                        else (_ for _ in ()).throw(ValueError("First spoken sentence must be a punchy hook of 12 words or fewer.")),
                    )
                ) if args.mode != "longform" else None,
            )
            episode = _parse_json_object(
                raw,
                required_keys=("title", "opening_hook", "narration_plain", "narration_directed"),
            )
            if not isinstance(episode.get("title"), str) or not episode["title"].strip():
                raise ValueError("Model JSON field 'title' must be a non-empty string.")
            if not isinstance(episode.get("narration_plain"), str) or not episode["narration_plain"].strip():
                raise ValueError("Model JSON field 'narration_plain' must be a non-empty string.")
            if not isinstance(episode.get("narration_directed"), str) or not episode["narration_directed"].strip():
                raise ValueError("Model JSON field 'narration_directed' must be a non-empty string.")
            if "shots" in episode and not isinstance(episode["shots"], list):
                raise ValueError("Model JSON field 'shots' must be an array.")
            episode["id"] = topic["id"]
            episode["track"] = track
            episode["music_mood"] = pick_music_mood(topic, track, episode.get("music_mood"))
            episode["mode"] = args.mode
            episode["rotation_slot"] = slot
            episode["visual_theme"] = theme
            episode["storytelling_style"] = storytelling_style
            episode["npc_cast"] = sanitize_npc_cast(episode.get("npc_cast"), default_cast)
            rival_name = episode["npc_cast"][1]["name"]
            episode["signs"] = sanitize_signs(episode.get("signs"), build_default_signs(topic, rival_name=rival_name, track=track))
            raw_bd = str(episode.get("backdrop") or "").lower().strip()
            episode["backdrop"] = raw_bd if raw_bd in BACKDROP_PRESETS else default_backdrop
            episode["scene_assets"] = sanitize_scene_assets(
                episode.get("scene_assets"),
                default_scene_assets,
                episode["backdrop"],
            )
            episode["topic"] = topic
            episode["narration_plain"] = clean_narration_plain(episode.get("narration_plain", ""))
            episode["opening_hook"] = str(episode.get("opening_hook") or "").strip()
            if not valid_opening_hook(episode["opening_hook"], episode["narration_plain"]):
                candidate_hook = _first_sentence(episode["narration_plain"])
                if valid_opening_hook(candidate_hook, episode["narration_plain"]):
                    episode["opening_hook"] = candidate_hook
                else:
                    raise ValueError("Generated narration must begin with its exact opening_hook (12 words max).")
            episode.setdefault("uniqueness_fingerprint", fallback_fingerprint)
        except Exception as exc:
            template_fallback_used = True
            print(f"WARN: Gemini generation failed ({type(exc).__name__}: {exc}); template fallback is not eligible for scheduled upload.", file=sys.stderr)
            fallback_story = build_story_fallback(topic, default_cast, track=track)
            episode = {
                "id": topic["id"],
                "track": track,
                "music_mood": default_mood,
                "mode": args.mode,
                "rotation_slot": slot,
                "visual_theme": theme,
                "storytelling_style": storytelling_style,
                "backdrop": default_backdrop,
                "scene_assets": default_scene_assets,
                "npc_cast": default_cast,
                "signs": default_signs,
                "title": topic.get("short_title") or topic["title"],
                "description": default_desc,
                "tags": default_tags,
                "first_comment": topic["pinned_comment_draft"],
                "opening_hook": build_fallback_hook(default_cast, track),
                "narration_plain": clean_narration_plain(fallback_story),
                "narration_directed": fallback_story,
                "uniqueness_fingerprint": fallback_fingerprint,
                "shots": [],
                "honesty_note": default_honesty,
                "topic": topic,
            }

    if args.mode == "short" and not args.dry_run:
        if template_fallback_used:
            raise RuntimeError(
                "Daily episode blocked: Gemini generation failed and only a generic template was available. "
                "No render or YouTube upload will be produced from fallback narration."
            )
        validate_daily_short_script(
            episode.get("narration_plain", ""),
            episode.get("narration_directed", ""),
            track,
        )

    episode.setdefault("scene_assets", default_scene_assets)
    if args.mode == "short":
        episode["shots"] = enrich_shots_with_fallback(
            episode.get("shots"), topic, episode.get("npc_cast") or default_cast,
            episode["scene_assets"], episode.get("backdrop") or default_backdrop,
        )
    sa = episode["scene_assets"]
    (out_dir / "episode.json").write_text(json.dumps(episode, indent=2), encoding="utf-8")
    cast_lines = ", ".join(f"{c['role']}={c['name']} ({c['outfit']})" for c in episode["npc_cast"])
    extra_md = ""
    if episode.get("chapters"):
        char_md = "\n".join(
            f"- **{ch.get('name', '?')}** ({ch.get('role', '')}): {ch.get('arc', '')}"
            for ch in (episode.get("character_sheets") or [])
        )
        ch_md = "\n\n".join(
            f"### Chapter {c['chapter']}: {c['title']} (`mood={c['music_mood']}`, `{c.get('word_count', 0)}` words)\n{c['narration_plain']}"
            for c in episode["chapters"]
        )
        extra_md = (
            f"\n## Character Sheets\n{char_md}\n\n"
            f"## Chapters ({len(episode['chapters'])}, ~{episode.get('estimated_minutes', args.target_minutes)} min)\n{ch_md}\n"
        )
    (out_dir / "script.md").write_text(
        f"# {episode['title']}\n\n"
        f"**Track:** `{episode['track']}` | **Mode:** `{episode['mode']}` | **Music Mood:** `{episode['music_mood']}` | "
        f"**Theme:** {theme['label']} (`{theme['id']}`) | **Backdrop:** `{episode['backdrop']}`\n"
        f"**Assets:** heroProp=`{sa['heroProp']}` | groundStyle=`{sa['groundStyle']}` | stressFx=`{sa['stressFx']}` | kiggyTool=`{sa['kiggyTool']}` | nextProp=`{sa['nextProp']}`\n"
        f"**Cast:** Kiggy + {cast_lines}\n"
        f"{extra_md}\n"
        f"## Plain Script\n{episode['narration_plain']}\n\n"
        f"## Directed Voiceover\n{episode['narration_directed']}\n\n"
        f"## First Comment\n{episode['first_comment']}\n",
        encoding="utf-8",
    )
    print(
        f"Prepared episode {episode['id']} "
        f"(track={track}, mode={episode['mode']}, mood={episode['music_mood']}, slot={slot}, "
        f"theme={theme['id']}, backdrop={episode['backdrop']}, "
        f"heroProp={sa['heroProp']}, ground={sa['groundStyle']}, fx={sa['stressFx']}, tool={sa['kiggyTool']}) -> {out_dir}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

