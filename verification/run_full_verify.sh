#!/usr/bin/env bash
set -euo pipefail

. "$HOME/.elan/env"

JOBS="${JOBS:-16}"
REPO="$HOME/rh"
VDIR="$HOME/rh-verify"

mkdir -p "$VDIR"

REAPER_PID=""
cleanup() {
  if [[ -n "$REAPER_PID" ]] && kill -0 "$REAPER_PID" 2>/dev/null; then
    kill "$REAPER_PID" 2>/dev/null || true
    wait "$REAPER_PID" 2>/dev/null || true
  fi
}
trap cleanup EXIT INT TERM

python3 "$VDIR/reap_setup_json.py" --repo "$REPO" --log "$VDIR/progress.log" &
REAPER_PID=$!

cd "$REPO"
echo "=== Starting lake build Main with LEAN_NUM_THREADS=$JOBS at $(date -u +%Y-%m-%dT%H:%M:%SZ) ===" | tee -a "$VDIR/build.log"
LEAN_NUM_THREADS="$JOBS" /usr/bin/time -v lake build Main 2>&1 | tee -a "$VDIR/build.log"

cleanup
REAPER_PID=""
python3 "$VDIR/reap_setup_json.py" --repo "$REPO" --once --min-age 0 --log "$VDIR/progress.log"

echo "=== Running #print axioms verification ==="
lake env lean "$VDIR/Check.lean" 2>&1 | tee "$VDIR/axioms.log"

python3 - "$VDIR/axioms.log" << 'PY'
import re
import sys

log_path = sys.argv[1]
text = open(log_path, encoding="utf-8").read()
if "sorryAx" in text:
    print("FAIL: sorryAx detected in axioms.log!", file=sys.stderr)
    sys.exit(1)

expected = {
    "riemannHypothesis",
    "riemannZeta_eq_zero_re",
    "LFunction_ne_zero_of_half_lt_re",
    "LFunction_eq_zero_re",
    "LFunction_eq_zero_re_of_isPrimitive",
}
allowed_axioms = {"propext", "Classical.choice", "Quot.sound"}
found = set()

for m in re.finditer(r"^'([^']+)' depends on axioms: \[([^\]]*)\]", text, re.M):
    thm = m.group(1)
    axs = [a.strip() for a in m.group(2).split(",") if a.strip()]
    found.add(thm)
    bad = [a for a in axs if a not in allowed_axioms]
    if bad:
        print(f"FAIL: unexpected axioms for {thm}: {bad}", file=sys.stderr)
        sys.exit(1)

for m in re.finditer(r"^'([^']+)' does not depend on any axioms", text, re.M):
    found.add(m.group(1))

missing = expected - found
if missing:
    print(f"FAIL: missing #print axioms output for: {sorted(missing)}", file=sys.stderr)
    sys.exit(1)

print("OK: all 5 target theorems verified with only standard axioms:", sorted(allowed_axioms))
PY

CON_RON="$VDIR/con-ron/target/release/con-ron"
if [[ -x "$CON_RON" ]]; then
  echo "=== Running independent kernel replay with con-ron ==="
  /usr/bin/time -v "$CON_RON" --verified --olean --jobs="$JOBS" --search-path="$(lake env printenv LEAN_PATH)" -- Main 2>&1 | tee "$VDIR/con_ron.log"
else
  echo "=== Skipping con-ron replay (binary not built at $CON_RON) ==="
fi

echo "=== Verification pipeline finished at $(date -u +%Y-%m-%dT%H:%M:%SZ) ==="
