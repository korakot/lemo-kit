#!/bin/sh
# Clone Lemo-Opuscar at the pinned commit (UPSTREAM) and apply this kit's patches.
#   sh setup.sh [dir]        default dir: ~/lemo-opuscar
# Then install its tiers as Lemo's own guide says (sh plugin/skills/lemo-opuscar/scripts/setup.sh deps voice).
set -e
KIT=$(cd "$(dirname "$0")" && pwd)
DIR=${1:-$HOME/lemo-opuscar}
REV=$(cat "$KIT/UPSTREAM")
if [ ! -d "$DIR/.git" ]; then
  git clone https://github.com/lemomo-ai/lemo-opuscar "$DIR"
fi
cd "$DIR"
git fetch -q origin "$REV" 2>/dev/null || true
git checkout -q "$REV"
for p in "$KIT"/patches/*.patch; do
  if git apply --reverse --check "$p" 2>/dev/null; then echo "already applied: $(basename "$p")"
  else git apply "$p" && echo "applied: $(basename "$p")"; fi
done
sh "$KIT/mkdirs.sh" "$DIR"
echo "Lemo-Opuscar at $REV with lemo-kit patches: $DIR"
