#!/usr/bin/env python3
"""Download the free CC0 Quaternius packs used by the visual asset resolver.

Only the public Standard/free Godot Asset Store releases are downloaded.
Paid Pro/Source archives are never requested. Archives are cached by Actions
and extracted safely under assets/external/<pack-id>/.
"""
from __future__ import annotations

import io
import os
import shutil
import sys
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "assets" / "external"
PACKS = {
    "quaternius-stylized-nature": {
        "url": "https://store.godotengine.org/asset/quaternius/stylized-nature-megakit/download/31/",
        "minimum_bytes": 10_000_000,
    },
    "quaternius-modular-sci-fi": {
        "url": "https://store.godotengine.org/asset/quaternius/modular-sci-fi-megakit/download/143/",
        "minimum_bytes": 5_000_000,
    },
}


def has_models(folder: Path) -> bool:
    return any(folder.rglob("*.glb")) or any(folder.rglob("*.gltf"))


def safe_extract(archive: zipfile.ZipFile, target: Path) -> None:
    target_resolved = target.resolve()
    for member in archive.infolist():
        name = member.filename.replace("\\", "/")
        relative = PurePosixPath(name)
        if relative.is_absolute() or ".." in relative.parts:
            raise RuntimeError(f"Unsafe path in asset archive: {member.filename}")
        output = (target / Path(*relative.parts)).resolve()
        if target_resolved not in output.parents and output != target_resolved:
            raise RuntimeError(f"Archive path escapes destination: {member.filename}")
    archive.extractall(target)


def download(url: str, minimum_bytes: int) -> bytes:
    last_error = None
    for attempt in range(1, 4):
        try:
            request = urllib.request.Request(
                url,
                headers={"User-Agent": "WikiKiwi-ShortsPipeline/1.0"},
            )
            with urllib.request.urlopen(request, timeout=90) as response:
                data = response.read()
            if len(data) < minimum_bytes:
                raise RuntimeError(
                    f"Download too small ({len(data)} bytes); expected at least {minimum_bytes}"
                )
            if not data.startswith(b"PK\\x03\\x04"):
                raise RuntimeError("Asset endpoint did not return a ZIP archive")
            return data
        except Exception as exc:  # noqa: BLE001 - retry network and archive endpoint errors
            last_error = exc
            print(f"ASSET_DOWNLOAD_RETRY attempt={attempt}/3 error={exc}", flush=True)
            if attempt < 3:
                time.sleep(attempt * 5)
    raise RuntimeError(f"Could not download official free asset archive: {last_error}")


def install(pack_id: str, metadata: dict[str, object]) -> int:
    target = DEST / pack_id
    if target.exists() and has_models(target):
        count = sum(1 for p in target.rglob("*.glb")) + sum(1 for p in target.rglob("*.gltf"))
        print(f"ASSET_PACK_CACHE_HIT pack={pack_id} models={count}", flush=True)
        return count

    target.mkdir(parents=True, exist_ok=True)
    payload = download(str(metadata["url"]), int(metadata["minimum_bytes"]))
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        safe_extract(archive, target)

    if not has_models(target):
        raise RuntimeError(f"Downloaded {pack_id} archive contains no GLB/GLTF models")
    count = sum(1 for p in target.rglob("*.glb")) + sum(1 for p in target.rglob("*.gltf"))
    print(f"ASSET_PACK_INSTALLED pack={pack_id} models={count} bytes={len(payload)}", flush=True)
    return count


def main() -> int:
    DEST.mkdir(parents=True, exist_ok=True)
    total = 0
    failures = []
    for pack_id, metadata in PACKS.items():
        try:
            total += install(pack_id, metadata)
        except Exception as exc:  # keep production render available via semantic fallback
            failures.append((pack_id, str(exc)))
            print(f"::warning::ASSET_PACK_UNAVAILABLE pack={pack_id}: {exc}", flush=True)
    print(f"ASSET_LIBRARY_READY models={total} packs={len(PACKS) - len(failures)}", flush=True)
    if failures:
        print("Some packs could not be downloaded; semantic asset fallback remains enabled.", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
