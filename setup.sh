#!/bin/sh
# Clone Lemo-Opuscar at the pinned commit (UPSTREAM) and apply this kit's patches.
#   sh setup.sh [dir]        default dir: ~/lemo-opuscar
#   sh setup.sh fetch <slug…|fast|all>   unpack the downloads cache (fonts, footage, images each demo's build.sh would fetch)
#                                        from this kit's GitHub Release into $LEMO_DIR (default ~/lemo-opuscar); checks sha256
# Then install its tiers as Lemo's own guide says (sh plugin/skills/lemo-opuscar/scripts/setup.sh deps voice).
set -e
KIT=$(cd "$(dirname "$0")" && pwd)
CACHE_TAG=cache-v1
if [ "$1" = fetch ]; then
  shift; DIR=${LEMO_DIR:-$HOME/lemo-opuscar}; BASE=https://github.com/korakot/lemo-kit/releases/download/$CACHE_TAG
  [ -d "$DIR/styles" ] || { echo "no Lemo checkout at $DIR: run sh setup.sh first (or set LEMO_DIR)"; exit 1; }
  TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
  curl -fsSL "$BASE/SHA256SUMS" -o "$TMP/SHA256SUMS"
  case "$1" in
    fast) SLUGS=$(cat "$KIT/cache/FAST") ;;
    all)  SLUGS=$(sed 's/.* //; s/\.tar$//' "$TMP/SHA256SUMS") ;;
    *)    SLUGS=$* ;;
  esac
  for s in $SLUGS; do
    if ! grep -q " $s.tar$" "$TMP/SHA256SUMS"; then echo "$s: nothing to fetch (its build downloads nothing)"; continue; fi
    curl -fL# "$BASE/$s.tar" -o "$TMP/$s.tar"
    (cd "$TMP" && grep " $s.tar$" SHA256SUMS | shasum -a 256 -c --quiet -) || { echo "$s: checksum mismatch"; exit 1; }
    tar -C "$DIR" -xf "$TMP/$s.tar" && rm "$TMP/$s.tar" && echo "$s: unpacked"
  done
  exit 0
fi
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
