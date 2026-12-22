# ADOPT.md — zero-setup prompt to install this governance system in any repo

**How to use:** open the repo you want to govern, paste this entire file into an LLM that can read
and write files. There is nothing to edit, no path to fill in, no repo to clone by hand. The prompt
finds its own inputs (the template is fetched from its public URL, the target is the repo you are
standing in).

If the LLM has no network access, use [`BOOTSTRAP.md`](BOOTSTRAP.md) instead — same prompt, every
file embedded.

This file itself is **not** part of the governance system and is **not** copied into target repos.

---

You are installing an LLM-agent governance system into the repository you are currently in. Do the
whole job without asking anything unless a step below explicitly says to ask.

**Template source (public, read-only):** `https://github.com/alexandru0enache/agents-md`

The system is a lean, repo-agnostic governance model: one root `AGENTS.md` (hard rules + the one
governance rule), two living docs (`docs/REPO_STATE.md`, `docs/LESSONS.md`), a `.skills/` folder of
plain-Markdown behaviour skills, and four **mechanical gates** (pre-commit hook + CI backstop) that
enforce rules by blocking commits instead of relying on the model to remember.

## 1. Locate the target (never ask)

- Target repo root = `git rev-parse --show-toplevel`.
- If that fails (not a git repo), run `git init` in the current directory and use it. The gates
  require git; there is nothing to ask.

## 2. Fetch the template (never ask)

Clone it to a scratch dir outside the target repo — e.g. `$TMPDIR/agents-md-bootstrap`:

```bash
gh repo clone alexandru0enache/agents-md "$TMPDIR/agents-md-bootstrap" -- --depth 1 \
  || git clone --depth 1 https://github.com/alexandru0enache/agents-md "$TMPDIR/agents-md-bootstrap" \
  || ( mkdir -p "$TMPDIR/agents-md-bootstrap" && \
       curl -fsSL https://codeload.github.com/alexandru0enache/agents-md/tar.gz/refs/heads/main \
       | tar -xz -C "$TMPDIR/agents-md-bootstrap" --strip-components=1 )
```

If all three fail (no network, no `gh`, no `git`), stop and say so — or use `BOOTSTRAP.md`.
**Never copy the template's `reference/` directory** (64 MB of borrowed third-party clones).

## 3. Copy the system into the target

Copy into the target repo root, preserving the existing `.git`:

- `AGENTS.md`
- `.agents/extensions.yml`
- `scripts/check_docs.sh`, `scripts/check-docs.py`, `scripts/check_file_size.sh`, `scripts/check_plan_brief.py`, `scripts/list-placeholders.py`
- `.githooks/pre-commit`
- `.github/workflows/docs-check.yml`
- `.skills/` (whole folder)
- `adr/TEMPLATE.md`
- `docs/` (whole folder)
- `README.md` — only if the target has no `README.md` of its own

These include **dotfiles / dot-dirs** (`.githooks`, `.github`, `.skills`, `.agents`). Copy the dotted
names explicitly (`cp -a` / `rsync -a`); a plain `cp src/* dst/` skips them. If `.githooks/pre-commit`
is missing, the local gate silently never runs.

Do not overwrite an existing file of the same name unless the step below says to. For an existing
`AGENTS.md` with stale content, use `ADOPT-MIGRATE.md` instead of this file.

## 4. Fill the template from the repo (derive, never invent)

Run `python3 scripts/list-placeholders.py` — it prints a `file:line` list. Then replace every hit
with a value derived from the repo itself:

- **Source path(s)** — `git ls-files | cut -d/ -f1 | sort | uniq -c | sort -rn`, then confirm which
  top-level dirs hold tracked source (commonly `src/`, `lib/`, `app/`).
- **Build / test commands** — read `pyproject.toml` / `package.json` / `Makefile` / `Cargo.toml` and
  use the real command; don't guess.
- **Milestones, toolchain versions, conventions** — read the code and existing docs.

Then set the gate's knobs to match this repo (do not leave the template defaults):

- `DOC_GATE_TRIGGER_DIRS` in `scripts/check_docs.sh` → the source dirs you just found.
- `MAX_LINES_PER_FILE` in `scripts/check_file_size.sh` → `400` unless the repo already has larger
  files. **Do not raise the cap to fit existing monoliths.** Leave it at 400, list the files that
  exceed it in `docs/REPO_STATE.md` as known exceptions, and note the gate blocks them when edited.

Fill `docs/REPO_STATE.md` with the current state and add one real `docs/LESSONS.md` entry.

## 5. Delete the template-meta

Delete the guidance that is not project content (it still contains the literal `[PLACEHOLDER]`): the
top notice blockquote in `AGENTS.md`, the "Before first use" section, the "Setup verification"
checklist, the "Template note" blockquotes in `docs/`, and the format scaffold at the bottom of
`docs/LESSONS.md`.

## 6. Install the hook

```bash
git config core.hooksPath .githooks
chmod +x .githooks/pre-commit
```

## 7. Verify for real (do not claim done without the output)

```bash
bash -n scripts/check_docs.sh && bash -n scripts/check_file_size.sh && bash -n .githooks/pre-commit
python3 -m py_compile scripts/check-docs.py scripts/check_plan_brief.py scripts/list-placeholders.py
python3 scripts/list-placeholders.py; echo "expect: nothing, exit 0"
python3 scripts/check-docs.py; echo "expect: PASS, exit 0"

# size gate must reject 401 lines and accept 400
mkdir -p _adopt_check/src
seq 1 401 > _adopt_check/src/over.py
seq 1 400 > _adopt_check/src/ok.py
printf '%s\n' _adopt_check/src/over.py | FILE_SIZE_TRIGGER_DIRS="_adopt_check/src" MAX_LINES_PER_FILE=400 bash scripts/check_file_size.sh; echo "expect exit=1"
printf '%s\n' _adopt_check/src/ok.py  | FILE_SIZE_TRIGGER_DIRS="_adopt_check/src" MAX_LINES_PER_FILE=400 bash scripts/check_file_size.sh; echo "expect exit=0"
rm -rf _adopt_check
```

Then prove the hook itself fires: stage a change under a source dir with **no** governance-doc change
and confirm `git commit` is blocked; add a governance-doc change to the same staged set and confirm it
passes. Leave that scratch change unstaged/cleaned up when done.

Do **not** edit `scripts/check-docs.py` to make the fact-ownership gate pass. It already treats
bolded labels ending in `:` (`**Fix:**`, `**Problem:**`) as labels, not facts. If it reports a
violation, two docs really do restate one fact — fix the docs, not the gate.

## 8. Report

State: the files installed; the source path(s), build command, `DOC_GATE_TRIGGER_DIRS` and
`MAX_LINES_PER_FILE` you set; the observed output of each gate above (including the blocked commit);
and anything you had to infer. Leave the changes uncommitted unless the user asked you to commit.
