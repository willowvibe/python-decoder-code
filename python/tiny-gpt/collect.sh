#!/usr/bin/env bash
# Joins the tracked Python files of one or more git repos into one text file: ./collect.sh code.txt repo...
set -euo pipefail
out=$1; shift; : > "$out"
for repo in "$@"; do
  git -C "$repo" ls-files -z '*.py' | sort -z | while IFS= read -r -d '' f; do
    [ -f "$repo/$f" ] && [ ! -L "$repo/$f" ] && { LC_ALL=C.UTF-8 tr -cd '\n\040-\176' < "$repo/$f"; echo; } >> "$out"
  done
done
wc "$out"
