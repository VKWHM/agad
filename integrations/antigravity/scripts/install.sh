#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 1 ]]; then
  echo "Usage: $0 /path/to/project" >&2
  exit 2
fi
source_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
target="$(cd "$1" && pwd)"
agents_dir="$target/.agents/agents"
skills_dir="$target/.agents/skills"
core_dir="$target/.agents/agad/docs"

# Preflight before copying anything: never silently replace project guidance.
install_file() {
  local source="$1" destination="$2"
  if [[ "${3:-}" = check ]]; then
    if [[ -e "$destination" ]] && ! cmp -s "$source" "$destination"; then
      echo "Refusing to overwrite $destination; reconcile it manually." >&2
      exit 1
    fi
  elif [[ ! -e "$destination" ]]; then
    mkdir -p "$(dirname "$destination")"
    cp "$source" "$destination"
  fi
}

for phase in check copy; do
  for file in "$source_dir"/agents/*.md; do
    install_file "$file" "$agents_dir/$(basename "$file")" "$phase"
  done
  for file in "$source_dir"/skills/*/SKILL.md; do
    install_file "$file" "$skills_dir/$(basename "$(dirname "$file")")/SKILL.md" "$phase"
  done
  for file in "$source_dir"/../../docs/{workflow,risk-policy,roles,handoffs,behavioral-testing}.md; do
    install_file "$file" "$core_dir/$(basename "$file")" "$phase"
  done
done

# The workspace instruction file must not replace existing project guidance.
if [[ ! -e "$target/AGENTS.md" ]]; then
  cp "$source_dir/AGENTS.md" "$target/AGENTS.md"
else
  echo "Existing AGENTS.md preserved; merge AGAD guidance from $source_dir/AGENTS.md if needed." >&2
fi
echo "AGAD agents, skills and core references installed in $target/.agents."
