#!/usr/bin/env bash
# check_file_size.sh - enforce the "no monoliths" rule (see AGENTS.md hard rules).
#
# Reads candidate file paths on stdin (one per line) and fails (exit 1) if any exceeds
# MAX_LINES_PER_FILE lines. Called with the STAGED paths (pre-commit) or TRACKED paths (CI).
# If given no paths on stdin, falls back to all tracked source files (git ls-files).
#
# Only files under a source dir (FILE_SIZE_TRIGGER_DIRS) and not binary/excluded are counted,
# so docs/, .skills/, images, vendored and minified files are ignored.
#
# Configure:
#   export MAX_LINES_PER_FILE=400                 # default 400
#   export FILE_SIZE_TRIGGER_DIRS="src lib app packages web server"   # default
#   export FILE_SIZE_EXCLUDE="vendored generated min"   # substrings to skip in a path
#
# Called by:
#   - .githooks/pre-commit   (piped: git diff --cached --name-only)
#   - .github/workflows/docs-check.yml  (piped: git ls-files)
#
# Exit codes: 0 = pass, 1 = fail.

set -u

MAX_LINES_PER_FILE="${MAX_LINES_PER_FILE:-400}"
read -r -a DIRS <<< "${FILE_SIZE_TRIGGER_DIRS:-src lib app packages web server}"
EXCLUDE="${FILE_SIZE_EXCLUDE:-}"

is_excluded() {
  [ -n "$EXCLUDE" ] || return 1
  local p="$1" e
  local IFS=' '
  for e in $EXCLUDE; do
    case "$p" in *"$e"* ) return 0 ;; esac
  done
  return 1
}

in_source_dir() {
  local f="$1" d
  for d in "${DIRS[@]}"; do
    case "$f" in "$d"/*) return 0 ;; esac
  done
  return 1
}

is_binary() {
  case "$1" in
    *.png|*.jpg|*.jpeg|*.gif|*.pdf|*.ttf|*.otf|*.woff|*.woff2|*.bin|*.exe|*.dll|*.zip) return 0 ;;
    *) return 1 ;;
  esac
}

# Paths come from stdin (staged or tracked); fall back to all tracked if none given.
mapfile -t PATHS < <(cat | sed '/^[[:space:]]*$/d')
if [ "${#PATHS[@]}" -eq 0 ]; then
  mapfile -t PATHS < <(git ls-files 2>/dev/null)
fi

violations=0
total=0
for f in "${PATHS[@]}"; do
  is_binary "$f" && continue
  in_source_dir "$f" || continue
  is_excluded "$f" && continue
  [ -f "$f" ] || continue
  lines=$(wc -l < "$f" 2>/dev/null || echo 0)
  total=$((total + 1))
  if [ "$lines" -gt "$MAX_LINES_PER_FILE" ]; then
    printf 'check_file_size: FAIL - %s has %s lines (max %s)\n' "$f" "$lines" "$MAX_LINES_PER_FILE"
    violations=$((violations + 1))
  fi
done

if [ "$violations" -gt 0 ]; then
  echo "        Split the file(s) under MAX_LINES_PER_FILE=$MAX_LINES_PER_FILE lines, or raise the cap."
  echo "        Re-stage and commit. (Bypass with: git commit --no-verify)"
  exit 1
fi

echo "check_file_size: PASS - $total files checked, none over $MAX_LINES_PER_FILE lines."
exit 0
