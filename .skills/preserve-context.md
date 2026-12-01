# Skill: Preserve Context (Handoff & Resume)

## When to use
At the end of a session, before a handoff, or before the context is compacted/lost — and when
resuming, to restore state before acting. Keeps multi-session work coherent instead of rebuilding
it from scratch (or worse, forgetting it).

**Scope.** Limited to capturing state before a stop and restoring it on resume. Do not make
substantive changes while preserving.

**Handoff.** End of the sequence. On resume, restore then verify before acting.

## The behavior (hard constraints)
1. **Capture before you stop.** When wrapping up, record: current state, what just changed, the open
   decisions (with why + what it costs if wrong), and the concrete next steps. Prefer a durable
   artifact (`docs/REPO_STATE.md`, a handoff/notes file) over memory — the thread is the artifact.
2. **One owner per fact.** State the current state in ONE place so the next session doesn't reconcile
   conflicting notes. Others link; they don't restate.
3. **On resume, restore then verify.** Before acting on a resumed session, re-read the state/artifact
   and confirm it matches your assumption. If the artifact is missing or stale, say so and re-derive —
   don't proceed on a guess.
4. **Separate converged from open.** Record what's decided and done. Leave open questions and
   unresolved review feedback as open — don't pretend a half-converged discussion is settled.

## What does NOT count as a handoff
- "Pretty much done with X" with no next step.
- A status buried in chat that the next session has to re-discover.
- Recording an open decision as if it were settled.
