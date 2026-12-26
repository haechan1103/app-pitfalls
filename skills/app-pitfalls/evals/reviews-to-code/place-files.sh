#!/usr/bin/env bash
set -eu
source_dir="$(cd "$(dirname "$0")/files" && pwd)"
for entry in "$source_dir"/*; do
  name="$(basename "$entry")"
  if [[ -e "$name" || -L "$name" ]]; then
    printf 'Use an empty test folder. File already exists at %s\n' "$name" >&2
    exit 2
  fi
done
cp -R "$source_dir"/* .
