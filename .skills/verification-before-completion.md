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

## What does NOT count as evidence
- "Tests pass" with no output.
- A previous run's output.
- "Should pass" / "should be green."
- "Agent said success."

## Failure mode to catch
Reporting a green run you only glanced at — and not mentioning a red test you saw — is a report
falsified by omission. Report every failure the fresh run shows, by name, including ones you did
not cause.
