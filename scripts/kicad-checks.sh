#!/usr/bin/env bash
# Runs KiCad ERC on every schematic and DRC on every PCB under hardware/.
# Fails on any error or warning. Passes cleanly if there are no board files yet.
set -u

KICAD_CLI="${KICAD_CLI:-kicad-cli}"
if ! command -v "$KICAD_CLI" >/dev/null 2>&1; then
  MAC_CLI=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
  [ -x "$MAC_CLI" ] && KICAD_CLI="$MAC_CLI" || { echo "kicad-cli not found"; exit 1; }
fi

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
REPORTS="$ROOT/kicad-reports"
mkdir -p "$REPORTS"
"$KICAD_CLI" version

failed=0
found=0

# Each KiCad project is a .kicad_pro with a matching root .kicad_sch / .kicad_pcb.
while IFS= read -r pro; do
  found=1
  base="${pro%.kicad_pro}"
  name="$(basename "$base")"
  sch="$base.kicad_sch"
  pcb="$base.kicad_pcb"

  if [ -f "$sch" ]; then
    echo "::group::ERC $name"
    if "$KICAD_CLI" sch erc --severity-error --severity-warning --exit-code-violations \
        -o "$REPORTS/$name-erc.rpt" "$sch"; then
      echo "ERC passed: $name"
    else
      echo "::error file=${sch#$ROOT/}::ERC failed for $name"; failed=1
    fi
    cat "$REPORTS/$name-erc.rpt" 2>/dev/null
    echo "::endgroup::"
  fi

  if [ -f "$pcb" ]; then
    parity=""
    [ -f "$sch" ] && parity="--schematic-parity"
    echo "::group::DRC $name"
    if "$KICAD_CLI" pcb drc --severity-error --severity-warning --exit-code-violations \
        --refill-zones $parity -o "$REPORTS/$name-drc.rpt" "$pcb"; then
      echo "DRC passed: $name"
    else
      echo "::error file=${pcb#$ROOT/}::DRC failed for $name"; failed=1
    fi
    cat "$REPORTS/$name-drc.rpt" 2>/dev/null
    echo "::endgroup::"
  fi
done < <(find "$ROOT/hardware" -name '*.kicad_pro' -not -path '*-backups/*' | sort)

if [ "$found" -eq 0 ]; then
  echo "No KiCad projects in hardware/ yet. Nothing to check."
fi
exit "$failed"
