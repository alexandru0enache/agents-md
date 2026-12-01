#!/usr/bin/env python3
"""list-placeholders.py - inventory of unfilled template placeholders.

Prints every remaining fill-in placeholder in the governance files, one per line as
`file:line: [placeholder]`, so an agent adopting the template has a deterministic checklist
instead of hunting through Markdown by eye:

    1. Run this script.
    2. Fill in each listed placeholder with a project value (derive values from the repo,
       don't invent them).
    3. Delete the template-meta below (it is guidance, not a fill-in slot): the top
       AGENTS.md notice blockquote, the "Setup verification" checklist, the "Template note"
       blockquotes in docs/, and the format scaffold at the bottom of docs/LESSONS.md.
    4. Re-run until it prints nothing.

A placeholder is any `[...]` that is not a checkbox (`[ ]`) and not a Markdown link
(`[text](url)`). Use `--summary` for a per-file count.

Usage:
    list-placeholders.py                # check the default governance files
    list-placeholders.py AGENTS.md docs/REPO_STATE.md   # check specific files
    list-placeholders.py --summary

Exit code: 1 if any placeholder remains, 0 if none remain (so it can answer
"is setup done?").
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

DEFAULT_FILES = ["AGENTS.md", "docs/REPO_STATE.md", "docs/LESSONS.md"]

# [content] that is not a checkbox ("[ ]") and not a Markdown link ("[text](url)").
_PLACEHOLDER_RE = re.compile(r"\[([^\]\n]+)\](?!\()")


def _split_argv(argv: list[str]) -> tuple[bool, list[str]]:
    summary = False
    rest = list(argv)
    while rest and rest[0] == "--summary":
        summary = True
        rest = rest[1:]
    return summary, rest


def main(argv: list[str]) -> int:
    summary, files_arg = _split_argv(argv)

    files = [Path(a) for a in files_arg] if files_arg else [Path(f) for f in DEFAULT_FILES]

    hits: list[tuple[str, int, str]] = []
    counts: dict[str, int] = {}
    for path in files:
        if not path.exists():
            print(f"{path}: (missing)", file=sys.stderr)
            continue
        n = 0
        for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for m in _PLACEHOLDER_RE.finditer(line):
                if m.group(1).strip():  # skip checkbox "[ ]"
                    hits.append((str(path), i, m.group(1).strip()))
                    n += 1
        counts[str(path)] = n

    if summary:
        for path in files:
            print(f"{counts.get(str(path), 0)}\t{path}")
        return 1 if any(counts.values()) else 0

    for path, line, content in hits:
        print(f"{path}:{line}: [{content}]")
    return 1 if hits else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
