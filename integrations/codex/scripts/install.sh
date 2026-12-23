#!/usr/bin/env bash
set -euo pipefail

# AGAD Codex Setup Script
# Installs AGAD as a native Codex plugin, project agents, global agents, or profile

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CODEX_INTEGRATION_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"

TARGET="${1:-plugin}"
case "${TARGET}" in
    plugin|global|profile) DEST_ROOT="${HOME}" ;;
    project) DEST_ROOT="${2:-$(pwd)}" ;;
    *) echo "Usage: $0 [plugin | project <path> | global | profile]"; exit 1 ;;
esac

# The plugin provides skill discovery; every mode installs role definitions and
# the matching core references. Non-plugin modes use native standalone skills.
if [ "${TARGET}" = "plugin" ]; then
    codex plugin marketplace add "${CODEX_INTEGRATION_DIR}"
    codex plugin add agad@agad
else
    mkdir -p "${DEST_ROOT}/.agents/skills"
    cp -R "${CODEX_INTEGRATION_DIR}/skills/"agad* "${DEST_ROOT}/.agents/skills/"
fi

DEST_DIR="${DEST_ROOT}/.codex/agents"
CORE_DIR="${DEST_ROOT}/.agents/agad/docs"
mkdir -p "${DEST_DIR}" "${CORE_DIR}"
if [[ ! "${CODEX_INTEGRATION_DIR}/.codex/agents" -ef "${DEST_DIR}" ]]; then
    cp -v "${CODEX_INTEGRATION_DIR}/.codex/agents/"*.toml "${DEST_DIR}/"
fi
cp "${CODEX_INTEGRATION_DIR}/../../docs/"{workflow,risk-policy,roles,handoffs,behavioral-testing}.md "${CORE_DIR}/"

if [ "${TARGET}" = "profile" ]; then
    cat << EOF > "${HOME}/.codex/agad.config.toml"
model = "gpt-6.2-sol"
model_reasoning_effort = "high"
model_instructions_file = "${CODEX_INTEGRATION_DIR}/AGENTS.md"
EOF
    echo "Installed ~/.codex/agad.config.toml; start with codex -p agad."
elif [ "${TARGET}" = "project" ]; then
    if [ ! -e "${DEST_ROOT}/AGENTS.md" ]; then
        cp -v "${CODEX_INTEGRATION_DIR}/AGENTS.md" "${DEST_ROOT}/AGENTS.md"
    else
        echo "Existing AGENTS.md preserved; merge AGAD guidance from ${CODEX_INTEGRATION_DIR}/AGENTS.md if needed."
    fi
fi

echo 'AGAD roles and core references installed. Use $agad to start.'
