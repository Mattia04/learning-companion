#!/usr/bin/env bash
# Injects the learning companion's always-on rules into every session's context.
root="${CLAUDE_PLUGIN_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
cat "$root/instructions/always-on.md"
