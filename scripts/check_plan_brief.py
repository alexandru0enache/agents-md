#!/usr/bin/env python3
"""check_plan_brief.py - planning gate.

Enforces the plan contract in .skills/planning.md:
  - a slice brief (docs/plans/<slice>/00_brief.md) carries every required section
  - the brief has an explicit Owner plan approval (or delegated reviewer) line
  - a tracked-source change on a feature branch ships with a valid approved brief
    added/changed on that branch

Usage:
  check_plan_brief.py <brief.md> [<brief.md> ...]   # validate specific briefs
  check_plan_brief.py --gate                        # read changed paths on stdin
  check_plan_brief.py --gate --base <ref>           # explicit base branch/ref

Environment:
  PLAN_GATE_TRIGGER_DIRS  source dirs (falls back to DOC_GATE_TRIGGER_DIRS, then default)
  GITHUB_HEAD_REF         branch name in CI when HEAD is detached
  PLAN_GATE_BASE          base ref for --gate (falls back to origin/main, origin/master,
                          main, master)

Called by:
  - .githooks/pre-commit   (piped: git diff --cached --name-only)
  - .github/workflows/docs-check.yml  (piped: git diff --name-only <range>)

Exit codes: 0 = pass, 1 = fail, 2 = usage.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

DEFAULT_TRIGGER_DIRS = "src lib app packages web server"
BRIEF_PATH_RE = re.compile(r"^docs/plans/.+/00_brief\.md$")
BINARY_EXTS = (
    ".png", ".jpg", ".jpeg", ".gif", ".pdf", ".ttf", ".otf", ".woff", ".woff2",
    ".bin", ".exe", ".dll", ".zip",
)
PLACEHOLDER_VALUES = {"pending", "tbd", "todo", "none", "n/a", "-"}


def parse_blocks(text: str) -> list[tuple[str, str]]:
    """Return (label, body) blocks from markdown headings and bold labels."""
    lines = text.splitlines()
    blocks: list[tuple[str, str]] = []

    label, body = None, []

    def flush():
        nonlocal label, body
        if label is not None:
            blocks.append((label, "\n".join(body).strip()))
        label, body = None, []

    for line in lines:
        m = re.match(r"^\s{0,3}#{1,6}\s+(.*?)\s*#*\s*$", line)
        if m:
            flush()
            label = m.group(1)
        elif label is not None:
            body.append(line)
    flush()

    label, body = None, []
    for line in lines:
        if re.match(r"^\s{0,3}#{1,6}\s+", line):
            flush()
            continue
        m = re.match(r"^\s*(?:[-*+]\s+|\d+[.)]\s+)?\*\*(.+?)\*\*\s*[:.\-]?\s*(.*)$", line)
        if m and len(m.group(1)) <= 90:
            flush()
            label = m.group(1)
            body = [m.group(2)] if m.group(2).strip() else []
        elif label is not None:
            body.append(line)
    flush()
    return blocks


def _nonempty(label: str, body: str) -> bool:
    return bool(body.strip())


def _approach_why(label: str, body: str) -> bool:
    return _nonempty(label, body) and bool(
        re.search(r"\bwhy\b|\bbecause\b|\brationale\b|\breason\b", label + " " + body, re.I)
    )


def _risk_level(label: str, body: str) -> bool:
    return _nonempty(label, body) and bool(re.search(r"\bL[0-4]\b", label + " " + body))


def _acceptance(label: str, body: str) -> bool:
    combined = label + " " + body
    return _nonempty(label, body) and bool(re.search(r"\bpass\b", combined, re.I)) and bool(
        re.search(r"\bfail\b", combined, re.I)
    )


def _verification(label: str, body: str) -> bool:
    return _nonempty(label, body) and "`" in (label + " " + body)


# (display name, label regex, validator, failure description)
REQUIREMENTS = [
    ("Problem", r"\bproblem\b", _nonempty, "Problem (one sentence)"),
    ("Approach + why", r"\bapproach\b", _approach_why, "Approach + why"),
    ("Scope", r"\bscope\b", _nonempty, "Scope"),
    ("Non-goals", r"\bnon[- ]?goals?\b|\bout[- ]of[- ]scope\b", _nonempty, "Non-goals"),
    ("Blast radius", r"\bblast radius\b", _nonempty, "Blast radius"),
    ("Risk level", r"\brisk(?:\s+level)?\b", _risk_level, "Risk level (L0-L4)"),
    ("State", r"\bstate\b", _nonempty, "Riskiest slice: State"),
    ("Transitions", r"\btransitions?\b", _nonempty, "Riskiest slice: Transitions"),
    ("Preconditions", r"\bpreconditions?\b", _nonempty, "Riskiest slice: Preconditions"),
    ("Postconditions", r"\bpostconditions?\b", _nonempty, "Riskiest slice: Postconditions"),
    ("Invariants", r"\binvariants?\b", _nonempty, "Riskiest slice: Invariants"),
    ("Liveness", r"\bliveness\b", _nonempty, "Riskiest slice: Liveness"),
    ("Acceptance criteria", r"\bacceptance criteria\b", _acceptance, "Acceptance criteria (pass/fail)"),
    ("Verification plan", r"\bverification plan\b", _verification, "Verification plan with exact commands"),
    ("Rollback / recovery", r"\brollback\b|\brecovery\b", _nonempty, "Rollback / recovery"),
    ("The diff", r"\bdiff\b", _nonempty, "The diff (smallest coherent change)"),
    ("Governing docs", r"\bgoverning\b", _nonempty, "Governing docs, inline where they apply"),
]


def has_approval(text: str) -> bool:
    for line in text.splitlines():
        s = line.strip()
        if "plan approval" not in s.lower():
            continue
        s = re.sub(r"^[-*+]\s+", "", s).replace("**", "")
        m = re.match(r"(.+?plan approval)\s*[:=\u2014\u2013-]\s*(.+)$", s, re.I)
        if not m:
            continue
        label = m.group(1).strip().lower()
        if not any(k in label for k in ("owner", "delegat", "reviewer")):
            continue
        value = m.group(2).strip()
        if not value or "<" in value or ">" in value:
            continue
        if value.lower() in PLACEHOLDER_VALUES:
            continue
        return True
    return False


def validate_text(text: str) -> list[str]:
    """Return a list of contract problems; empty means the brief is valid."""
    blocks = parse_blocks(text)
    problems: list[str] = []
    for _name, pattern, validator, desc in REQUIREMENTS:
        rx = re.compile(pattern, re.I)
        ok = any(rx.search(label) and validator(label, body) for label, body in blocks)
        if not ok:
            problems.append(f"missing or weak: {desc}")
    if not re.search(r"\.skills/|AGENTS\.md", text):
        problems.append("missing inline reference to a governing doc (.skills/<name>.md or AGENTS.md)")
    if not has_approval(text):
        problems.append("missing explicit approval line: 'Owner plan approval: <date/name>' "
                        "(or delegated reviewer approval)")
    return problems


def _git(args: list[str]) -> str:
    r = subprocess.run(["git", *args], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else ""


def _ref_exists(ref: str) -> bool:
    r = subprocess.run(
        ["git", "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}"],
        capture_output=True,
    )
    return r.returncode == 0


def _is_binary(path: str) -> bool:
    return path.lower().endswith(BINARY_EXTS)


def _source_changed(changed: list[str]) -> list[str]:
    dirs = (
        os.environ.get("PLAN_GATE_TRIGGER_DIRS")
        or os.environ.get("DOC_GATE_TRIGGER_DIRS")
        or DEFAULT_TRIGGER_DIRS
    ).split()
    out = []
    for f in changed:
        if _is_binary(f):
            continue
        if any(f.startswith(d.rstrip("/") + "/") for d in dirs):
            out.append(f)
    return out


def gate(changed: list[str], base: str | None = None) -> int:
    source = _source_changed(changed)
    if not source:
        print("check_plan_brief: PASS - no tracked-source change, plan gate not triggered.")
        return 0

    branch = (
        os.environ.get("GITHUB_HEAD_REF")
        or _git(["rev-parse", "--abbrev-ref", "HEAD"]).strip()
        or _git(["symbolic-ref", "--short", "HEAD"]).strip()
    )
    if branch in ("main", "master", ""):
        print(f"check_plan_brief: PASS - on '{branch or 'unknown'}', not a feature branch; plan gate skipped.")
        return 0

    base_ref = base or os.environ.get("PLAN_GATE_BASE")
    if not base_ref:
        for ref in ("origin/main", "origin/master", "main", "master"):
            if _ref_exists(ref):
                base_ref = ref
                break
    if base_ref and not _ref_exists(base_ref):
        base_ref = None

    if base_ref:
        changed_on_branch = set(_git(["diff", "--name-only", f"{base_ref}...HEAD"]).split())
        changed_on_branch |= set(_git(["diff", "--cached", "--name-only"]).split())
        candidates = sorted(
            p for p in changed_on_branch if BRIEF_PATH_RE.match(p) and Path(p).is_file()
        )
    else:
        candidates = sorted(
            str(p) for p in Path("docs/plans").glob("**/00_brief.md")
        ) if Path("docs/plans").is_dir() else []

    failures: list[tuple[str, list[str]]] = []
    for path in candidates:
        try:
            text = Path(path).read_text(encoding="utf-8")
        except OSError as exc:
            failures.append((path, [f"unreadable: {exc}"]))
            continue
        problems = validate_text(text)
        if not problems:
            print(f"check_plan_brief: PASS - approved brief {path} covers the plan contract.")
            return 0
        failures.append((path, problems))

    print(f"check_plan_brief: FAIL - tracked-source change on feature branch '{branch}' "
          "has no valid approved slice brief.")
    if not candidates:
        print("  No docs/plans/<slice>/00_brief.md was added/changed on this branch.")
    for path, problems in failures:
        print(f"  {path}:")
        for p in problems:
            print(f"    - {p}")
    print("Fix: write docs/plans/<slice>/00_brief.md with every required section and an explicit "
          "'Owner plan approval: <date/name>' line (see .skills/planning.md).")
    print("Bypass is git commit --no-verify (a human acknowledging a skipped gate).")
    return 1


def main(argv: list[str]) -> int:
    args = argv[1:]
    if "--gate" in args:
        base = None
        if "--base" in args:
            idx = args.index("--base")
            if idx + 1 >= len(args):
                print("check_plan_brief: --base needs a ref.", file=sys.stderr)
                return 2
            base = args[idx + 1]
        changed = [line.strip() for line in sys.stdin if line.strip()]
        return gate(changed, base=base)

    paths = [a for a in args if not a.startswith("-")]
    if not paths:
        print(__doc__.strip(), file=sys.stderr)
        return 2

    failed = False
    for path in paths:
        try:
            text = Path(path).read_text(encoding="utf-8")
        except OSError as exc:
            print(f"check_plan_brief: FAIL - {path}: unreadable: {exc}")
            failed = True
            continue
        problems = validate_text(text)
        if problems:
            failed = True
            print(f"check_plan_brief: FAIL - {path}")
            for p in problems:
                print(f"  - {p}")
        else:
            print(f"check_plan_brief: PASS - {path} covers the plan contract.")
    return 1 if failed else 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv))
    except KeyboardInterrupt:
        sys.exit(130)
