#!/usr/bin/env python3
"""Regression tests for scripts/check-docs.py (the fact-ownership gate).

Run: python3 -m unittest discover -s tests -v

Locks in the two behaviours that a naive "make the gate pass" edit would break:
  - a real restated fact still FAILS;
  - repeated structural labels (**Problem:** ...) PASS.
"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
GATE = REPO_ROOT / "scripts" / "check-docs.py"


def run_gate(*docs):
    r = subprocess.run(
        [sys.executable, str(GATE), *docs],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )
    return r.returncode, (r.stdout + r.stderr)


class GateTests(unittest.TestCase):
    def test_repo_governance_docs_pass(self):
        code, out = run_gate("AGENTS.md", "docs/REPO_STATE.md", "docs/LESSONS.md")
        self.assertEqual(code, 0, out)

    def test_restated_fact_fails(self):
        fact = "- **Verify before you bind.** Confirm every value against the compiled artifact."
        with tempfile.TemporaryDirectory() as d:
            a = Path(d, "a.md"); a.write_text(f"# A\n{fact}\n", encoding="utf-8")
            b = Path(d, "b.md"); b.write_text(f"# B\n{fact}\n", encoding="utf-8")
            code, out = run_gate(str(a), str(b))
        self.assertEqual(code, 1, out)

    def test_repeated_labels_pass(self):
        labels = (
            "- **Problem:** The system crashed.\n"
            "- **Fix:** Restarted the service.\n"
            "- **Verify:** It runs."
        )
        with tempfile.TemporaryDirectory() as d:
            a = Path(d, "a.md"); a.write_text(f"# A\n{labels}\n", encoding="utf-8")
            b = Path(d, "b.md"); b.write_text(f"# B\n{labels}\n", encoding="utf-8")
            code, out = run_gate(str(a), str(b))
        self.assertEqual(code, 0, out)


if __name__ == "__main__":
    unittest.main()
