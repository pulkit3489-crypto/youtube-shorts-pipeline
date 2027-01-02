from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

EPISODE_FIELDS = {"episode_id", "title", "format", "character", "scenes"}
CHARACTER_FIELDS = {"identity_lock", "reference"}
SCENE_FIELDS = {"id", "duration_seconds", "visual", "camera", "motion", "audio"}
AUDIO_FIELDS = {"voiceover", "music_mood", "sfx"}


def _object_fields(value: Any, expected: set[str], prefix: str, errors: list[str]) -> None:
    if not isinstance(value, dict):
        errors.append(f"{prefix} must be an object")
        return
    for key in sorted(expected - value.keys()):
        errors.append(f"{prefix} missing field: {key}")
    for key in sorted(value.keys() - expected):
        errors.append(f"{prefix} contains unsupported field: {key}")


def _non_empty_string(value: Any, prefix: str, errors: list[str], minimum: int = 1) -> None:
    if not isinstance(value, str) or len(value.strip()) < minimum:
        errors.append(f"{prefix} must be a non-empty string (minimum {minimum} characters)")


def validate(data: object) -> list[str]:
    errors: list[str] = []
    _object_fields(data, EPISODE_FIELDS, "episode", errors)
    if not isinstance(data, dict):
        return errors

    for key in ("episode_id", "title"):
        _non_empty_string(data.get(key), key, errors)
    if data.get("format") != "9:16":
        errors.append("format must be 9:16")

    character = data.get("character")
    before = len(errors)
    _object_fields(character, CHARACTER_FIELDS, "character", errors)
    if isinstance(character, dict):
        if character.get("identity_lock") is not True:
            errors.append("character.identity_lock must be true")
        _non_empty_string(character.get("reference"), "character.reference", errors)

    scenes = data.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        errors.append("scenes must be a non-empty array")
        return errors

    ids: set[str] = set()
    for index, scene in enumerate(scenes):
        prefix = f"scenes[{index}]"
        _object_fields(scene, SCENE_FIELDS, prefix, errors)
        if not isinstance(scene, dict):
            continue

        scene_id = scene.get("id")
        _non_empty_string(scene_id, f"{prefix}.id", errors)
        if isinstance(scene_id, str) and scene_id.strip():
            if scene_id in ids:
                errors.append(f"duplicate scene id: {scene_id}")
            ids.add(scene_id)

        duration = scene.get("duration_seconds")
        if isinstance(duration, bool) or not isinstance(duration, (int, float)) or not 0 < duration <= 15:
            errors.append(f"{prefix}.duration_seconds must be greater than 0 and at most 15")

        _non_empty_string(scene.get("visual"), f"{prefix}.visual", errors, minimum=12)
        _non_empty_string(scene.get("camera"), f"{prefix}.camera", errors, minimum=3)

        motion = scene.get("motion")
        if not isinstance(motion, list) or not motion:
            errors.append(f"{prefix}.motion must contain at least one described motion")
        elif any(not isinstance(item, str) or not item.strip() for item in motion):
            errors.append(f"{prefix}.motion entries must be non-empty strings")

        audio = scene.get("audio")
        _object_fields(audio, AUDIO_FIELDS, f"{prefix}.audio", errors)
        if isinstance(audio, dict):
            _non_empty_string(audio.get("voiceover"), f"{prefix}.audio.voiceover", errors)
            _non_empty_string(audio.get("music_mood"), f"{prefix}.audio.music_mood", errors)
            sfx = audio.get("sfx")
            if not isinstance(sfx, list):
                errors.append(f"{prefix}.audio.sfx must be an array")
            elif any(not isinstance(item, str) or not item.strip() for item in sfx):
                errors.append(f"{prefix}.audio.sfx entries must be non-empty strings")

    return errors


def main() -> int:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("pipeline/examples/proof-scene.json")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"INPUT ERROR: {exc}", file=sys.stderr)
        return 2
    errors = validate(data)
    if errors:
        print("SCENE CONTRACT FAILED")
        print("\n".join(f"- {error}" for error in errors))
        return 1
    print(f"SCENE CONTRACT PASSED: {data['episode_id']} ({len(data['scenes'])} scenes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
