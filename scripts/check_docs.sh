#!/usr/bin/env bash
# check_docs.sh - enforce the docs governance rule (see AGENTS.md "The one governance rule") as a gate.
#
# Reads changed file paths on stdin (one per line).
# Rule: if the change set adds/modifies a tracked source file (see TRIGGER_DIRS)
# but touches NO governance doc, FAIL (exit 1). Otherwise PASS (exit 0).
# Binary files (images/fonts/archives) are ignored for triggering so throwaway
# rendered previews don't noise the gate.
#
# Configure the tracked-source locations by setting DOC_GATE_TRIGGER_DIRS
# (space-separated), e.g.:
#   export DOC_GATE_TRIGGER_DIRS="src lib app packages web server my-app/src"
# If unset, it defaults to a set of common source dir names - override it to
# match THIS repo's real source layout.
#
# Governance docs (any one satisfies the rule):
#   AGENTS.md, docs/LESSONS.md, docs/REPO_STATE.md
#
# Exit codes: 0 = pass, 1 = fail, 2 = usage.
#
# Called by:
#   - .git/hooks/pre-commit   (piped: git diff --cached --name-only)
#   - .github/workflows/docs-check.yml (piped: git diff --name-only <range>)

set -u

GOV_DOCS=(
  "AGENTS.md"
  "docs/LESSONS.md"
  "docs/REPO_STATE.md"
)

# Default tracked-source locations. Override with DOC_GATE_TRIGGER_DIRS.
read -r -a TRIGGER_DIRS <<< "${DOC_GATE_TRIGGER_DIRS:-src lib app packages web server}"

# Binary extensions that never trigger the gate (keep throwaway previews out).
is_binary() {
  case "$1" in
    *.png|*.jpg|*.jpeg|*.gif|*.pdf|*.ttf|*.otf|*.woff|*.woff2|*.blend|*.blend1|*.zip|*.exe|*.dll)
      return 0 ;;
    *) return 1 ;;
  esac
}

mapfile -t CHANGED < <(cat | sed '/^[[:space:]]*$/d')
if [ "${#CHANGED[@]}" -eq 0 ]; then
  echo "check_docs: no changed files - nothing to gate."
  exit 0
fi

# Does the change set touch a tracked source location (non-binary)?
triggers=0
for f in "${CHANGED[@]}"; do
  is_binary "$f" && continue
  for d in "${TRIGGER_DIRS[@]}"; do
    case "$f" in
      "$d"/*) triggers=1 ;;
    esac
  done
done

if [ "$triggers" -eq 0 ]; then
  echo "check_docs: PASS - no tracked-source change, docs gate not triggered."
  exit 0
fi

# A tracked source change occurred: is a governance doc also changed?
gov=0
for f in "${CHANGED[@]}"; do
  for g in "${GOV_DOCS[@]}"; do
    [ "$f" = "$g" ] && gov=1
  done
done

if [ "$gov" -eq 0 ]; then
  echo "check_docs: FAIL - tracked source changed but NO governance doc updated."
  echo "        Update at least one of: ${GOV_DOCS[*]}"
  echo "        Re-stage and commit. (Bypass with: git commit --no-verify)"
  exit 1
fi

echo "check_docs: PASS - tracked-source change accompanied by governance doc update(s)."
exit 0
