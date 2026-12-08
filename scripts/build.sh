#!/usr/bin/env bash
# Package each skill as a standalone zip for upload to claude.ai (Settings > Capabilities > Skills).
# Each zip gets its own copy of shared/ and the scheduler, so the skill works without the plugin.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
out="$root/dist"; rm -rf "$out"; mkdir -p "$out"
for dir in "$root"/skills/*/; do
  name="$(basename "$dir")"
  stage="$(mktemp -d)/$name"; mkdir -p "$stage/scheduler"
  cp -r "$dir"/. "$stage/"
  cp -r "$root/shared" "$stage/shared"
  cp "$root/scheduler/schedule.py" "$stage/scheduler/schedule.py"
  (cd "$(dirname "$stage")" && zip -qr "$out/$name.zip" "$name")
  echo "built dist/$name.zip"
done
