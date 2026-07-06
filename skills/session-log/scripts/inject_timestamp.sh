#!/usr/bin/env bash
# PreToolUse hook (matcher Write|Edit) for the session-log skill.
# PreToolUse plain stdout does NOT reach Claude — context must be injected via JSON
# hookSpecificOutput.additionalContext. This surfaces the real current time so Session Log
# Update-block timestamps are taken from the clock, never guessed.
set -euo pipefail

# Graceful no-op if python3 is missing (e.g. a stranger's machine without it):
# without python3 we can't safely emit the JSON additionalContext payload, but
# this hook must NEVER block the Write/Edit it's gating on. Exit 0 (allow,
# just without the timestamp nudge) rather than let `set -e` abort on the
# python3 call below and risk the tool call being denied.
command -v python3 >/dev/null 2>&1 || exit 0

ts="$(date "+%Y-%m-%dT%H:%M %Z")"

# Emit JSON with python3 (no jq dependency) so the timestamp is safely escaped.
python3 - "$ts" <<'PY'
import json, sys
ts = sys.argv[1]
print(json.dumps({
    "hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "additionalContext": (
            "Current local time is " + ts +
            ". Use this exact value for any Session Log `## Update` timestamp "
            "(format: YYYY-MM-DDTHH:MM TZ). Do not guess the time."
        ),
    }
}))
PY
