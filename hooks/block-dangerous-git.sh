#!/usr/bin/env bash
# PreToolUse: Bash — block destructive commands before Claude runs them.

INPUT=$(cat)
COMMAND=$(printf '%s' "$INPUT" | jq -er '.tool_input.command // ""') || exit 2

[ -z "$COMMAND" ] && exit 0

# Commit and push are always manual, including Git global options.
# "system" adds the rm/redirect/chmod/curl-to-shell/SQL/pkill rules. They match the
# parsed argv, so text inside quotes, heredocs and comments is not a command.
HOOK_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
python3 "$HOOK_DIR/git-command-guard.py" "$COMMAND" main,master system || exit 2

exit 0
