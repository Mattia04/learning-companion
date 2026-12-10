#!/usr/bin/env bash
# Learning companion doctor: read-only, local, no network.
# Reports what's set up and what's missing, one line per check, then
#   STATUS: ready        (exit 0)
#   STATUS: needs-setup  (exit 1)
# The lookup mirrors shared/storage.md → "Finding the log", steps 1–3.

needs_setup=0
ok()   { echo "✅ $*"; }
bad()  { echo "❌ $*"; }
info() { echo "ℹ️ $*"; }

cloud=0
if [ "${CLAUDE_CODE_REMOTE:-}" = "true" ]; then
  cloud=1; info "Session: Claude Code in the cloud (web or app)"
else
  info "Session: Claude Code on this computer"
fi

# Find a log checkout.
log=""
if [ -n "${LEARNING_LOG:-}" ]; then
  if [ -d "$LEARNING_LOG" ]; then log="$LEARNING_LOG"
  else bad "LEARNING_LOG points to $LEARNING_LOG, which doesn't exist"; needs_setup=1
  fi
else
  cwd="$(pwd)"
  candidates=()
  case "$(basename "$cwd")" in *learning-log*) candidates+=("$cwd");; esac
  candidates+=("$cwd/learning-log" "$(dirname "$cwd")/learning-log" "$HOME/learning-log")
  for d in "$(dirname "$cwd")"/*learning-log*/; do [ -d "$d" ] && candidates+=("${d%/}"); done
  for d in "${candidates[@]}"; do
    if [ -d "$d" ]; then log="$d"; break; fi
  done
fi

if [ -n "$log" ]; then
  if [ -f "$log/state.json" ]; then
    ok "Learning log found and set up: $log"
  else
    bad "Learning log found at $log but not initialised yet"; needs_setup=1
  fi
elif [ -n "${LEARNING_LOG_REPO:-}" ]; then
  ok "Learning log repo configured: $LEARNING_LOG_REPO (attached when first needed)"
elif [ -z "${LEARNING_LOG:-}" ]; then
  bad "No learning log yet (no LEARNING_LOG_REPO, no learning-log checkout)"; needs_setup=1
fi

if [ -n "${LEARNING_LOG_REPO:-}" ] && [ -n "$log" ]; then
  ok "LEARNING_LOG_REPO is set: $LEARNING_LOG_REPO"
elif [ "$cloud" = 1 ] && [ -z "${LEARNING_LOG_REPO:-}" ]; then
  bad "LEARNING_LOG_REPO isn't saved in this cloud environment, so new sessions won't find the log"
  needs_setup=1
fi

# Tools (informational on their own: they don't trigger setup).
command -v git >/dev/null 2>&1 && ok "git is installed" || bad "git is not installed"
if [ "$cloud" = 0 ]; then
  if ! command -v gh >/dev/null 2>&1; then
    bad "GitHub CLI (gh) is not installed (only needed to create the log repo)"
  elif gh auth token >/dev/null 2>&1; then
    ok "GitHub CLI (gh) is installed and logged in"
  else
    bad "GitHub CLI (gh) is installed but not logged in (run: gh auth login)"
  fi
fi

if [ "$needs_setup" = 1 ]; then echo "STATUS: needs-setup"; exit 1; fi
echo "STATUS: ready"; exit 0
