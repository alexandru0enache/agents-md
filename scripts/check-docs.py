#!/usr/bin/env python3
"""check-docs.py - fact-ownership gate.

Enforces the "one owner per fact" rule from AGENTS.md: a fact (a bolded rule/fact line)
must live in EXACTLY ONE governance doc. Other docs link to it - they do not restate it.
This catches the failure mode where the model copies a rule into REPO_STATE.md or
LESSONS.md instead of pointing at its owner.

How it works (high precision, low false positives):
  - Extract bolded rule/fact lines from each governance doc (lines like `- **...**` or
    `**...**`). Ordinary prose is NOT compared, so there are no false positives from it.
  - Skip placeholder lines (e.g. `[PLACEHOLDER]` or any line with stray angle brackets) - an unfilled template has no facts yet.
  - Normalize each fact (lowercase, strip punctuation, drop stop words) and compare pairs.
    Two facts are the SAME fact if they are near-identical (difflib ratio >= 0.85) or share
    >= 70% of their tokens with a substantial overlap.

Usage:
  check-docs.py                 # check all governance docs
  check-docs.py AGENTS.md docs/REPO_STATE.md   # check specific files
  # called by .githooks/pre-commit and .github/workflows/docs-check.yml

Exit codes: 0 = clean, 1 = fact-ownership violation, 2 = usage.
"""
from __future__ import annotations

import re
import sys
from difflib import SequenceMatcher

GOVERNANCE_DEFAULTS = ["AGENTS.md", "docs/REPO_STATE.md", "docs/LESSONS.md"]

STOP_WORDS = {
    "the", "a", "an", "and", "or", "of", "to", "in", "on", "for", "with", "is", "are",
    "be", "was", "were", "this", "that", "these", "those", "you", "your", "it", "its",
    "as", "by", "at", "from", "shall", "must", "will", "not", "no", "but", "if", "then",
    "than", "so", "such", "into", "out", "up", "down", "over", "per", "each", "any",
    "all", "other", "own", "same", "too", "very", "can", "just", "do", "does", "did",
    "their", "them", "than", "been", "having", "upon", "which", "whose", "here",
}

# A bolded span ending in ':' is a label that introduces a fact, not the fact itself.
STRUCTURAL_LABELS = {"category", "fix", "verify", "fix/lesson"}


def normalize(text: str) -> str:
    """Lowercase, strip punctuation to spaces, drop stop words, collapse spaces."""
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return " ".join(t for t in text.split() if t not in STOP_WORDS and len(t) > 1)


def is_structural_label(bolded: str) -> bool:
    """True for a bolded label that introduces a fact (e.g. '**Fix:**'), not a fact itself."""
    b = bolded.strip()
    return b.endswith(":") or b.lower().rstrip(":") in STRUCTURAL_LABELS


def extract_facts(text: str) -> list[tuple[int, str]]:
    """Return (line_no, fact_text) for bolded rule/fact lines."""
    facts = []
    for i, raw in enumerate(text.splitlines(), 1):
        body = re.sub(r"^[-*]\s+", "", raw.strip())
        if not body.startswith("**"):
            continue
        m = re.match(r"^\*\*(.+?)\*\*", body, re.S)
        if not m:
            continue
        t = m.group(1).strip()
        if is_structural_label(t):
            continue
        if "<" in t or ">" in t:          # skip lines with stray angle brackets / old markers
            continue
        if t.startswith("["):             # skip link-only lines
            continue
        if len(t) < 8 or len(t) > 200:    # skip noise / long prose
            continue
        facts.append((i, t))
    return facts


def jaccard(a: list[str], b: list[str]) -> float:
    sa, sb = set(a), set(b)
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


def same_fact(ka: str, kb: str) -> bool:
    if ka and ka == kb:                   # exact (order-insensitive via normalization)
        return True
    if SequenceMatcher(None, ka, kb).ratio() >= 0.85:
        return True
    ta, tb = ka.split(), kb.split()
    if len(ta) >= 6 and len(tb) >= 6 and jaccard(ta, tb) >= 0.7:
        return True
    return False


def main(argv: list[str]) -> int:
    docs = argv[1:] or GOVERNANCE_DEFAULTS
    per_doc: dict[str, list[tuple[int, str]]] = {}
    for path in docs:
        try:
            with open(path, encoding="utf-8") as f:
                facts = extract_facts(f.read())
        except FileNotFoundError:
            continue
        if facts:
            per_doc[path] = facts

    if len(per_doc) < 2:
        print("check-docs: PASS - fewer than 2 docs with facts to compare.")
        return 0

    violations: list[str] = []

    # Within-doc duplicates: same fact stated twice in one doc.
    for path, facts in per_doc.items():
        seen: dict[str, int] = {}
        for lineno, text in facts:
            k = normalize(text)
            if k in seen:
                violations.append(
                    f"  - {path}:{lineno} restates a fact already on line {seen[k]} "
                    f"(same doc, two owners)."
                )
            else:
                seen[k] = lineno

    # Cross-doc duplicates: same fact restated in two different docs.
    items = [
        (path, lineno, text, normalize(text))
        for path, facts in per_doc.items()
        for lineno, text in facts
    ]
    flagged: set[tuple[object, ...]] = set()
    for i in range(len(items)):
        path_i, lineno_i, text_i, ki = items[i]
        for j in range(i + 1, len(items)):
            path_j, lineno_j, text_j, kj = items[j]
            if path_i == path_j:
                continue
            if same_fact(ki, kj):
                key = tuple(sorted((path_i, path_j))) + (ki,)
                if key in flagged:
                    continue
                flagged.add(key)
                violations.append(
                    f"  - FACT-OWNERSHIP VIOLATION: '{text_i[:80]}' is restated in both "
                    f"{path_i} and {path_j}. State it once (its owner) and link from the other."
                )

    if violations:
        print("check-docs: FAIL - fact-ownership violated (a fact has >1 owner).")
        for v in violations:
            print(v)
        print("Fix: keep the fact in ONE doc; replace the duplicate with a link to its owner.")
        print("Bypass is git commit --no-verify (a human acknowledging a skipped doc step).")
        return 1

    print("check-docs: PASS - no fact restated in more than one governance doc.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv))
    except KeyboardInterrupt:
        sys.exit(130)
