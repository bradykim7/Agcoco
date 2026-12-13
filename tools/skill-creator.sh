# Codex ships skill-creator. Claude Code obtains it from Anthropic's marketplace.
TOOL_NAME="Skill Creator"
TOOL_CMD="claude"
TOOL_DIR="$HOME/.claude"
TOOL_SYMLINKS=()

TOOL_SETUP() {
    command -v claude >/dev/null || return 0
    local installed
    installed=$(claude plugin list --json) || return 1
    if jq -e 'any(.[]; .id == "skill-creator@claude-plugins-official" and .scope == "user")' <<< "$installed" >/dev/null; then
        return 0
    fi
    claude plugin install skill-creator --marketplace anthropics/claude-plugins-official --scope user
}
