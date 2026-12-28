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
    alt_voice = "en-US-GuyNeural" if voice != "en-US-GuyNeural" else "en-US-DavisNeural"
    # On ConnectionClosedBeforeAudio, fail over quickly to the alternate voice instead of
    # retrying the same failing voice with long sleeps.
    voice_plan = [voice, alt_voice, alt_voice]
    last_err: Exception | None = None
    for attempt, chosen_voice in enumerate(voice_plan, start=1):
        try:
            comm = edge_tts.Communicate(text, voice=chosen_voice, rate=rate, pitch=pitch, boundary="WordBoundary")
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
            if mp3_path.exists() and mp3_path.stat().st_size > 1000:
                if chosen_voice != voice:
                    print(f"WARN: Edge TTS fell back to voice '{chosen_voice}' after attempt {attempt - 1}.", flush=True)
                return events
            raise RuntimeError("Edge TTS returned empty audio stream.")
        except Exception as exc:
            last_err = exc
            if mp3_path.exists():
                mp3_path.unlink(missing_ok=True)
            err_name = type(exc).__name__
            print(f"WARN: Edge TTS attempt {attempt}/{len(voice_plan)} ({chosen_voice}) failed: {err_name}", flush=True)
            if attempt < len(voice_plan):
                next_voice = voice_plan[attempt]
                # Fast failover when switching voices or on ConnectionClosedBeforeAudio; short backoff on same-voice retry.
                delay = 0.5 if (next_voice != chosen_voice or "ConnectionClosed" in err_name) else 2.0
                await asyncio.sleep(delay)
    raise RuntimeError(f"Edge TTS failed after {len(voice_plan)} attempts: {last_err}")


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


def build_mix_wav(mp3_path: Path, out_wav: Path, duration: float, mood: str = "curious", pad_tail: float = 0.85, pause_intervals: list[tuple[float, float]] | None = None) -> None:
    total = round(duration + pad_tail, 3)
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    bed_segs, bed_labels = _mood_bed_filter(mood, total)
    inputs_count = 1 + len(bed_labels)
    duck_filters = ""
    mix_labels = []
    for index, label in enumerate(bed_labels):
        if pause_intervals:
            silence_expr = "+".join(
                f"between(t,{start:.3f},{end:.3f})" for start, end in pause_intervals
            )
            duck_filters += f"{label}volume='if({silence_expr},0,1)'[duck{index}];"
            mix_labels.append(f"[duck{index}]")
        else:
            mix_labels.append(label)
    fc = (
        f"[0:a]aresample=48000,apad=pad_dur={pad_tail}[vox];"
        f"{bed_segs}{duck_filters}"
        f"[vox]{''.join(mix_labels)}amix=inputs={inputs_count}:duration=first:normalize=0,"
        f"loudnorm=I=-14:TP=-1.5:LRA=7[out]"
    )
    subprocess.run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(mp3_path),
        "-filter_complex", fc,
        "-map", "[out]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le",
        str(out_wav),
    ], check=True)


def split_text_chunks(text: str, max_words: int = 850) -> list[str]:
    """Split long narration text on paragraph/sentence boundaries for reliable Edge TTS streaming."""
    words = text.split()
    if len(words) <= max_words:
        return [text]
    chunks: list[str] = []
    cur: list[str] = []
    cur_len = 0
    for para in re.split(r"\n{2,}", text.strip()):
        p = para.strip()
        if not p:
            continue
        pw = p.split()
        if len(pw) > max_words:
            sentences = re.split(r"(?<=[.!?])\s+", p)
            for s in sentences:
                sw = len(s.split())
                if cur and cur_len + sw > max_words:
                    chunks.append(" ".join(cur))
                    cur, cur_len = [], 0
                cur.append(s)
                cur_len += sw
        else:
            if cur and cur_len + len(pw) > max_words:
                chunks.append(" ".join(cur))
                cur, cur_len = [], 0
            cur.append(p)
            cur_len += len(pw)
    if cur:
        chunks.append(" ".join(cur))
    return chunks or [text]




def parse_directed_segments(directed_text: str, plain_text: str) -> list[tuple[str, float]]:
    """Extract the single authored silence beat while keeping spoken words identical to narration_plain."""
    pause_pattern = re.compile(r"\[pause\s+([0-9]+(?:\.[0-9]+)?)s\]", re.IGNORECASE)
    matches = list(pause_pattern.finditer(directed_text or ""))
    if len(matches) != 1 or abs(float(matches[0].group(1)) - 0.4) > 0.001:
        return []
    raw_parts = pause_pattern.split(directed_text, maxsplit=1)
    if len(raw_parts) != 3:
        return []
    clean_parts = [
        re.sub(r"\[[^\]]+\]", " ", part).strip()
        for part in (raw_parts[0], raw_parts[2])
    ]
    clean_parts = [re.sub(r"\s+", " ", part) for part in clean_parts]
    if not all(clean_parts):
        return []
    plain_tokens = [norm(token) for token in plain_text.split() if norm(token)]
    directed_tokens = [norm(token) for part in clean_parts for token in part.split() if norm(token)]
    if plain_tokens != directed_tokens:
        return []
    return [(clean_parts[0], 0.4), (clean_parts[1], 0.0)]


def concat_audio_parts(parts: list[Path], output: Path) -> None:
    if not parts:
        raise ValueError("No audio parts to concatenate.")
    list_file = output.with_suffix(".concat.txt")
    list_file.write_text(
        "\n".join(f"file '{part.as_posix()}'" for part in parts),
        encoding="utf-8",
    )
    subprocess.run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", str(list_file),
        "-c", "copy", str(output),
    ], check=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--text", help="Exact narration text")
    ap.add_argument("--text-file", help="Path to UTF-8 file containing narration text (preferred for 1-hour drafts)")
    ap.add_argument("--directed-text-file", help="Optional directed narration file; inserts its exact 0.4s silence beat when words match plain narration")
    ap.add_argument("--voice", default="en-US-DavisNeural")
    ap.add_argument("--rate", default="+20%")
    ap.add_argument("--pitch", default="+0Hz")
    ap.add_argument("--mood", default="curious", choices=list(MOOD_CHOICES), help="Procedural background music mood")
    ap.add_argument("--out-wav", required=True)
    ap.add_argument("--out-words", required=True)
    args = ap.parse_args()

    if args.text_file:
        full_text = Path(args.text_file).read_text(encoding="utf-8").strip()
    elif args.text:
        full_text = args.text.strip()
    else:
        raise SystemExit("Provide --text or --text-file.")

    directed_segments = []
    if args.directed_text_file:
        directed_path = Path(args.directed_text_file)
        if directed_path.is_file():
            directed_segments = parse_directed_segments(
                directed_path.read_text(encoding="utf-8"),
                full_text,
            )
        if not directed_segments:
            print("WARN: Directed narration did not match plain narration or lacked exactly one 0.4s pause; using continuous voiceover.")

    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        aligned: list[dict] = []
        pause_intervals: list[tuple[float, float]] = []

        if directed_segments:
            audio_parts: list[Path] = []
            offset = 0.0
            for segment_index, (segment_text, pause_after) in enumerate(directed_segments, start=1):
                for chunk_index, chunk_text in enumerate(split_text_chunks(segment_text, max_words=850), start=1):
                    mp3_part = td_path / f"segment_{segment_index:02d}_{chunk_index:02d}.mp3"
                    wav_part = td_path / f"segment_{segment_index:02d}_{chunk_index:02d}.wav"
                    events = asyncio.run(synthesize(chunk_text, args.voice, args.rate, args.pitch, mp3_part))
                    subprocess.run([
                        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                        "-i", str(mp3_part), "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le",
                        str(wav_part),
                    ], check=True)
                    part_dur = ffprobe_duration(wav_part)
                    part_words = align_words(chunk_text.split(), events, part_dur)
                    for word in part_words:
                        aligned.append({"w": word["w"], "s": round(word["s"] + offset, 3), "e": round(word["e"] + offset, 3)})
                    audio_parts.append(wav_part)
                    offset += part_dur
                if pause_after > 0:
                    silence = td_path / f"pause_{segment_index:02d}.wav"
                    subprocess.run([
                        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                        "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                        "-t", f"{pause_after:.3f}", "-c:a", "pcm_s16le", str(silence),
                    ], check=True)
                    pause_intervals.append((round(offset, 3), round(offset + pause_after, 3)))
                    audio_parts.append(silence)
                    offset += pause_after
            voice_source = td_path / "voice_with_pause.wav"
            concat_audio_parts(audio_parts, voice_source)
            dur = ffprobe_duration(voice_source)
        else:
            chunks = split_text_chunks(full_text, max_words=850)
            if len(chunks) == 1:
                voice_source = td_path / "voice.mp3"
                events = asyncio.run(synthesize(chunks[0], args.voice, args.rate, args.pitch, voice_source))
                dur = ffprobe_duration(voice_source)
                aligned = align_words(chunks[0].split(), events, dur)
            else:
                part_mp3s: list[Path] = []
                offset = 0.0
                for idx, chunk_text in enumerate(chunks, start=1):
                    part = td_path / f"part_{idx:02d}.mp3"
                    events = asyncio.run(synthesize(chunk_text, args.voice, args.rate, args.pitch, part))
                    part_dur = ffprobe_duration(part)
                    part_words = align_words(chunk_text.split(), events, part_dur)
                    for word in part_words:
                        aligned.append({"w": word["w"], "s": round(word["s"] + offset, 3), "e": round(word["e"] + offset, 3)})
                    part_mp3s.append(part)
                    offset += part_dur
                    print(f"    TTS chunk {idx}/{len(chunks)}: {len(part_words)} words, {part_dur:.1f}s")
                voice_source = td_path / "voice.mp3"
                concat_audio_parts(part_mp3s, voice_source)
                dur = ffprobe_duration(voice_source)

        Path(args.out_words).write_text(json.dumps(aligned), encoding="utf-8")
        build_mix_wav(voice_source, Path(args.out_wav), dur, mood=args.mood, pause_intervals=pause_intervals)
        print(f"Edge TTS OK: {len(aligned)} words, {dur:.2f}s voice, mood={args.mood} -> {args.out_wav}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
