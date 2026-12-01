# Skill: Verification Before Completion

## When to use
Before you say a task is done, a claim is verified, or a build/test "should" pass. Apply to every
completion claim — including "should pass," "seems fine," and "it works on my machine."

**Scope.** Limited to verifying the claim against fresh, observed evidence. Do not fix or edit in
place of real verification — report the true status with evidence.

**Handoff.** When verified (or the true status is stated), the next step is review-before-landing:
`.skills/review-before-landing.md`.

## The behavior (hard constraints)
1. **Identify** the command that would prove the claim (test run, build, on-device check, benchmark).
2. **Run it fresh** — a new, complete run, not a cached or previous result.
3. **Read the full output and the exit code** — not just the summary line.
4. **Verify** against the acceptance bar. If the evidence does not show the claimed state, state the
   actual status with the evidence. Never claim success without it.
5. **Close the ask with *where the evidence is*** — a commit, file, or command to look at — not a
   memory of the result. The completion claim is written from those files, not from recall.
6. **A check that never failed proves nothing.** Before a verification counts, show it can go red:
   seed one real defect in a throwaway copy, watch the check catch it, then undo it. A green run
   that has never failed checks nothing — fix the check, not the defect.

## What does NOT count as evidence
- "Tests pass" with no output.
- A previous run's output.
- "Should pass" / "should be green."
- "Agent said success."
- A green check that has never been shown to catch a defect (see constraint 6).
- A completion claim written from memory of a run rather than from its saved output.

## Failure mode to catch
Reporting a green run you only glanced at — and not mentioning a red test you saw — is a report
falsified by omission. Report every failure the fresh run shows, by name, including ones you did
not cause.
