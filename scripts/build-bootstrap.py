#!/usr/bin/env python3
"""build-bootstrap.py - generate BOOTSTRAP.md: one paste-able file that installs the system.

BOOTSTRAP.md = the install steps (taken from ADOPT.md) + every system file embedded verbatim,
so an LLM with no network and no local clone can adopt it by writing the blocks out.

Usage:
  python3 scripts/build-bootstrap.py            # (re)write BOOTSTRAP.md
  python3 scripts/build-bootstrap.py --check    # exit 1 if BOOTSTRAP.md is stale (CI)
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "BOOTSTRAP.md"

# Every file the system installs, in write order. Keep in sync with ADOPT.md step 3.
FILES = [
    "AGENTS.md",
    ".agents/extensions.yml",
    ".skills/README.md",
    ".skills/brainstorming.md",
    ".skills/destructive-command-guardrails.md",
    ".skills/must-not-break.md",
    ".skills/planning.md",
    ".skills/preserve-context.md",
    ".skills/review-before-landing.md",
    ".skills/systematic-debugging.md",
    ".skills/test-driven-development.md",
    ".skills/verification-before-completion.md",
    "adr/TEMPLATE.md",
    "docs/REPO_STATE.md",
    "docs/LESSONS.md",
    "scripts/check_docs.sh",
    "scripts/check-docs.py",
    "scripts/check_file_size.sh",
    "scripts/check_plan_brief.py",
    "scripts/list-placeholders.py",
    ".githooks/pre-commit",
    ".github/workflows/docs-check.yml",
]

# ADOPT.md sections reused verbatim in BOOTSTRAP.md (fill → delete meta → hook → verify → report).
# Splitting there keeps the steps single-sourced; only the "get the files" step differs.
SPLIT_AT = "## 4. Fill the template from the repo (derive, never invent)"
RENUMBER = [("## 4. ", "## 2. "), ("## 5. ", "## 3. "), ("## 6. ", "## 4. "),
            ("## 7. ", "## 5. "), ("## 8. ", "## 6. ")]

PREAMBLE = """# BOOTSTRAP.md — one-file install prompt (no network, no clone needed)

Generated from `ADOPT.md` + the system files by `scripts/build-bootstrap.py`. Do not edit by hand;
run `python3 scripts/build-bootstrap.py` after changing a skill, script, or the AGENTS.md template.

**How to use:** open the repo you want to govern, paste this entire file into an LLM that can write
files. Nothing to edit, nothing to download.

---

You are installing an LLM-agent governance system into the repository you are currently in. Do the
whole job without asking anything unless a step below explicitly says to ask.

The system is a lean, repo-agnostic governance model: one root `AGENTS.md` (hard rules + the one
governance rule), two living docs (`docs/REPO_STATE.md`, `docs/LESSONS.md`), a `.skills/` folder of
plain-Markdown behaviour skills, and three **mechanical gates** (pre-commit hook + CI backstop) that
enforce rules by blocking commits instead of relying on the model to remember.

## 1. Write the files below into the repo root

Write each block to its stated path verbatim (create directories as needed; names with leading dots
are literal, e.g. `.githooks/pre-commit`). Do not reformat or summarise them. Target repo root =
`git rev-parse --show-toplevel`; if that fails, `git init` in the current directory and use it.
Do not overwrite an existing file of the same name except where a step below says to. If the target
has no `README.md` of its own, copy the template's from
`https://github.com/alexandru0enache/agents-md` — it is not embedded here because it must never
overwrite a real one.

"""


def fence_for(text: str) -> str:
    """A backtick fence longer than any run of backticks in text (content has ```bash blocks)."""
    longest = run = 0
    for ch in text:
        run = run + 1 if ch == "`" else 0
        longest = max(longest, run)
    return "`" * max(3, longest + 1)


def payload() -> str:
    parts = []
    for rel in FILES:
        path = ROOT / rel
        if not path.is_file():
            raise SystemExit(f"build-bootstrap: missing file {rel}")
        text = path.read_text(encoding="utf-8")
        if text and not text.endswith("\n"):
            text += "\n"
        f = fence_for(text)
        parts.append(f"### `{rel}`\n\n{f}\n{text}{f}\n")
    return "\n".join(parts)


def build() -> str:
    adopt = (ROOT / "ADOPT.md").read_text(encoding="utf-8")
    if SPLIT_AT not in adopt:
        raise SystemExit(f"build-bootstrap: ADOPT.md has no section '{SPLIT_AT}'")
    steps = adopt[adopt.index(SPLIT_AT):].rstrip() + "\n"
    for old, new in RENUMBER:
        if old not in steps:
            raise SystemExit(f"build-bootstrap: expected heading '{old.strip()}' in ADOPT.md")
        steps = steps.replace(old, new, 1)
    return PREAMBLE + payload() + "\n" + steps


def main(argv: list[str]) -> int:
    rendered = build()
    if "--check" in argv[1:]:
        current = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
        if current != rendered:
            print("build-bootstrap: BOOTSTRAP.md is STALE - run python3 scripts/build-bootstrap.py")
            return 1
        print("build-bootstrap: OK - BOOTSTRAP.md is up to date.")
        return 0
    OUT.write_text(rendered, encoding="utf-8")
    print(f"build-bootstrap: wrote {OUT.name} ({len(FILES)} files, {len(rendered)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
