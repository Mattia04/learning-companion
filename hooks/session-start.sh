#!/usr/bin/env bash
# Injects the learning companion's always-on rules into every session's context.
# If the doctor finds that setup isn't done yet (e.g. the first session after
# installing the plugin), it also injects the guided-setup instructions.
# Never fails the session: any problem with the doctor just skips the setup part.
root="${CLAUDE_PLUGIN_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
cat "$root/instructions/always-on.md"
echo "Plugin folder: $root (guided setup: instructions/setup.md; setup check: bash scripts/doctor.sh)"

doctor="$root/scripts/doctor.sh"
[ -f "$doctor" ] || exit 0
report="$(bash "$doctor" 2>/dev/null)"
[ $? -eq 1 ] || exit 0

cat <<EOF

# Learning companion: setup needed
The doctor ran at session start and found that setup isn't finished:
\`\`\`
$report
\`\`\`
Doctor command (read-only, rerun it to check progress): \`bash "$doctor"\`

EOF
cat "$root/instructions/setup.md"
exit 0
