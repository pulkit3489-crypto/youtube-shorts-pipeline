from __future__ import annotations

import json
import sys
from pathlib import Path

REQUIRED = {"episode_id", "title", "format", "character", "scenes"}
SCENE_REQUIRED = {"id", "duration_seconds", "visual", "camera", "motion", "audio"}
AUDIO_REQUIRED = {"voiceover", "music_mood", "sfx"}


def validate(data: object) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["episode must be a JSON object"]
    missing = REQUIRED - data.keys()
    errors.extend(f"missing episode field: {key}" for key in sorted(missing))
    if data.get("format") != "9:16":
        errors.append("format must be 9:16")
    character = data.get("character")
    if not isinstance(character, dict) or character.get("identity_lock") is not True:
        errors.append("character.identity_lock must be true")
    scenes = data.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        errors.append("scenes must be a non-empty array")
        return errors
    ids: set[str] = set()
    for index, scene in enumerate(scenes):
        prefix = f"scenes[{index}]"
        if not isinstance(scene, dict):
            errors.append(f"{prefix} must be an object")
            continue
        for key in sorted(SCENE_REQUIRED - scene.keys()):
            errors.append(f"{prefix} missing field: {key}")
        scene_id = scene.get("id")
        if isinstance(scene_id, str):
            if scene_id in ids:
                errors.append(f"duplicate scene id: {scene_id}")
            ids.add(scene_id)
        duration = scene.get("duration_seconds")
        if not isinstance(duration, (int, float)) or not 0 < duration <= 15:
            errors.append(f"{prefix}.duration_seconds must be greater than 0 and at most 15")
        for key in ("visual", "camera"):
            if not isinstance(scene.get(key), str) or not scene[key].strip():
                errors.append(f"{prefix}.{key} must be a non-empty string")
        motion = scene.get("motion")
        if not isinstance(motion, list) or not motion or not all(isinstance(x, str) and x.strip() for x in motion):
            errors.append(f"{prefix}.motion must contain at least one described motion")
        audio = scene.get("audio")
        if not isinstance(audio, dict):
            errors.append(f"{prefix}.audio must be an object")
        else:
            for key in sorted(AUDIO_REQUIRED - audio.keys()):
                errors.append(f"{prefix}.audio missing field: {key}")
            if not isinstance(audio.get("sfx"), list):
                errors.append(f"{prefix}.audio.sfx must be an array")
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
