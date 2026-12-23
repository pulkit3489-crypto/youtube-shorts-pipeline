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


def build_mix_wav(mp3_path: Path, out_wav: Path, duration: float, pad_tail: float = 0.85) -> None:
    total = round(duration + pad_tail, 3)
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    # Subtle warm-dark low drone bed (55 Hz + 82.4 Hz soft fifth) under crisp voiceover, normalized to -14 LUFS.
    fc = (
        f"[0:a]aresample=48000,apad=pad_dur={pad_tail}[vox];"
        f"sine=frequency=55:duration={total}:sample_rate=48000,"
        f"lowpass=f=180,volume=0.045,afade=t=in:st=0:d=0.4,afade=t=out:st={max(0.1, total - 0.7):.3f}:d=0.7[b1];"
        f"sine=frequency=82.4:duration={total}:sample_rate=48000,"
        f"lowpass=f=220,volume=0.025,afade=t=in:st=0:d=0.5,afade=t=out:st={max(0.1, total - 0.7):.3f}:d=0.7[b2];"
        f"[vox][b1][b2]amix=inputs=3:duration=first:normalize=0,"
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
        build_mix_wav(mp3, Path(args.out_wav), dur)
        print(f"Edge TTS OK: {len(aligned)} words, {dur:.2f}s voice -> {args.out_wav}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
