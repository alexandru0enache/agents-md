#!/usr/bin/env python3
"""Regression tests for scripts/check_plan_brief.py (the planning gate).

Run: python3 -m unittest discover -s tests -v

Locks in:
  - a deliberately weak self-approved brief FAILS (the gate goes red);
  - a complete approved brief PASSES;
  - gate mode blocks a source change on a feature branch without a valid brief;
  - gate mode skips main/master and non-source changes.
"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
GATE = REPO_ROOT / "scripts" / "check_plan_brief.py"

WEAK_BRIEF = """# Brief

## Problem
Camera view=free does not work without pos.

Owner plan approval: me
"""

STRONG_BRIEF = """# Brief — camera view

## Problem
`view=free` without `pos` crashes the camera path.

## Approach + why
Resolve the default position before the view check, because the crash comes from a missing default.

## Scope + non-goals
In: default position. Non-goals: new camera modes.

## Blast radius
Only the camera entry point.

## Risk level
L1 — one module, easy to revert.

## Riskiest slice
- **State.** camera view and position values.
- **Transitions.** entering free view.
- **Preconditions.** position is resolved first.
- **Postconditions.** view set and position defaulted.
- **Invariants.** position is never missing.
- **Liveness.** the camera always initializes.

## Acceptance criteria
- PASS: view=free without pos initializes. FAIL: crash persists.

## Verification plan
Run `python3 -m unittest discover -s tests` and expect OK.

## Assumptions & constraints
No new dependencies.

## Rollback / recovery
Revert the commit.

## The diff
The smallest coherent change in the camera module.

## Governing docs
- `.skills/test-driven-development.md`: red → green → refactor.
- `AGENTS.md`: verify before you claim done.

Owner plan approval: 2026-12-22 Alice
"""


def run_gate(*args, stdin=None, cwd=REPO_ROOT):
    r = subprocess.run(
        [sys.executable, str(GATE), *args],
        input=stdin,
        cwd=cwd,
        capture_output=True,
        text=True,
    )
    return r.returncode, (r.stdout + r.stderr)


def git(cwd, *args):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True)


class DirectModeTests(unittest.TestCase):
    def test_weak_brief_fails(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d, "00_brief.md")
            p.write_text(WEAK_BRIEF, encoding="utf-8")
            code, out = run_gate(str(p))
        self.assertEqual(code, 1, out)
        self.assertIn("missing or weak", out)

    def test_strong_brief_passes(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d, "00_brief.md")
            p.write_text(STRONG_BRIEF, encoding="utf-8")
            code, out = run_gate(str(p))
        self.assertEqual(code, 0, out)

    def test_placeholder_approval_fails(self):
        weak = STRONG_BRIEF.replace(
            "Owner plan approval: 2026-12-22 Alice",
            "Owner plan approval: <pending>",
        )
        with tempfile.TemporaryDirectory() as d:
            p = Path(d, "00_brief.md")
            p.write_text(weak, encoding="utf-8")
            code, out = run_gate(str(p))
        self.assertEqual(code, 1, out)
        self.assertIn("approval", out)


class GateModeTests(unittest.TestCase):
    def _repo(self, tmp, branch, brief=None):
        root = Path(tmp)
        git(root, "init", "-q")
        git(root, "checkout", "-q", "-b", branch)
        if brief is not None:
            p = root / "docs" / "plans" / "camera-ctrl" / "00_brief.md"
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(brief, encoding="utf-8")
        src = root / "src"
        src.mkdir(exist_ok=True)
        (src / "camera.py").write_text("x = 1\n", encoding="utf-8")
        return root

    def test_feature_branch_source_without_brief_fails(self):
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d, "feature/camera")
            code, out = run_gate("--gate", stdin="src/camera.py\n", cwd=root)
        self.assertEqual(code, 1, out)

    def test_feature_branch_source_with_weak_brief_fails(self):
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d, "feature/camera", brief=WEAK_BRIEF)
            code, out = run_gate("--gate", stdin="src/camera.py\n", cwd=root)
        self.assertEqual(code, 1, out)

    def test_feature_branch_source_with_strong_brief_passes(self):
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d, "feature/camera", brief=STRONG_BRIEF)
            code, out = run_gate("--gate", stdin="src/camera.py\n", cwd=root)
        self.assertEqual(code, 0, out)

    def test_main_branch_skips_gate(self):
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d, "main")
            code, out = run_gate("--gate", stdin="src/camera.py\n", cwd=root)
        self.assertEqual(code, 0, out)

    def test_non_source_change_skips_gate(self):
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d, "feature/camera")
            code, out = run_gate("--gate", stdin="README.md\n", cwd=root)
        self.assertEqual(code, 0, out)


if __name__ == "__main__":
    unittest.main()
