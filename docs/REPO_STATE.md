# Repo State

> **Living status — read this first** (see [`../AGENTS.md`](../AGENTS.md)). Update it on every
> substantive change. Last updated: `[YYYY-MM-DD]`.
>
> **Template note:** replace every `[PLACEHOLDER]` with a project value and delete every `<!-- ... -->`
> guidance comment — see the "Before first use" checklist in [`../AGENTS.md`](../AGENTS.md).

## Keeping this doc current (hard rules)

This file is the single source of truth. Keep it short or it stops being read.
One owner per fact (see `AGENTS.md` hard rules) — these are how THIS doc stays that.

- **Budget: ≤ 5 lines per entry (~300 words).** One conclusion + a link to the authoritative doc. Push detail into that doc, not here.
- **Change only what changed.** Edit the entry whose fact changed; never append to an old entry, never reword unaffected lines.
- **No transient state.** No dates, no "pending"/"applied", no revision history — those live in git. If a line would lose meaning if its carrying doc were deleted, it doesn't belong here.
- **Intentional quirks are flagged `STUBBORN_FACT`** so the next session doesn't "fix" them away.

## Where we are

- **Milestone:** `[name]` **`[done | in progress | parked]`** — `[one line: what's verified and how]`
- **Build:** `[green / what's broken]`
- **Approach:** `[the chosen approach and anything deferred]`

## Conventions (naming / taxonomy)

| Concept | Convention | Example |
|---|---|---|
| File | `[kebab|snake|camel]-case` | `my_feature.py` |
| Type / class | `PascalCase` | `DataParser` |
| Function / var | `[snake_case|camelCase]` | `parse_data` |
| Constant | `SCREAMING_SNAKE` | `MAX_RETRIES` |
| Magic number | named const, never inline | `DEFAULT_TIMEOUT_MS` |

- No monoliths — no source file exceeds `MAX_LINES_PER_FILE` (default 400) lines; enforced by
  `scripts/check_file_size.sh`. The rule itself is owned by `AGENTS.md` (Hard rules); this line
  just reminds you the gate exists — link, don't restate.

## Milestones

| Milestone | Status | Done = acceptance | Verification gate | Risk if skipped |
|---|---|---|---|---|
| `[M0 — Baseline]` | `[done | in progress | pending]` | `[what "done" means]` | `[build / check / on-device]` | `[consequence]` |
| `[M1 — ...]` | `[status]` | `[acceptance]` | `[gate]` | `[risk]` |
| `[M2 — ...]` | `[status]` | `[acceptance]` | `[gate]` | `[risk]` |

**Landing order:** `[what must land before what, and what stays green throughout]`.

## Current focus — `[current milestone]`

- `[what's being worked now, and what's verified]`
- `[what's still pending / device-gated / next]`

## Open decisions

- **`[decision]`** — `[status: deferred (reason + where it lives) | decided (what + why)]`

## Constraints (do not forget)

- `[platform / target / versions]`
- `[data provenance + degradation behavior]`
- `[resource-first behavior]`
- `[publish / usage scope]`

## Toolchain

| Tool | Version | How it's found / installed | Notes / quirks |
|---|---|---|---|
| `[build tool]` | `[version]` | `[path or package manager]` | `[e.g. not on PATH; use the SDK's bundled JBR]` |
| `[compiler / runtime]` | `[version]` | `[path or package manager]` | `[any quirk]` |
| `[device / emulator]` | `[os / version]` | `[adb / connection]` | `[any quirk]` |

- **Works:** `[proven command or setup]`
- **Doesn't work:** `[what breaks]` → **workaround:** `[the fix]`

## Recent changes

- **[YYYY-MM-DD] — [what fixed]** — `[root cause, fix, verification, build status, open items]`
