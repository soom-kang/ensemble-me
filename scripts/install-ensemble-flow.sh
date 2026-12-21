#!/usr/bin/env bash
set -eu
umask 077

repo=$(cd "$(dirname "$0")/.." && pwd)
parent="${HOME:?}/.agents/skills"
target="$parent/ensemble-flow"
mkdir -p "$parent"
stage=$(mktemp -d "$parent/.ensemble-install.XXXXXX")
cp -R "$repo/global-skills/ensemble-flow" "$stage/ensemble-flow"

backup=
if [[ -e "$target" || -L "$target" ]]; then
  mkdir -p "$HOME/.agents/backups"
  backup=$(mktemp -d "$HOME/.agents/backups/ensemble-flow.XXXXXX")
  mv "$target" "$backup/ensemble-flow"
  printf 'Previous installation: %s\n' "$backup/ensemble-flow"
fi
if ! mv "$stage/ensemble-flow" "$target"; then
  if [[ -n "$backup" && ! -e "$target" && ! -L "$target" ]]; then
    mv "$backup/ensemble-flow" "$target"
  fi
  exit 1
fi
rmdir "$stage"
printf 'Installed: %s\n' "$target"
