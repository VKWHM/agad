#!/usr/bin/env bash
set -euo pipefail

# AGAD Claude Code Launcher
# Launches Claude Code with a specified AGAD agent persona (default: architect)

ROLE=architect
case "${1:-}" in
    architect|implementer|business-reviewer|test-engineer|documentation-steward|scout|decision-partner)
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

exec "${CLAUDE_BIN}" --agent "${ROLE}" "$@"
