#!/usr/bin/env bash
set -euo pipefail

# AGAD Codex Setup Script
# Installs AGAD as a native Codex plugin, project agents, global agents, or profile

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CODEX_INTEGRATION_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"

TARGET="${1:-plugin}"

if [ "${TARGET}" = "plugin" ]; then
    echo "Registering AGAD local marketplace with Codex..."
    codex plugin marketplace add "${CODEX_INTEGRATION_DIR}"
    echo "Installing AGAD plugin into Codex..."
    codex plugin add agad@agad
    # Plugins ship skills only; the role agents must be installed separately so
    # that agent_type = "implementer" etc. resolve in every project.
    DEST_DIR="${HOME}/.codex/agents"
    echo "Installing AGAD role agents to ${DEST_DIR}..."
    mkdir -p "${DEST_DIR}"
    cp -v "${CODEX_INTEGRATION_DIR}/agents/"*.toml "${DEST_DIR}/"
    echo "Done! AGAD plugin and role agents are installed in Codex."
    echo "You can now use AGAD skills ($agad, $agad-contract, $agad-review, $agad-test) and subagents in Codex."
elif [ "${TARGET}" = "global" ]; then
    DEST_DIR="${HOME}/.codex/agents"
    echo "Installing AGAD agents globally to ${DEST_DIR}..."
    mkdir -p "${DEST_DIR}"
    cp -v "${CODEX_INTEGRATION_DIR}/agents/"*.toml "${DEST_DIR}/"
    echo "Done! AGAD agents are now available across all projects in Codex."
elif [ "${TARGET}" = "profile" ]; then
    echo "Installing AGAD profile to ${HOME}/.codex/agad.config.toml..."
    mkdir -p "${HOME}/.codex/agents"
    cp -v "${CODEX_INTEGRATION_DIR}/agents/"*.toml "${HOME}/.codex/agents/"
    cat << EOF > "${HOME}/.codex/agad.config.toml"
model = "gpt-6.1-sol"
model_reasoning_effort = "high"
model_instructions_file = "${CODEX_INTEGRATION_DIR}/AGENTS.md"
EOF
    echo "Installed ~/.codex/agad.config.toml"
    echo "You can now run: codex -p agad"
    echo "Tip: Add this alias to your ~/.zshrc or ~/.bashrc:"
    echo "  alias codex-agad='codex -p agad'"
elif [ "${TARGET}" = "project" ]; then
    PROJECT_ROOT="${2:-$(pwd)}"
    DEST_DIR="${PROJECT_ROOT}/.codex/agents"
    echo "Installing AGAD configuration to project: ${PROJECT_ROOT}..."
    mkdir -p "${DEST_DIR}"
    cp -v "${CODEX_INTEGRATION_DIR}/agents/"*.toml "${DEST_DIR}/"
    if [ ! -f "${PROJECT_ROOT}/AGENTS.md" ]; then
        cp -v "${CODEX_INTEGRATION_DIR}/AGENTS.md" "${PROJECT_ROOT}/AGENTS.md"
        echo "Created ${PROJECT_ROOT}/AGENTS.md"
    else
        echo "Note: ${PROJECT_ROOT}/AGENTS.md already exists; keeping existing file."
    fi
    echo "Done! AGAD is configured for project at ${PROJECT_ROOT}."
else
    echo "Usage: $0 [plugin | project <path> | global | profile]"
    exit 1
fi
