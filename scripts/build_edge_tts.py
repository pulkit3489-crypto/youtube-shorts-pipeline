#!/usr/bin/env python3
"""
Free Edge TTS voiceover generator + exact WordBoundary timestamps + -14 LUFS ffmpeg mix.
Outputs:
  - public/mix.wav  (48 kHz stereo PCM, voice + subtle atmospheric drone, loudnorm -14 LUFS)
  - src/words.json  ([{w, s, e}, ...] aligned to the exact input word slots so cues.ts stays synced)
"""
import argparse
import asyncio
import json
import re
import subprocess
import tempfile
from pathlib import Path

import edge_tts


def norm(tok: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", tok.lower())


def align_words(script_tokens: list[str], events: list[dict], total_dur: float) -> list[dict]:
    """Align Edge TTS WordBoundary events onto exact script_tokens (handling hyphens like brand-new)."""
    if not events:
        step = total_dur / max(1, len(script_tokens))
        return [{"w": t, "s": round(i * step, 3), "e": round((i + 1) * step, 3)} for i, t in enumerate(script_tokens)]

    out = []
    ei = 0
    for ti, tok in enumerate(script_tokens):
        want = norm(tok)
        if ei >= len(events):
            prev_e = out[-1]["e"] if out else 0.0
            out.append({"w": tok, "s": round(prev_e, 3), "e": round(min(total_dur, prev_e + 0.18), 3)})
            continue

        start = events[ei]["s"]
        end = events[ei]["e"]
        acc = norm(events[ei]["w"])
        ei += 1
        # Merge split sub-tokens (e.g. "brand" + "new" -> "brand-new")
        while acc and want and len(acc) < len(want) and want.startswith(acc) and ei < len(events):
            end = events[ei]["e"]
            acc += norm(events[ei]["w"])
            ei += 1
        out.append({"w": tok, "s": round(start, 3), "e": round(max(start + 0.05, end), 3)})
    return out


async def synthesize(text: str, voice: str, rate: str, pitch: str, mp3_path: Path) -> list[dict]:
    comm = edge_tts.Communicate(text, voice=voice, rate=rate, pitch=pitch, boundary="WordBoundary")
    events = []
    with mp3_path.open("wb") as f:
        async for chunk in comm.stream():
            ctype = chunk.get("type")
            if ctype == "audio":
                f.write(chunk["data"])
            elif ctype == "WordBoundary":
                s = chunk["offset"] / 10_000_000.0
                d = chunk["duration"] / 10_000_000.0
                events.append({"w": chunk["text"], "s": s, "e": s + d})
    return events


def ffprobe_duration(path: Path) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path),
    ], text=True).strip()
    return float(out)


MOOD_CHOICES = ("curious", "comedy", "emotional", "horror", "thriller", "bittersweet")


def _mood_bed_filter(mood: str, total: float) -> tuple[str, list[str]]:
    """Return ffmpeg filter chain segments and labels for a subtle mood-matched procedural music bed."""
    fade_out_st = max(0.1, total - 0.85)
    m = (mood or "curious").lower().strip()
    if m == "horror":
        # Eerie detuned low tritone beating drone + slow creepy swell
        segs = (
            f"sine=frequency=55:duration={total}:sample_rate=48000,"
            f"lowpass=f=150,tremolo=f=0.35:d=0.45,volume=0.05,"
            f"afade=t=in:st=0:d=0.6,afade=t=out:st={fade_out_st:.3f}:d=0.85[b1];"
            f"sine=frequency=58.3:duration={total}:sample_rate=48000,"
            f"lowpass=f=160,volume=0.032,"
            f"afade=t=in:st=0:d=0.8,afade=t=out:st={fade_out_st:.3f}:d=0.85[b2];"
            f"sine=frequency=116.5:duration={total}:sample_rate=48000,"
            f"lowpass=f=240,tremolo=f=0.22:d=0.6,volume=0.016,"
            f"afade=t=in:st=0:d=1.0,afade=t=out:st={fade_out_st:.3f}:d=0.85[b3];"
        )
        return segs, ["[b1]", "[b2]", "[b3]"]
    if m == "thriller":
        # Tense heartbeat-style suspense pulse under crisp voice
        segs = (
            f"sine=frequency=65.4:duration={total}:sample_rate=48000,"
            f"lowpass=f=170,tremolo=f=1.65:d=0.72,volume=0.048,"
            f"afade=t=in:st=0:d=0.3,afade=t=out:st={fade_out_st:.3f}:d=0.8[b1];"
            f"sine=frequency=98.0:duration={total}:sample_rate=48000,"
            f"lowpass=f=220,tremolo=f=0.82:d=0.5,volume=0.025,"
            f"afade=t=in:st=0:d=0.4,afade=t=out:st={fade_out_st:.3f}:d=0.8[b2];"
            f"sine=frequency=130.8:duration={total}:sample_rate=48000,"
            f"lowpass=f=300,volume=0.014,"
            f"afade=t=in:st=0:d=0.6,afade=t=out:st={fade_out_st:.3f}:d=0.8[b3];"
        )
        return segs, ["[b1]", "[b2]", "[b3]"]
    if m == "emotional":
        # Warm soft A-minor sustained pad with gentle breathing swell
        segs = (
            f"sine=frequency=220.0:duration={total}:sample_rate=48000,"
            f"lowpass=f=420,tremolo=f=0.18:d=0.35,volume=0.026,"
            f"afade=t=in:st=0:d=0.9,afade=t=out:st={fade_out_st:.3f}:d=0.85[b1];"
            f"sine=frequency=261.6:duration={total}:sample_rate=48000,"
            f"lowpass=f=460,tremolo=f=0.14:d=0.3,volume=0.022,"
            f"afade=t=in:st=0:d=1.1,afade=t=out:st={fade_out_st:.3f}:d=0.85[b2];"
            f"sine=frequency=329.6:duration={total}:sample_rate=48000,"
            f"lowpass=f=500,volume=0.015,"
            f"afade=t=in:st=0:d=1.3,afade=t=out:st={fade_out_st:.3f}:d=0.85[b3];"
        )
        return segs, ["[b1]", "[b2]", "[b3]"]
    if m == "bittersweet":
        # Wistful G-major7 / gentle warm swell pad
        segs = (
            f"sine=frequency=146.8:duration={total}:sample_rate=48000,"
            f"lowpass=f=280,tremolo=f=0.16:d=0.35,volume=0.032,"
            f"afade=t=in:st=0:d=0.9,afade=t=out:st={fade_out_st:.3f}:d=0.85[b1];"
            f"sine=frequency=246.9:duration={total}:sample_rate=48000,"
            f"lowpass=f=440,volume=0.018,"
            f"afade=t=in:st=0:d=1.2,afade=t=out:st={fade_out_st:.3f}:d=0.85[b2];"
            f"sine=frequency=293.7:duration={total}:sample_rate=48000,"
            f"lowpass=f=480,tremolo=f=0.20:d=0.3,volume=0.016,"
            f"afade=t=in:st=0:d=1.0,afade=t=out:st={fade_out_st:.3f}:d=0.85[b3];"
        )
        return segs, ["[b1]", "[b2]", "[b3]"]
    if m == "comedy":
        # Bright playful bouncy major triad pulse (light & quirky under voice)
        segs = (
            f"sine=frequency=261.6:duration={total}:sample_rate=48000,"
            f"lowpass=f=600,tremolo=f=2.4:d=0.78,volume=0.022,"
            f"afade=t=in:st=0:d=0.2,afade=t=out:st={fade_out_st:.3f}:d=0.7[b1];"
            f"sine=frequency=329.6:duration={total}:sample_rate=48000,"
            f"lowpass=f=680,tremolo=f=1.2:d=0.65,volume=0.018,"
            f"afade=t=in:st=0:d=0.25,afade=t=out:st={fade_out_st:.3f}:d=0.7[b2];"
            f"sine=frequency=392.0:duration={total}:sample_rate=48000,"
            f"lowpass=f=760,tremolo=f=3.2:d=0.7,volume=0.012,"
            f"afade=t=in:st=0:d=0.3,afade=t=out:st={fade_out_st:.3f}:d=0.7[b3];"
        )
        return segs, ["[b1]", "[b2]", "[b3]"]
    # Default "curious" (Real Physics): warm-dark low fifth + soft shimmer
    segs = (
        f"sine=frequency=55:duration={total}:sample_rate=48000,"
        f"lowpass=f=180,volume=0.045,afade=t=in:st=0:d=0.4,afade=t=out:st={fade_out_st:.3f}:d=0.7[b1];"
        f"sine=frequency=82.4:duration={total}:sample_rate=48000,"
        f"lowpass=f=220,volume=0.025,afade=t=in:st=0:d=0.5,afade=t=out:st={fade_out_st:.3f}:d=0.7[b2];"
        f"sine=frequency=164.8:duration={total}:sample_rate=48000,"
        f"lowpass=f=320,tremolo=f=0.4:d=0.25,volume=0.010,afade=t=in:st=0:d=0.6,afade=t=out:st={fade_out_st:.3f}:d=0.7[b3];"
    )
    return segs, ["[b1]", "[b2]", "[b3]"]


def build_mix_wav(mp3_path: Path, out_wav: Path, duration: float, mood: str = "curious", pad_tail: float = 0.85) -> None:
    total = round(duration + pad_tail, 3)
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    bed_segs, bed_labels = _mood_bed_filter(mood, total)
    inputs_count = 1 + len(bed_labels)
    fc = (
        f"[0:a]aresample=48000,apad=pad_dur={pad_tail}[vox];"
        f"{bed_segs}"
        f"[vox]{''.join(bed_labels)}amix=inputs={inputs_count}:duration=first:normalize=0,"
        f"loudnorm=I=-14:TP=-1.5:LRA=7[out]"
    )
    subprocess.run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(mp3_path),
        "-filter_complex", fc,
        "-map", "[out]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le",
        str(out_wav),
    ], check=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--text", required=True, help="Exact narration text")
    ap.add_argument("--voice", default="en-US-AndrewNeural")
    ap.add_argument("--rate", default="+18%")
    ap.add_argument("--pitch", default="-2Hz")
    ap.add_argument("--mood", default="curious", choices=list(MOOD_CHOICES), help="Procedural background music mood")
    ap.add_argument("--out-wav", required=True)
    ap.add_argument("--out-words", required=True)
    args = ap.parse_args()

    script_tokens = args.text.split()
    with tempfile.TemporaryDirectory() as td:
        mp3 = Path(td) / "voice.mp3"
        events = asyncio.run(synthesize(args.text, args.voice, args.rate, args.pitch, mp3))
        dur = ffprobe_duration(mp3)
        aligned = align_words(script_tokens, events, dur)
        Path(args.out_words).write_text(json.dumps(aligned), encoding="utf-8")
        build_mix_wav(mp3, Path(args.out_wav), dur, mood=args.mood)
        print(f"Edge TTS OK: {len(aligned)} words, {dur:.2f}s voice, mood={args.mood} -> {args.out_wav}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
