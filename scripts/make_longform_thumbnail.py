#!/usr/bin/env python3
"""
Generate a YouTube-ready 1280x720 (16:9, <2 MB JPEG) cover thumbnail for long-form episodes.

Uses Pillow (already in requirements.txt) with zero external API calls:
  - Dynamic palette from episode.json visual_theme
  - Backdrop-matched geometric skyline silhouette
  - Track, duration, and storytelling style badges
  - High-contrast wrapped headline with stroke + drop shadow
  - Stylized Kiggy brand emblem on the right third (no leaf, no cap)
"""
from __future__ import annotations

import argparse
import json
import math
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

MAX_BYTES = 2 * 1024 * 1024 - 16 * 1024  # Safely under YouTube's 2 MB limit

BOLD_FONT_CANDIDATES = (
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/ubuntu/Ubuntu-B.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
)
REGULAR_FONT_CANDIDATES = (
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/ubuntu/Ubuntu-R.ttf",
)


def _hex_to_rgb(value: str, fallback: tuple[int, int, int]) -> tuple[int, int, int]:
    cleaned = str(value or "").strip().lstrip("#")
    if re.fullmatch(r"[0-9a-fA-F]{6}", cleaned):
        return (int(cleaned[0:2], 16), int(cleaned[2:4], 16), int(cleaned[4:6], 16))
    return fallback


def _blend(c1: tuple[int, int, int], c2: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    t = max(0.0, min(1.0, t))
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))


def _load_font(size: int, bold: bool = True) -> ImageFont.ImageFont:
    candidates = BOLD_FONT_CANDIDATES if bold else REGULAR_FONT_CANDIDATES
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size=size)
            except OSError:
                continue
    return ImageFont.load_default()


def _clean_title(raw: str) -> str:
    # Strip trailing parenthetical "(Full 1-Hour Story)" since we render a dedicated duration pill.
    title = re.sub(r"\s*\([^)]*1-hour[^)]*\)\s*$", "", str(raw or "").strip(), flags=re.IGNORECASE)
    # Remove emoji / non-BMP chars that default bitmap/DejaVu fonts may draw as tofu boxes.
    title = "".join(ch for ch in title if ord(ch) < 0x10000 and ch.isprintable()).strip()
    return re.sub(r"\s+", " ", title) or "Kiggy's Next Big Test"


def _wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, max_width: int, max_lines: int = 3) -> list[str]:
    words = text.split()
    if not words:
        return ["Kiggy Story"]
    lines: list[str] = []
    cur = words[0]
    for word in words[1:]:
        candidate = f"{cur} {word}"
        bbox = draw.textbbox((0, 0), candidate, font=font)
        if bbox[2] - bbox[0] <= max_width:
            cur = candidate
        else:
            lines.append(cur)
            cur = word
            if len(lines) == max_lines - 1:
                break
    remaining = words[sum(len(l.split()) for l in lines):]
    if remaining:
        tail = " ".join(remaining)
        bbox = draw.textbbox((0, 0), tail, font=font)
        if bbox[2] - bbox[0] > max_width:
            while len(tail) > 4 and draw.textbbox((0, 0), tail + "...", font=font)[2] > max_width:
                tail = tail[:-1].rstrip()
            tail = tail + "..."
        lines.append(tail)
    return lines[:max_lines]


def _draw_gradient_bg(size: tuple[int, int], top_rgb: tuple[int, int, int], bottom_rgb: tuple[int, int, int]) -> Image.Image:
    w, h = size
    img = Image.new("RGB", size)
    px = img.load()
    for y in range(h):
        t = y / max(1, h - 1)
        row_color = _blend(top_rgb, bottom_rgb, t)
        for x in range(w):
            px[x, y] = row_color
    return img


def _draw_backdrop_silhouette(
    draw: ImageDraw.ImageDraw,
    w: int,
    h: int,
    backdrop: str,
    color: tuple[int, int, int],
) -> None:
    base_y = h
    horizon = int(h * 0.72)
    b = (backdrop or "town").lower()
    if b in ("city", "town"):
        blocks = [
            (0.00, 0.08, 0.80), (0.08, 0.16, 0.68), (0.16, 0.25, 0.76),
            (0.25, 0.34, 0.62), (0.34, 0.44, 0.78), (0.44, 0.55, 0.66),
            (0.55, 0.66, 0.74), (0.66, 0.78, 0.58), (0.78, 0.90, 0.70), (0.90, 1.00, 0.64),
        ]
        for x0, x1, top in blocks:
            draw.rectangle([int(w * x0), int(h * top), int(w * x1) + 2, base_y], fill=color)
    elif b == "castle":
        draw.rectangle([0, horizon + 20, w, base_y], fill=color)
        for tx in (0.12, 0.35, 0.72, 0.90):
            cx = int(w * tx)
            draw.rectangle([cx - 38, int(h * 0.58), cx + 38, base_y], fill=color)
            for merlon in range(-38, 38, 22):
                draw.rectangle([cx + merlon, int(h * 0.54), cx + merlon + 12, int(h * 0.58)], fill=color)
    elif b == "harbor":
        draw.rectangle([0, horizon + 30, w, base_y], fill=color)
        pts = [(int(w * (i / 24)), int(horizon + 24 + 10 * math.sin(i * 0.9))) for i in range(25)]
        pts.extend([(w, base_y), (0, base_y)])
        draw.polygon(pts, fill=color)
        draw.rectangle([int(w * 0.78), int(h * 0.50), int(w * 0.80), horizon + 30], fill=color)
        draw.polygon([(int(w * 0.79), int(h * 0.50)), (int(w * 0.90), int(h * 0.62)), (int(w * 0.79), int(h * 0.62))], fill=color)
    else:
        # Sweeping hill / highway / track curve
        pts = [(0, base_y)]
        for i in range(33):
            x = int(w * (i / 32))
            y = int(horizon + 38 * math.sin(i * 0.23) + 16 * math.cos(i * 0.5))
            pts.append((x, y))
        pts.append((w, base_y))
        draw.polygon(pts, fill=color)


def _draw_kiggy_emblem(base: Image.Image, center: tuple[int, int], radius: int, accent: tuple[int, int, int]) -> None:
    """Draw a clean stylized Kiggy emblem (master colors, no leaf and no cap) inside a glowing badge."""
    overlay = Image.new("RGBA", base.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    cx, cy = center

    # Soft outer glow ring
    od.ellipse([cx - radius - 26, cy - radius - 26, cx + radius + 26, cy + radius + 26], fill=(*accent, 55))
    od.ellipse([cx - radius - 10, cy - radius - 10, cx + radius + 10, cy + radius + 10], outline=(*accent, 235), width=6)

    # Dark medallion backing
    od.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], fill=(16, 20, 28, 235))

    # Signature Kiggy torso (forest green #1E6B38) & warm golden face (#F5D245), no leaf/cap.
    green = (30, 107, 56, 255)
    yellow = (245, 210, 69, 255)
    hair = (44, 30, 22, 255)
    ink = (12, 16, 22, 255)

    # Shoulders / torso
    od.rounded_rectangle([cx - int(radius * 0.48), cy + int(radius * 0.14), cx + int(radius * 0.48), cy + int(radius * 0.72)], radius=24, fill=green, outline=ink, width=5)
    # Head (slightly rounded blocky stylized look)
    head_r = int(radius * 0.42)
    hx0, hy0, hx1, hy1 = cx - head_r, cy - int(radius * 0.56), cx + head_r, cy + int(radius * 0.22)
    od.rounded_rectangle([hx0, hy0, hx1, hy1], radius=22, fill=yellow, outline=ink, width=5)
    # Clean stylized hair tuft (no leaf, no cap)
    od.rounded_rectangle([hx0 - 2, hy0 - 6, hx1 + 2, hy0 + int(head_r * 0.52)], radius=18, fill=hair)
    od.polygon([(hx0 + 24, hy0 + int(head_r * 0.48)), (cx - 4, hy0 + int(head_r * 0.80)), (cx + 18, hy0 + int(head_r * 0.48))], fill=hair)
    # Expressive eyes & confident grin
    eye_y = cy - int(radius * 0.16)
    eye_dx = int(radius * 0.16)
    od.ellipse([cx - eye_dx - 9, eye_y - 11, cx - eye_dx + 9, eye_y + 11], fill=ink)
    od.ellipse([cx + eye_dx - 9, eye_y - 11, cx + eye_dx + 9, eye_y + 11], fill=ink)
    od.ellipse([cx - eye_dx - 3, eye_y - 7, cx - eye_dx + 3, eye_y - 1], fill=(255, 255, 255, 255))
    od.ellipse([cx + eye_dx - 3, eye_y - 7, cx + eye_dx + 3, eye_y - 1], fill=(255, 255, 255, 255))
    od.arc([cx - 26, eye_y + 10, cx + 26, eye_y + 42], start=15, end=165, fill=ink, width=6)

    base.alpha_composite(overlay)


def generate_thumbnail(episode: dict, out_path: Path, size: tuple[int, int] = (1280, 720)) -> Path:
    w, h = size
    theme = episode.get("visual_theme") or {}
    bg_hex = _hex_to_rgb(theme.get("bgHex", "#141A26"), (20, 26, 38))
    accent = _hex_to_rgb(theme.get("accent", "#FFB347"), (255, 179, 71))
    top_rgb = _blend(bg_hex, accent, 0.22)
    bottom_rgb = _blend(bg_hex, (8, 10, 16), 0.55)

    img = _draw_gradient_bg(size, top_rgb, bottom_rgb).convert("RGBA")

    # Subtle diagonal accent rays
    rays = Image.new("RGBA", size, (0, 0, 0, 0))
    rd = ImageDraw.Draw(rays)
    rd.polygon([(int(w * 0.50), 0), (int(w * 0.78), 0), (int(w * 0.96), h), (int(w * 0.62), h)], fill=(*accent, 28))
    rd.polygon([(int(w * 0.80), 0), (w, 0), (w, h), (int(w * 0.92), h)], fill=(*accent, 18))
    rays = rays.filter(ImageFilter.GaussianBlur(radius=18))
    img.alpha_composite(rays)

    # Backdrop-matched silhouette layer
    sil = Image.new("RGBA", size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sil)
    _draw_backdrop_silhouette(sd, w, h, str(episode.get("backdrop") or "town"), (*_blend(bg_hex, (0, 0, 0), 0.62), 215))
    img.alpha_composite(sil)

    # Left dark readability scrim
    scrim = Image.new("RGBA", size, (0, 0, 0, 0))
    scd = ImageDraw.Draw(scrim)
    for x in range(int(w * 0.74)):
        alpha = int(175 * max(0.0, 1.0 - (x / (w * 0.74)) ** 1.6))
        scd.line([(x, 0), (x, h)], fill=(8, 11, 18, alpha))
    img.alpha_composite(scrim)

    # Kiggy medallion on the right third
    _draw_kiggy_emblem(img, (int(w * 0.80), int(h * 0.48)), radius=int(h * 0.27), accent=accent)

    draw = ImageDraw.Draw(img)
    pad_x = 64

    # Track pill + duration pill
    track = str(episode.get("track") or "physics").lower()
    track_label = "WEIRD RULES" if track == "weird_rules" else "REAL PHYSICS"
    duration_min = int(episode.get("target_minutes") or episode.get("estimated_minutes") or 60)
    dur_label = f"{duration_min} MIN STORY"

    pill_font = _load_font(28, bold=True)
    px = pad_x
    py = 62

    tb = draw.textbbox((0, 0), track_label, font=pill_font)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    draw.rounded_rectangle([px, py, px + tw + 40, py + th + 22], radius=16, fill=(*accent, 255))
    draw.text((px + 20, py + 8), track_label, font=pill_font, fill=(14, 18, 24, 255))
    px += tw + 56

    db = draw.textbbox((0, 0), dur_label, font=pill_font)
    dw, dh = db[2] - db[0], db[3] - db[1]
    draw.rounded_rectangle([px, py, px + dw + 40, py + dh + 22], radius=16, fill=(24, 30, 42, 235), outline=(*accent, 200), width=3)
    draw.text((px + 20, py + 8), dur_label, font=pill_font, fill=(248, 250, 252, 255))

    # Storytelling style sub-label if present
    style = episode.get("storytelling_style") or {}
    style_label = str(style.get("label") or "").upper().strip()
    if style_label:
        sub_font = _load_font(24, bold=True)
        draw.text((pad_x, py + th + 48), f"STYLE: {style_label}", font=sub_font, fill=(*accent, 240))

    # Main wrapped headline — auto-scale to avoid awkward mid-word truncation
    title = _clean_title(str(episode.get("title") or "Kiggy's Next Big Test")).upper()
    max_text_w = int(w * 0.56)
    lines: list[str] = []
    title_font_size = 54
    title_font = _load_font(title_font_size, bold=True)
    for candidate_size in (74, 66, 58, 52, 46):
        candidate_font = _load_font(candidate_size, bold=True)
        wrapped = _wrap_text(draw, title, candidate_font, max_width=max_text_w, max_lines=3)
        if not wrapped[-1].endswith("..."):
            title_font_size = candidate_size
            title_font = candidate_font
            lines = wrapped
            break
    if not lines:
        title_font_size = 46
        title_font = _load_font(title_font_size, bold=True)
        lines = _wrap_text(draw, title, title_font, max_width=max_text_w, max_lines=4)

    line_h = int(title_font_size * 1.16)
    y_cursor = int(h * 0.30)
    for line in lines:
        # Drop shadow
        draw.text((pad_x + 5, y_cursor + 6), line, font=title_font, fill=(0, 0, 0, 210))
        # Main text with dark stroke for mobile thumbnail clarity
        draw.text(
            (pad_x, y_cursor),
            line,
            font=title_font,
            fill=(255, 255, 255, 255),
            stroke_width=4,
            stroke_fill=(10, 14, 20, 255),
        )
        y_cursor += line_h

    # Bottom accent bar + episode metadata
    draw.rectangle([0, h - 14, w, h], fill=(*accent, 255))
    footer_font = _load_font(24, bold=False)
    ep_id = str(episode.get("id") or "longform")
    mood = str(episode.get("music_mood") or "curious").upper()
    draw.text((pad_x, h - 62), f"@wiggykiwi  |  {ep_id}  |  {mood}", font=footer_font, fill=(226, 232, 240, 230))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    rgb = img.convert("RGB")
    for quality in (92, 86, 78, 70):
        rgb.save(out_path, format="JPEG", quality=quality, optimize=True, progressive=True)
        if out_path.stat().st_size <= MAX_BYTES:
            break
    return out_path


def main() -> int:
    ap = argparse.ArgumentParser(description="Generate a 1280x720 JPEG cover thumbnail for a long-form episode.")
    ap.add_argument("--episode-json", required=True, help="Path to episode.json")
    ap.add_argument("--out", required=True, help="Output JPEG thumbnail path")
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--height", type=int, default=720)
    args = ap.parse_args()

    episode_path = Path(args.episode_json)
    episode = json.loads(episode_path.read_text(encoding="utf-8"))
    out_path = generate_thumbnail(episode, Path(args.out), size=(args.width, args.height))
    print(f"Generated thumbnail: {out_path} ({args.width}x{args.height}, {out_path.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
