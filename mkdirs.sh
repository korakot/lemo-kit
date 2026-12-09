#!/bin/sh
# Create the folders some Lemo-Opuscar demos write into without creating them.
#   sh mkdirs.sh [lemo dir]      default: ~/lemo-opuscar
KIT=$(cd "$(dirname "$0")" && pwd)
LIB=${1:-$HOME/lemo-opuscar}
for d in "$LIB"/styles/*/demo; do mkdir -p "$d/out"; done
grep -v '^#' "$KIT/mkdirs.txt" | while read -r p; do [ -n "$p" ] && mkdir -p "$LIB/$p"; done
