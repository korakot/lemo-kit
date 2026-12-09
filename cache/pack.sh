#!/bin/sh
# Pack each style's downloaded inputs (and its CREDITS, which the CC BY / ODbL items require) into <out>/<slug>.tar (paths from the Lemo root), plus <out>/SHA256SUMS.
#   sh cache/pack.sh <lemo-dir> <out-dir> [slug…]      default: every style with inputs
set -e
KIT=$(cd "$(dirname "$0")" && pwd); LEMO=$1; OUT=$2; shift 2
mkdir -p "$OUT"
SLUGS=${*:-$(ls "$LEMO/styles")}
for s in $SLUGS; do
  [ -d "$LEMO/styles/$s/demo" ] || continue
  python3 "$KIT/classify.py" "$LEMO" "$s" | awk -F'\t' '$1=="in"{print $3}' > "$OUT/$s.list"
  if [ -s "$OUT/$s.list" ]; then
    for c in CREDITS SOURCES.md; do [ -f "$LEMO/styles/$s/demo/$c" ] && echo "styles/$s/demo/$c" >> "$OUT/$s.list"; done   # attribution travels with the files
    tar -C "$LEMO" -cf "$OUT/$s.tar" -T "$OUT/$s.list"
    echo "$s $(du -h "$OUT/$s.tar" | cut -f1) $(wc -l < "$OUT/$s.list") files"
  fi
  rm -f "$OUT/$s.list"
done
(cd "$OUT" && shasum -a 256 *.tar > SHA256SUMS)
