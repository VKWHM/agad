#!/usr/bin/env bash
set -euo pipefail

# AGAD Claude Code Launcher
# Launches Claude Code with a specified AGAD agent persona (default: architect)

ROLE=architect
case "${1:-}" in
    architect|implementer|business-reviewer|test-planner|test-engineer|documentation-steward|scout|decision-partner)
        ROLE="$1"
        shift
        ;;
esac

# Opt in per session; leave Claude's window and stored settings alone otherwise.
if [[ "${1:-}" == --lean ]]; then
    shift
    set -- --autocompact 320000 "$@"
fi

if ! command -v claude >/dev/null 2>&1; then
    CLAUDE_BIN="${HOME}/.local/bin/claude"
    if [[ ! -x "${CLAUDE_BIN}" ]]; then
        echo "Claude Code CLI (claude) is not found in PATH or at ${CLAUDE_BIN}." >&2
        exit 127
    fi
else
    CLAUDE_BIN="claude"
fi

# Name native search explicitly on platforms where Bash replaces Glob/Grep.
# Preserve caller-selected tool sets and restricted sessions.
search_tools=(--tools "Read,Glob,Grep,Edit,Write,Bash,Agent,WebSearch,WebFetch,AskUserQuestion")
for arg in "$@"; do
    case "$arg" in
        --tools|--tools=*|--restricted) search_tools=(); break ;;
        --) break ;;
    esac
done
exec "${CLAUDE_BIN}" "${search_tools[@]}" --agent "${ROLE}" "$@"
