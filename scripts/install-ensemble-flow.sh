#!/usr/bin/env bash
set -eu
umask 077
# ensemble-flow v0.2.1
revision=e815eb69b5d4c738b5df6f5634783007bdbe0c2f
temp=$(mktemp -d)
trap 'rm -rf -- "${temp:?}"' EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM
git clone --quiet --no-checkout https://github.com/soom-kang/ensemble-flow.git "$temp/source"
git -C "$temp/source" checkout --quiet --detach "$revision"
bash "$temp/source/scripts/install.sh"
