#!/usr/bin/env bash
# Validate syntax of every Maestro flow under qa/.maestro/flows/.
# Usage: bash qa/validate-syntax.sh
set -u

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
FLOWS_DIR="$SCRIPT_DIR/.maestro/flows"

checked=0
failed=0

if [ ! -d "$FLOWS_DIR" ]; then
  echo "No flows directory found at: $FLOWS_DIR" >&2
  exit 1
fi

shopt -s nullglob
for flow in "$FLOWS_DIR"/*.yaml; do
  checked=$((checked + 1))
  if maestro check-syntax "$flow"; then
    echo "OK    $(basename "$flow")"
  else
    echo "FAIL  $(basename "$flow")"
    failed=$((failed + 1))
  fi
done
shopt -u nullglob

echo ""
echo "Result: $checked checked, $failed failed"

if [ "$failed" -gt 0 ]; then
  exit 1
fi
exit 0
