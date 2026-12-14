#!/usr/bin/env bash
set -euo pipefail

# AGAD Claude Code Setup Script
# Installs AGAD as a native Claude Code plugin, project agents/commands, or global configuration

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CLAUDE_INTEGRATION_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"

TARGET="${1:-plugin}"

install_roles() {
    local root="$1" agent
    mkdir -p "$root/scripts" "$root/agents" "$root/commands"
    local helper
    for helper in agad_snapshot.py agad_preflight.py agad_guard.py launch.sh; do
        if [[ -L "$root/scripts/$helper" || "$SCRIPT_DIR/$helper" -ef "$root/scripts/$helper" ]]; then
            echo "Refusing to overwrite linked helper: $root/scripts/$helper" >&2
            return 1
        fi
        cp "$SCRIPT_DIR/$helper" "$root/scripts/"
    done
    mkdir -p "$root/hooks"
    if [[ -L "$root/hooks/agad.json" || "${CLAUDE_INTEGRATION_DIR}/hooks/hooks.json" -ef "$root/hooks/agad.json" ]]; then
        echo "Refusing to overwrite linked hook: $root/hooks/agad.json" >&2
        return 1
    fi
    cp "${CLAUDE_INTEGRATION_DIR}/hooks/hooks.json" "$root/hooks/agad.json"
    # Standalone agents use local names rather than the plugin's namespace.
    for agent in "${CLAUDE_INTEGRATION_DIR}/agents/"*.md; do
        local target="$root/agents/${agent##*/}"
        if [[ -L "$target" || "$agent" -ef "$target" ]]; then
            echo "Refusing to overwrite linked agent: $target" >&2
            return 1
        fi
        sed '/^tools: /s/agad://g' "$agent" > "$target"
    done
    local source target
    for source in "$CLAUDE_INTEGRATION_DIR"/{commands/*.md,skills/*/*.md,../../docs/{workflow,handoffs,risk-policy}.md}; do
        case "${source#"$CLAUDE_INTEGRATION_DIR"/}" in
            ../../docs/*) target="$root/skills/agad/core/${source##*/}" ;;
            *) target="$root/${source#"$CLAUDE_INTEGRATION_DIR"/}" ;;
        esac
        mkdir -p "$(dirname "$target")"
        if [[ -L "$target" || "$source" -ef "$target" ]]; then
            echo "Refusing to overwrite linked instruction: $target" >&2
            return 1
        fi
        cp "$source" "$target"
    done
}

if [ "${TARGET}" = "plugin" ]; then
    echo "Registering AGAD local marketplace with Claude Code..."
    claude plugin marketplace add "${CLAUDE_INTEGRATION_DIR}"
    echo "Installing AGAD plugin into Claude Code..."
    claude plugin install agad@agad
    echo "Done! AGAD plugin is installed and enabled in Claude Code."
    echo "You can now use AGAD slash commands (/agad, /agad-contract, /agad-review, /agad-test), skills, and subagents."
elif [ "${TARGET}" = "global" ]; then
    echo "Installing AGAD globally to ${HOME}/.claude..."
    install_roles "${HOME}/.claude"
    echo "Done! AGAD agents and commands are now available across all projects in Claude Code."
elif [ "${TARGET}" = "project" ]; then
    PROJECT_ROOT="${2:-$(pwd)}"
    echo "Installing AGAD configuration to project: ${PROJECT_ROOT}..."
    install_roles "${PROJECT_ROOT}/.claude"
    if [ ! -f "${PROJECT_ROOT}/CLAUDE.md" ]; then
        cp -v "${CLAUDE_INTEGRATION_DIR}/templates/CLAUDE.md" "${PROJECT_ROOT}/CLAUDE.md"
        echo "Created ${PROJECT_ROOT}/CLAUDE.md"
    else
        echo "Note: ${PROJECT_ROOT}/CLAUDE.md already exists; keeping existing file."
    fi
    echo "Done! AGAD is configured for project at ${PROJECT_ROOT}."
else
    echo "Usage: $0 [plugin | project <path> | global]"
    exit 1
fi
