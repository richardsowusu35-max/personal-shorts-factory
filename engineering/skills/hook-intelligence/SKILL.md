---
name: hook-intelligence
description: Use when finding, scoring, editing, or testing the opening hook of a short-form clip and deciding whether a moment earns attention without distorting the source.
---

# Hook Intelligence

## Purpose
Identify strong openings from real source material and preserve the promise, context and truth of the moment. A hook is an editorial hypothesis to test, not a guarantee of views or virality.

## Trigger
Activate when selecting clip start points, ranking candidate openings, evaluating the first seconds, rewriting an opening, or comparing retention-oriented edits.

## Required inputs
- Authorized source media and rights record.
- Transcript with timestamps and speaker turns where available.
- Candidate clip boundaries and enough preceding/following context to assess meaning.
- Target audience and intended content category.
- Human-defined evaluation rubric and test objective.

## Procedure
1. Search for moments with a clear question, surprising claim, useful result, conflict, transformation, demonstration or strong emotional beat.
2. Inspect the full context around each candidate. Do not rank a sentence in isolation.
3. Evaluate the opening using explicit, separately defined dimensions: immediate clarity, audience relevance, information/value promise, curiosity, emotional or demonstrative force, and fidelity to the source.
4. Record evidence for each dimension and distinguish transcript evidence from editorial judgment.
5. Check whether the hook makes a promise that the remainder of the clip actually fulfils.
6. Test alternative start points and trims using the same source and audience assumptions.
7. Preserve speaker meaning. Do not invent a claim, splice unrelated statements into a false causal sequence, remove a material qualification, or imply endorsement.
8. Keep a control version and compare human-rated clarity/context/value before any audience experiment.
9. Only use real audience retention or engagement data when the platform supplies it and the experiment has adequate exposure. Do not infer success from views alone.
10. Feed observed failures and successful patterns back into the rubric and test fixtures.

## Evaluation record
For each candidate, record:
- Candidate ID and source time range.
- Opening transcript and surrounding context.
- Rubric dimensions, scores, rationale and reviewer.
- Promise made by the hook and whether the clip fulfils it.
- Context/factual-integrity risks.
- Alternative opening and control comparison.
- Audience experiment metrics, if available.

## Stop conditions
- Rights are unverified.
- The opening depends on misleading edits or missing context.
- Transcript/timing confidence is too low to identify the moment reliably.
- The hook promise is not fulfilled by the clip.
- There is no defined audience or evaluation objective for a proposed optimization.

## Required output
A ranked candidate-hook report with evidence, context checks, score definitions, human review and a control comparison. Never auto-publish or claim virality.


## Growth-system handoff
- For topic/audience/competitor research, hand off to `audience-growth-intelligence`.
- For 6–10 three-layer opening variants and controlled tests, hand off to `hook-experiment-engineering`.
- For destination-specific caption/metadata/export decisions, hand off to `platform-native-distribution`.
- Keep source fidelity and promise-to-payoff as hard editorial gates. A high numerical hook score never overrides them.
