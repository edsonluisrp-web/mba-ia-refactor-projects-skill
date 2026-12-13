#!/usr/bin/env bash
# Copia a skill refactor-arch (fonte única em skill-src/) para .claude/skills/ dos 3 projetos.
# Uso (na raiz do repositório):  bash scripts/install-skill.sh
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
for project in code-smells-project ecommerce-api-legacy task-manager-api; do
  dest="$root/$project/.claude/skills/refactor-arch"
  mkdir -p "$dest"
  cp -R "$root/skill-src/refactor-arch/." "$dest/"
  echo "Skill instalada em $dest"
done
