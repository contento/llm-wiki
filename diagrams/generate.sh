#!/usr/bin/env bash
# Generate SVG and PNG exports from all .mmd files in this folder.
# Requires: npm install -g @mermaid-js/mermaid-cli
#
# Usage:
#   ./diagrams/generate.sh           # regenerate all
#   ./diagrams/generate.sh pipeline  # regenerate one diagram

set -euo pipefail

DIAGRAMS_DIR="$(cd "$(dirname "$0")" && pwd)"
OUT_DIR="$DIAGRAMS_DIR/dist"
mkdir -p "$OUT_DIR"

# Theme options: default | dark | forest | neutral
THEME="${MERMAID_THEME:-default}"

run_one() {
    local mmd="$1"
    local name
    name="$(basename "$mmd" .mmd)"

    echo "  → $name"
    mmdc \
        --input "$mmd" \
        --output "$OUT_DIR/$name.svg" \
        --theme "$THEME" \
        --backgroundColor transparent

    mmdc \
        --input "$mmd" \
        --output "$OUT_DIR/$name.png" \
        --theme "$THEME" \
        --backgroundColor white \
        --scale 2
}

if [[ $# -gt 0 ]]; then
    # Single diagram by name (without extension)
    mmd="$DIAGRAMS_DIR/$1.mmd"
    if [[ ! -f "$mmd" ]]; then
        echo "Error: $mmd not found" >&2
        exit 1
    fi
    run_one "$mmd"
else
    # All diagrams
    for mmd in "$DIAGRAMS_DIR"/*.mmd; do
        run_one "$mmd"
    done
fi

echo ""
echo "Outputs written to $OUT_DIR/"
