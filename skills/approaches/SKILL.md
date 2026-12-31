---
name: approaches
description: Work out how to solve a problem the user can already name — settle it with `blind-spots`, map it when stuck, generate structurally different approaches (prior art and a relaxed constraint among them), validate each with an independent critic, then present the survivors with trade-offs and a recommendation. Use when the user says "approaches", "how should we solve/approach/tackle X", "what are our options", "any other options/way?", "none of these work", "compare approaches", "think this through with me", or wants solutions weighed before committing. Works on any topic, with codebase recon when a repo is involved; `--debate` adds external advisors for high-stakes calls. Do NOT use to brainstorm or generate ideas freely, or when stuck on what to build or what the problem is (use `ideation`), to probe an already-chosen plan (use `blind-spots`), or to pick a library or service (use `evaluate-tech`).
argument-hint: '[problem] [--debate]'
effort: high
---

<!-- Generated from https://github.com/nielsmadan/agentic-coding — edits here are overwritten. -->

# Approaches

Find the right way to solve a problem the user can name. Three passes, each putting
judgment somewhere different: **understand** the problem with the user, **diverge** to a
wide set of approaches and cut it to the credible few, then **validate** each survivor
with a critic that never saw the others. You recommend; the user picks.

This is not idea generation. The output is two to four validated approaches and a
recommendation, not a long list. When the user wants ideas, or does not yet know what
problem to solve, that is `ideation`.

## Real forks

A choice of approach is a **real fork** when at least two approaches survive the hard
constraints and either differ in something expensive to reverse (data model, external
interface, a new dependency, the overall architecture) or cannot be called with
confidence. It is not one when one approach clearly dominates or the difference is
cheap to change later. Calling workflows use this test to decide whether to invoke
this skill.

## Embedded use

When another workflow invokes this skill on a fork in its own work (`longshot`'s
approach step, or `chipshot` after the user accepts its offer):

- Skip step 1. The caller's brief and definition of done are the brief; do not
  re-interview.
- Run step 2 with the caller's options among the candidates. If only one credible
  approach survives the cut, there is no fork: say so in one line, with the reason, and
  return it without running critics.
- Run steps 3 and 4 as written; the user picks in step 4.
- Skip step 5. Return the chosen approach, its validation findings and your defaults
  to the caller, which owns planning and every approval gate.

## Follow-up use

Most invocations come mid-conversation, on a problem already being discussed: "any
other way?", "that's a no-go, other options?", "I don't like any of these". There:

- The conversation is the brief. Skip `blind-spots`; ask only for a success criterion
  that is still missing.
- Every option already rejected goes on the cut list with the user's reason, and that
  reason becomes a hard constraint. A new candidate must not share a core mechanism
  with a rejected one; a variant of a rejected idea is the same idea.
- A rejection is evidence the frame may be wrong. Step 2's relaxed-constraint candidate
  is required here, not optional.

## Instructions

### 1. Understand: run `blind-spots`, and map the problem when stuck

Check the request belongs here first:

- Wants ideas, unclear what the problem is, or what to build: say so and switch to
  `ideation`.
- Choosing a library, tool or service: switch to `evaluate-tech`.
- Everything that matters is in the request and there is one obvious way: say so and
  offer to just do it.

Otherwise invoke `blind-spots` on the problem and run it to completion as an embedded
call, so it returns a brief rather than handing off. Tell it the aim is a settled
problem, not a chosen solution: the alternatives its framing challenge surfaces become
candidates for step 2, and the approach is chosen in step 4. Wait for the user's
answers; never close a round with your own recommendations.

**Map the problem** before any approach when the user says they are stuck, or when the
problem spans several independent dimensions (what changes × who it is for × where it
runs, say). Name each dimension and its values, have the user confirm or correct them,
then build the full matrix and mark the cells the current design does not cover. A
partial list of cases is not a map: every combination gets a cell, even if the cell
says "not applicable". The uncovered cells become success criteria.

Success: a brief with purpose, who it serves, success criteria, hard and soft
constraints, non-goals, and settled decisions. Success criteria include the first
real use: what a user does the first time, with no prior state. The critics in step 3
judge against these criteria, so if they are still vague, get them before moving on.

### 2. Diverge, then cut

**Look for prior art first.** Find how established tools, products or people solve the
same problem: a quick lookup when the field is small, `research-tech` or
`research-general` when it is not. Each distinct pattern found is a candidate; keep
the names of the tools that use it for step 4. Skip this only when the problem is
specific to this codebase and has no outside analogue.

Then generate 5-8 candidate approaches with judgment off. No two may share a core
mechanism; varying a parameter is not a new approach. Include:

- the patterns from prior art;
- the alternatives `blind-spots` raised;
- the smallest change or do-nothing option, when it is credible;
- **one candidate that relaxes a hard constraint:** the constraint that rules out the
  most candidates, or the one that costs the most to keep. State what dropping it gives
  up;
- at least one from a breakthrough technique: Crazy 8s, analogical transfer,
  provocation, or TRIZ when a trade-off blocks progress (procedures under
  "Solution-generation methods" in `../ideation/references/frameworks.md`).

In a repo, ground each candidate in what the code does today.

Then cut to the **2-4 credible** ones. Drop any that break a hard constraint, work
against the stated purpose, are ruled out by the existing work, or are dominated by
another candidate. The relaxed-constraint candidate is exempt from the hard-constraint
cut; keep it when it is credible otherwise. Strip scope the brief does not require from
each survivor ("is this solving the stated problem?"). If only one survives, keep it
and validate it anyway; step 4 explains why the others fell.

Keep the cut list for step 4's "also considered" line. Do not show the raw list yet.

### 3. Validate: independent critics

Dispatch one fresh-context critic subagent per surviving approach, in parallel, using
`references/critic-prompt.md`. Each gets the brief and its own approach only — never the
other approaches, your ranking, or your recommendation, because a critic that can see
your favourite tends to confirm it. The relaxed-constraint critic gets the brief with
that constraint struck out, and is told which one. Give critics read-only tools and no
delegation; in a repo, name the files the approach touches.

Reconcile what comes back:

- **Fails a hard constraint, no repair:** drop it and move it to "also considered".
- **Fails fixably:** apply the repair. Re-run that critic only if the repair changes
  the mechanism.
- **An unverified fact decides between approaches:** look it up now (`research-tech` or
  `research-general` for anything beyond a quick lookup), or name it as the test.
  Critics disagreeing on a fact is a lookup, not a vote.
- **The riskiest assumption is cheap to test with a throwaway prototype:** offer one.
  Build it only on the user's yes, label it throwaway, and bring what it taught back
  here.

Without a subagent tool, validate each approach in a separate pass yourself, writing its
verdict before reading the next, and say the check was not independent.

**`--debate`:** after the critics, run `second-opinion --full` with the brief, the surviving
approaches and the critic findings — not your recommendation — and ask each advisor to
pick one and attack the rest. Fold in objections that hold up. Where advisors disagree
with your recommendation, report the disagreement in step 4 rather than smoothing it
over. When the flag is absent but the choice is costly to reverse, suggest it.

### 4. Present the approaches

Put the approaches in a message of their own:

```markdown
**Problem:** <one line from the brief> · **Judged against:** <success criteria, hard constraints>
**Prior art:** <each pattern, one clause, with a tool that uses it>

### A. <name> (recommended)
<how it works in 2-3 lines, grounded in what exists>
- **Trades:** <what it gives up>
- **Validation:** <criteria met / at risk, with the key evidence>
- **Riskiest assumption:** <assumption> → test: <cheapest check>

### B. <name>
...

### R. <name> — if <constraint> is dropped
<how it works>
- **Gives up:** <what dropping the constraint costs>
- **Validation:** <criteria met / at risk, against the brief without that constraint>

**Also considered:** <each cut candidate, one clause on why it fell>
**Recommendation:** A, because <reason tied to the brief>.
**Defaults I chose:** <each choice you filled in, so it can be rejected>
```

Recommend R only when nothing that keeps the constraint meets the criteria, and say so
plainly: dropping a constraint is the user's call. End by asking which way they want to
go. A default they never heard is one they could not reject, so every choice you made
goes in that last line.

### 5. Hand off, for implementation only

Once the user picks:

- **Implementation work:** restate the chosen approach and its settled decisions in a
  few lines, then hand off: `chipshot` for a medium task, `longshot` if they are handing it
  over. Carry the brief forward so the next skill does not re-interview.
- **Anything else** (a decision, writing, business, personal): the presented approaches
  are the deliverable. Stop there.

Write to a file only when asked.

## Boundaries

- Build nothing before the user picks, apart from a prototype they said yes to.
  Reading, searching and lookups are expected.
- Do not re-ask what `blind-spots`, the conversation or the docs already settled.
- One critic per approach, four at most. Critics do not delegate.

## Examples

### Example 1: a code problem

User says: "approaches for making search results update live"
Actions: `blind-spots` reads the search code (Postgres full-text, request/response
only) and asks how fresh results must be and at what traffic; the user says "within
30 seconds, low traffic". Prior art: polling with ETags, SSE, and a "new results"
banner. Diverge to seven candidates (polling, SSE on write, websockets,
`LISTEN/NOTIFY`, a TTL cache, optimistic client updates, the banner) and cut to three.
The SSE critic finds the nginx config buffers responses (at risk, with file:line); the
polling critic shows 15-second polling with ETags meets the criterion at current load.
Result: polling recommended with SSE as the upgrade path. The user picks it, and it
goes to `chipshot` with the brief attached.

### Example 2: a follow-up after a rejection

The user rejected a separate checkout for a credential broker ("every command would
need special logic, that's a no-go. Any other options?"). Follow-up use: no interview;
"no per-command logic" becomes a hard constraint, and a copy-on-write snapshot is cut as
a variant of the rejected checkout. Two approaches keep the separate-user isolation;
the relaxed-constraint candidate runs the broker in the user's own account, giving up
protection against a prompt-injected agent but keeping the token out of its hands.
Result: the user picks R, knowing what it gives up.

### Example 3: a problem the user is stuck on

User says: "we're stuck on where personal config should go, how do we cover it?"
Actions: map first. Three dimensions confirmed with the user: what changes
(instructions, skills, MCP servers, permissions, hooks), who it is for (shared, this
checkout, every checkout), and what the repo has (its own AI config, loadout, none).
The full matrix shows three uncovered cells; those become the success criteria for
step 2.

### Example 4: a high-stakes call

User says: "approaches --debate for moving auth from server sessions to JWTs"
Actions: as Example 1, then `second-opinion --full` on the survivors. One advisor argues for
keeping sessions behind a token-exchange edge; the critics had not covered revocation.
Result: the presentation records that disagreement next to the recommendation.

### Example 5: embedded in longshot

`longshot`'s approach step finds that offline sync could use a CRDT library or
last-write-wins with server timestamps, a data-model choice that is expensive to
reverse. It invokes `approaches` with the settled brief. Step 2 adds an append-only
operation log, and the critics find that last-write-wins loses edits in the user's
stated two-device case.
Result: the user picks the CRDT approach, and `approaches` returns it with the
critic findings. `longshot` drafts its plan around it, with no second interview.

## Troubleshooting

### The approaches are variations of one idea
**Cause:** cut before diverging properly, or skipped prior art or the breakthrough
technique.
**Solution:** return to step 2 and force the mechanism rule: name each candidate's core
mechanism, and replace any that share one.

### The user rejects every approach
**Cause:** a hard constraint, or the framing of the problem, is wrong.
**Solution:** ask which constraint they would give up and what it protects, then run
step 2 again in follow-up use, with that constraint relaxed in one candidate.

### The recommendation fails on first use
**Cause:** the success criteria described steady state only.
**Solution:** add the first real use to the criteria and re-run the affected critics.

### Every critic passes every approach
**Cause:** the brief has no checkable success criteria, or the prompt leaked your
preference.
**Solution:** get concrete criteria from the user, refill the critic prompt from the
template, and re-run.

### `blind-spots` comes back with the solution already chosen
**Cause:** its framing challenge recommended an approach and the user agreed.
**Solution:** if the user explicitly chose it, skip to step 3 and validate that one
approach. Otherwise treat its pick as one candidate in step 2.

### The user says "you pick"
Take it at face value: the recommendation is the decision. Hand off per step 5.
