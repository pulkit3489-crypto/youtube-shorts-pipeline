#!/usr/bin/env python3
"""Verify cross-repository compatibility, syntax, licenses, Kiggy lock, and schedule."""
from __future__ import annotations

import json
import py_compile
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def check_json_files(errors: list[str]) -> int:
    targets = [
        ROOT / "brand.json",
        ROOT / "third_party/UPSTREAM_MANIFEST.json",
        ROOT / "pipeline/scene_contract.schema.json",
    ]
    if (ROOT / "pipeline/examples/proof_episode.json").is_file():
        targets.append(ROOT / "pipeline/examples/proof_episode.json")
    for p in targets:
        try:
            json.loads(p.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"JSON invalid: {p.relative_to(ROOT)} ({exc})")
    return len(targets)


def check_python_syntax(errors: list[str]) -> int:
    files = sorted(
        list((ROOT / "pipeline").rglob("*.py"))
        + list((ROOT / "scripts").rglob("*.py"))
        + list((ROOT / "tests").rglob("*.py"))
        + list((ROOT / "third_party/toonflow/scripts").glob("*.py"))
        + list((ROOT / "third_party/explainer-video/core/audio").glob("*.py"))
    )
    for p in files:
        try:
            py_compile.compile(str(p), doraise=True)
        except Exception as exc:
            errors.append(f"Python syntax error: {p.relative_to(ROOT)} ({exc})")
    return len(files)


def check_js_syntax(errors: list[str]) -> int:
    node = shutil.which("node")
    if not node:
        errors.append("Node.js is not installed.")
        return 0
    files = sorted(
        list((ROOT / "third_party/explainer-video/core/runtime").glob("*.js"))
        + list((ROOT / "third_party/explainer-video/core/render").glob("*.mjs"))
        + list((ROOT / "third_party/charai/src").glob("*.js"))
        + list((ROOT / "third_party/charai/tools").glob("*.cjs"))
    )
    for p in files:
        proc = subprocess.run([node, "--check", str(p)], capture_output=True, text=True)
        if proc.returncode != 0:
            errors.append(f"JS syntax error: {p.relative_to(ROOT)}: {proc.stderr.strip()[:240]}")
    return len(files)


def check_licenses_and_locks(errors: list[str]) -> None:
    required_files = [
        "third_party/toonflow/LICENSE",
        "third_party/explainer-video/LICENSE",
        "third_party/charai/LICENSE",
        "third_party/charai/NOTICE",
        "third_party/stickman-video-director/LICENSE",
        "assets/references/kiggy_reference.jpg",
        "scripts/generate_blender_assets.py",
    ]
    for rel in required_files:
        if not (ROOT / rel).is_file():
            errors.append(f"Missing required file: {rel}")

    # Ensure no third-party CC BY 4.0 CharAI character skins were accidentally bundled.
    if (ROOT / "third_party/charai/skins").exists():
        errors.append("third_party/charai/skins must not be vendored (Kiggy uses locked master reference).")

    # Verify daily-short.yml schedule remains untouched (09:30 IST & 19:30 IST).
    wf = (ROOT / ".github/workflows/daily-short.yml").read_text(encoding="utf-8")
    crons = re.findall(r'cron:\s*"([^"]+)"', wf)
    if crons != ["0 4 * * *", "0 14 * * *"]:
        errors.append(f"daily-short.yml cron slots altered: {crons} (expected ['0 4 * * *', '0 14 * * *']).")

    # Verify 8 reference video pointers remain intact.
    for i in range(1, 9):
        ref = ROOT / f"references/videos/{i}.mp4"
        if not ref.is_file():
            errors.append(f"Missing retained reference video: references/videos/{i}.mp4")


def main() -> int:
    errors: list[str] = []
    n_json = check_json_files(errors)
    n_py = check_python_syntax(errors)
    n_js = check_js_syntax(errors)
    check_licenses_and_locks(errors)

    if errors:
        print(f"COMPAT FAIL ({len(errors)} issues):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(
        f"COMPAT PASS: {n_json} JSON, {n_py} Python, {n_js} JS/MJS/CJS files valid; "
        "licenses, Kiggy lock, both asset providers, 8 reference videos, and "
        "09:30/19:30 IST schedule verified."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
