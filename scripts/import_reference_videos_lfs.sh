#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT"
command -v git-lfs >/dev/null 2>&1 || { echo "Install Git LFS first: https://git-lfs.com/" >&2; exit 2; }
git lfs install
git lfs track "references/videos/*.mp4"
for f in Ref-1.mp4 Ref-2.mp4 Ref-3.mp4 Ref-4.mp4; do
  test -s "references/videos/$f" || { echo "Missing references/videos/$f" >&2; exit 3; }
done
git add .gitattributes references/videos/*.mp4
git commit -m "Add owner reference videos through Git LFS"
git push origin HEAD
git lfs push origin HEAD
echo "Reference videos pushed to Git LFS."
