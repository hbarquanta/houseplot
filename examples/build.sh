#!/usr/bin/env bash
# Render the example schematics (default: house_schematic) to <name>.pdf and <name>.png next to them (scratch output in ../.cache/tex-build).
#   ./build.sh [name ...]
set -euo pipefail
cd "$(dirname "$0")"
out=../.cache/tex-build
mkdir -p "$out"
export TEXINPUTS=".:../src/houseplot/tex:"
names=("$@")
[ ${#names[@]} -eq 0 ] && names=(house_schematic)
for n in "${names[@]}"; do
  pdflatex -interaction=nonstopmode -halt-on-error -output-directory="$out" -jobname="$n" "\def\body{$n.tex}\input{standalone.tex}" >"$out/$n.stdout" \
    || { echo "FAILED: $n (log $out/$n.log)"; grep -m5 '^!' "$out/$n.log" || true; exit 1; }
  cp "$out/$n.pdf" "$n.pdf"
  pdftoppm -r 150 -png -singlefile "$n.pdf" "$n"
  echo "built $n.pdf $n.png"
done
