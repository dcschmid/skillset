#!/usr/bin/env bash
# verify.sh — run every verification this repo defines and report honestly.
#
#   tools/verify.sh                   everything
#   tools/verify.sh --no-blender      everything except the Blender E2E test
#   tools/verify.sh godot human-writing   only those skills' own tests
#
# Per skill: tests/test_*.py run with python3, tests/run.mjs with node.
# Repo-wide (only without skill names): py_compile, installer test,
# skill-orchestrator `test --all`, Godot headless check, Blender E2E.
# A missing tool is SKIP with the reason, never PASS. A Python test that exits 0
# without printing anything ran nothing and counts as FAIL.
# Exit 0 only if nothing failed. Read-only apart from tool caches (e.g. the
# Godot example's .godot/, which is gitignored) and temp dirs.
set -uo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO" || exit 1

NO_BLENDER=0
SKILLS=()
for arg in "$@"; do
  case "$arg" in
    --no-blender) NO_BLENDER=1 ;;
    -h|--help) sed -n '2,13p' "$0"; exit 0 ;;
    -*) echo "unknown option: $arg" >&2; exit 2 ;;
    *)  [[ -d "skills/$arg" ]] || { echo "no such skill: $arg" >&2; exit 2; }
        SKILLS+=("$arg") ;;
  esac
done

USER_SKILLS=${#SKILLS[@]}
PASS=0; FAIL=0; SKIP=0
FAILED=(); SKIPPED=()

record() { # status name detail [output]
  local status="$1" name="$2" detail="$3" out="${4:-}"
  case "$status" in
    PASS) PASS=$((PASS+1)); printf 'PASS  %s %s\n' "$name" "$detail" ;;
    SKIP) SKIP=$((SKIP+1)); SKIPPED+=("$name: $detail"); printf 'SKIP  %s %s\n' "$name" "$detail" ;;
    FAIL) FAIL=$((FAIL+1)); FAILED+=("$name"); printf 'FAIL  %s %s\n' "$name" "$detail"
          [[ -n "$out" ]] && printf '%s\n' "$out" | tail -15 | sed 's/^/        /' ;;
  esac
}

run() { # name, then the command; PASS only if it exits 0 and printed something
  local name="$1"; shift
  local start=$SECONDS out rc
  out="$(timeout 600 "$@" 2>&1)"; rc=$?
  local detail="($((SECONDS-start))s)"
  if [[ $rc -ne 0 ]]; then
    [[ $rc -eq 124 ]] && detail="timed out after 600s"
    record FAIL "$name" "exit $rc $detail" "$out"
  elif [[ -z "$out" ]]; then
    record FAIL "$name" "exit 0 but no output: it ran nothing (missing runner?)"
  elif grep -q '^SKIP' <<<"$out" && ! grep -qE '^(PASS|ok|OK)' <<<"$out"; then
    record SKIP "$name" "$(grep -m1 '^SKIP' <<<"$out")"
  else
    record PASS "$name" "$detail"
  fi
}

have() { command -v "$1" >/dev/null 2>&1; }

blender_e2e() {
  local name="skills/lowpoly-reference-to-blender/tests/test_e2e_pipeline.py (blender)"
  if [[ $NO_BLENDER -eq 1 ]]; then record SKIP "$name" "--no-blender"
  elif ! have blender; then record SKIP "$name" "blender not on PATH"
  else run "$name" blender -b --python skills/lowpoly-reference-to-blender/tests/test_e2e_pipeline.py
  fi
}

# ---- repo-wide checks ------------------------------------------------------
if [[ ${#SKILLS[@]} -eq 0 ]]; then
  run "py_compile skills/*/{scripts,tests}/*.py" bash -c \
    'python3 -m py_compile skills/*/scripts/*.py skills/*/tests/*.py && echo compiled'
  run "tools/test_installer.sh" bash -c 'TEST_HOME=$(mktemp -d) bash tools/test_installer.sh'
  run "skill-orchestrator test --all" skills/skill-orchestrator/scripts/skill-orchestrator test --all
  run "freshness tests" python3 tools/test_freshness.py
  run "offline skill baselines" python3 tools/check_freshness.py
  if have godot; then
    run "godot headless_check (examples/base-project)" \
      bash skills/godot/scripts/headless_check.sh skills/godot/examples/base-project
  else
    record SKIP "godot headless_check (examples/base-project)" "godot not on PATH"
  fi
  blender_e2e
fi

# ---- per-skill tests -------------------------------------------------------
if [[ ${#SKILLS[@]} -eq 0 ]]; then
  mapfile -t SKILLS < <(cd skills && for d in */; do echo "${d%/}"; done)
fi
for s in "${SKILLS[@]}"; do
  found=0
  for t in skills/"$s"/tests/test_*.py; do
    [[ -f "$t" ]] || continue
    found=1
    if [[ "$t" == */test_e2e_pipeline.py ]]; then
      [[ $USER_SKILLS -gt 0 ]] && blender_e2e   # only when asked for by name
      continue
    fi
    run "$t" python3 "$t"
  done
  if [[ -f skills/$s/tests/run.mjs ]]; then
    found=1
    if have node; then run "skills/$s/tests/run.mjs" node "skills/$s/tests/run.mjs"
    else record SKIP "skills/$s/tests/run.mjs" "node not on PATH"; fi
  fi
  [[ $found -eq 0 ]] && record FAIL "skills/$s" "no runnable test found in tests/"
done

# ---- summary ---------------------------------------------------------------
echo
echo "$PASS passed, $FAIL failed, $SKIP skipped"
if [[ $SKIP -gt 0 ]]; then
  echo "skipped (NOT verified):"; printf '  - %s\n' "${SKIPPED[@]}"
fi
if [[ $FAIL -gt 0 ]]; then
  echo "failed:"; printf '  - %s\n' "${FAILED[@]}"
  echo "VERDICT: FAIL"; exit 1
fi
echo "VERDICT: PASS"
