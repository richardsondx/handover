#!/bin/sh
# Stub lean binary for the F7 runner test: the proof is simulated to
# lean on the definition, so the opaque variant fails.
# Exits 1 when the file contains an opaque declaration, else 0.
if grep -q "opaque" "$1"; then
  exit 1
fi
exit 0
