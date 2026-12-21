#!/usr/bin/env bash
set -eu
umask 077
base="${HOME:?}/.agents"
lock="$base/ensemble-flow-install.lock"
mkdir -p "$base"
mkdir "$lock" || { echo "Installation lock unavailable: $lock" >&2; exit 2; }
temp=
stage=setup
cleanup() {
  local status=$?
  trap - EXIT
  trap '' HUP INT TERM
  if [[ $status != 0 ]]; then echo "Installation stopped during $stage" >&2; fi
  if [[ -n "$temp" ]]; then rm -rf -- "${temp:?}"; fi
  rmdir "$lock"
  exit "$status"
}
trap cleanup EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM
temp=$(mktemp -d)
stage=fetch
git clone --quiet --single-branch --branch main --no-tags --no-checkout \
  https://github.com/soom-kang/ensemble-flow.git "$temp/source"
sha=$(git -C "$temp/source" rev-parse --verify 'refs/remotes/origin/main^{commit}')
stage=checkout
git -C "$temp/source" checkout --quiet --detach "$sha"
printf 'Selected main %s in %s\n' "$sha" "$temp/source"
stage=preparation
for file in SKILL.md scripts/{install,dispatch}.sh references/{brief,analysis,ingest,opus,astra,edit,creative,editorial,finish}.md; do
  path="$temp/source/$file"
  [[ -f "$path" && -r "$path" && -s "$path" && ! -L "$path" ]] || { echo "Missing or unreadable $file" >&2; exit 2; }
done
stage=replacement
bash "$temp/source/scripts/install.sh"
printf 'Installed main %s\n' "$sha"
