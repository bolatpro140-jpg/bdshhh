#!/usr/bin/env bash
# Установка git-хука: ./scripts/install_hooks.sh
set -e
root="$(git rev-parse --show-toplevel)"
cp "$root/scripts/pre-commit" "$root/.git/hooks/pre-commit"
chmod +x "$root/.git/hooks/pre-commit"
echo "Хук установлен: $root/.git/hooks/pre-commit"
