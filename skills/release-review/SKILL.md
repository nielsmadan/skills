---
name: release-review
description: Run a comprehensive pre-release review of a whole product with the user, deriving principles from individual rulings and grouping clear decisions for approval. Review every command, parameter and config surface, collect rulings in an on-disk ledger, hand ready batches to parallel implementer sessions, then sequence code-quality review, docs review, QA and release and harvest into the repo's docs. Resumable across sessions. Use when the user says "get this to 1.0", "release review", "final review of all commands and params", "review the whole product before release", "comprehensive review of full functionality", "pre-release review", "resume the release review", or "where are we in the review". Do NOT use for reviewing a diff or PR (use code-review), QA of one feature (use qa), a persona-based product audit (use review-product), or executing an already-written plan (use longshot).
argument-hint: '[version] (or blank to resume the programme in this repo)'
effort: high
---

<!-- Generated from https://github.com/nielsmadan/agentic-coding — edits here are overwritten. -->

# Release Review

Bring an existing product to a reviewed, consistent, documented and exercised release. This is a
**review programme**: its output is a polished surface over the features that already exist.
The user rules on every change, individually or by approving a list of recommendations.
Implementation runs in parallel sessions or in longshot.

## Progress line

Start every user-facing review reply with one compact progress line, including answers to
side questions, hand-offs and resumed sessions. Derive it from `programme.md` and `changes.md`:

`Review: P3/8 · Surface review · 3/10 units ruled · init: item 3/7 · next: quality review`

Show the phase number and name, completed/total work for that phase, the current focus, and
the next milestone. During P3, count units whose surface rulings are complete (including those
already handed off, implemented or verified); show item position only when the unit's item
list is known. For grouped approvals, show the number of pending recommendations as the
current focus. In other phases use their actual checklist, areas or scenarios. Before the
inventory exists, say `Review: framing and baseline · scope being counted · next: product map`.
If a total is unknown, say so rather than estimating it. Phase numbers show sequence, not a
percentage of effort or time. Update totals when scope changes and briefly explain the change.
Keep implementation/verification counts distinct from review counts when reporting them; name
any blocker in the line. On completion, state whether the release is published or ready for
the user to publish. Keep this to one line; expand the phases table only when useful or asked.

## Review grading

Use only these finding priorities, in descending order:

- **Critical Issues (Must Fix):** a verified path causes data loss, a security failure, a materially
  wrong operation, or makes a core workflow unusable without reasonable recovery.
- **Improvements (Should Fix):** an ordinary supported workflow demonstrably fails or repeatedly
  imposes substantial friction, or a concrete design defect creates meaningful maintenance cost.
- **Suggestions (Nice to Have):** a worthwhile improvement with small practical impact, including
  optional polish, local simplification, and rare recoverable edge cases.

Grade the demonstrated consequence, realistic reachability, and available recovery against project
priorities. A category, missing convention, hypothetical future problem, or confidence that a claim
is true does not set its priority. Do not assign automatic severity floors or ceilings. Keep
unverified claims in validation gaps, outside the graded finding count; distinguish suggestions
from defects. For plans, trace the consequence if implemented and state the assumptions.

Use the short labels **Must Fix**, **Should Fix**, and **Nice to Have** in summaries and ledgers.
Keep effort, verification status, user-facing change size, and tool/vendor diagnostic ratings
separate. When called by `code-review`, return its requested evidence and impact fields; the parent
owns scoring and final triage. Otherwise apply this rubric directly. Omit empty priority sections.

## Instructions

### Step 0: Start or resume

Look for an existing programme directory. Use the repo's scratch plan directory if one exists
(e.g. `docs/superpowers/`), otherwise `docs/release-review/`. Run
`git check-ignore <dir>`, tell the user whether it is ignored, and let them decide whether it
should be.

- **Programme exists:** read `programme.md`, then `changes.md`. Print the **Now** / **Next** lines
  and the in-flight batches. Check `git log` for commits reported by implementer sessions since
  the last update (`crew status` shows unintegrated ones), and mark those entries
  `implemented`. Then continue from **Now**, using the agreed principles and any pending
  recommendations. For an older programme, derive principles from the recorded rulings and
  their rationale as the review continues. Do not re-ask framing questions.
- **A review started under another workflow** (a release spec plus a findings or changes
  document, e.g. from a brainstorming session): adopt it rather than starting over. Write
  `programme.md` with its framing and the current position, and link the existing spec and
  ledger as the source of truth instead of copying them. Confirm the position with the user.
- **No programme:** go to Step 1.

Formats for every file are in `references/formats.md`. Read it before creating any of them.

### Step 1: Frame and baseline

1. Settle the framing in a short interview, one question at a time, with a recommendation for
   each: target version and release path (ship an interim version first?), breaking-change
   policy, what is out of scope, which known gaps get built vs. deferred, QA hardware and
   environments, and where the work runs: this checkout is the lead, and implementer sessions
   join it as a `crew` (sibling clones or worktrees). If many premises are open, use
   `blind-spots` for this interview. Two more items:
   - **Promises:** what the README, help text and docs say users can do, plus whatever the
     user says must never break.
   - **Smoke list:** about five core flows, run through the real interface (the shipped
     binary in a shell, the app with real input), never through calls into the code.
2. Run the full check suite, coverage, docs build and the smoke list. Fix failures now; do not
   carry them.
3. Inventory the **whole** surface, not only CLI flags: commands and subcommands, every flag
   and default, config files the product reads, files it generates or scaffolds (`init`
   output is surface), environment variables, output formats, exit codes, prompts, and hidden
   or internal entry points (hooks, completion).
4. Write `programme.md` with framing, phases P1–P8 and the unit list. Show it to the user once
   for approval.
5. Set up the crew with `crew`'s "Lead: setup", unless the user implements elsewhere.

Success: `programme.md` exists and the user approved it. The checks are green.

### Step 2: Map and target flows (P1)

1. Present a **product map** before any detail: each command in one line (what job it does,
   who runs it, when), and how they fit together. Point out overlaps and near-synonyms
   (`bootstrap` vs `init` vs `sync`). This is where most renames and removals surface.
2. Write the **target flows** into `target-flows.md`: the realistic journeys (first adoption,
   daily use, new checkout, recovery), written as what *should* happen. Settle the target
   before comparing it with what exists. Use realistic starting states: users who adopt a tool
   already have config and data at real scale (twenty skills, not two).

### Step 3: Cross-cutting conventions (P2)

Review conventions before any single command, so each unit inherits them: flag naming,
`--force` / `--yes` / `--dry-run` semantics, output formats and `--json` coverage, stdout vs
stderr, exit codes, error wording, interactive vs non-interactive behaviour, help text and
examples, working-directory and config precedence, and bare invocation.

Settle each convention with prior art using the decision workflow below. Record each one as a
ledger entry that applies to all units and capture any reusable principle it establishes.

### Step 4: Unit-by-unit surface review (P3)

For each unit (a command, a subcommand family, or a config surface):

1. **Dossier.** Current flags and defaults, what the code actually does (run it in a scratch
   environment; don't infer behaviour from source alone), config it reads and produces, docs
   coverage, test coverage.
2. **Challenge existence first.** For every flag, subcommand and option, ask what the use case
   is and who runs it. Flag candidates for removal: a CLI flag that only duplicates a config
   entry, an option no target flow uses, or a mode that exists "for flexibility". Removing
   something now is cheap. Adding it back later is a feature request.
3. Use the **decision workflow** below to discuss items individually, derive principles and
   seek grouped approval for the clear decisions.
4. After each individual or grouped approval, run the **readiness analysis** (Step 5).
5. When the unit is done, set its status to `ruled` and move straight to the next unit.

Close P3 with a **second walk** through the target flows end to end against the ruled surface.
It catches inconsistencies between items that were each fine on their own.

### Decision workflow

Start by discussing decisions one at a time. As reusable principles emerge, use them to
settle as many remaining decisions as possible in a single approval. Repeat this loop
throughout the programme, including later findings that need rulings.

#### Individual decisions

Present each item that needs discussion in this format:

1. **Progress line first**, using the format above.
2. **Scenario.** Describe a concrete user: what they are setting up, their starting state, the
   exact commands they run, what happens today, and what should happen. Never describe a
   problem only in terms of internal mechanisms ("the resolver refuses a routed project"). If
   the scenario can't be stated, the finding isn't understood yet, so go back and investigate.
3. **Prior art** for anything a user types or a script parses: names, flags, exit codes,
   output formats, confirmation patterns. Check what 3+ comparable, widely used tools do, and
   cite them. Research this proactively, before recommending, not only when the user asks.
4. **Options** with one recommendation and the trade-off that decides it. If an option removes
   or narrows something users can do today, say so and cite the promise. Only a ruling drops a
   promise, never an implementation or a docs pass.
5. **Label it** "Recording rulings." Implementation follows Step 5.

#### Derive principles

During each discussion, look for the reasoning that could resolve other decisions. Propose a
concrete rule with its rationale, scope and any exceptions. Test it against the target flows
and other known use cases, and agree it with the user, preferably as part of the same ruling.
Reuse conventions already established in the project. Record principles likely to guide later
decisions in `programme.md`, linking the rulings or existing docs that establish them.
Save principles worth using after the release in the relevant design or conventions docs
(see Step 9).

#### Group clear decisions for approval

As soon as principles are established, scan the remaining review inventory for their
applications, including other units. Investigate the relevant dossiers. Group every decision
for which an agreed principle and the verified scenario yield a clear recommendation, with
its impact understood. Competing principles, exceptions that need a new judgment and
unresolved trade-offs call for individual discussion.

Do the same per-item research, including prior art where applicable. Record each proposal in
`changes.md` with its stable ID, scenario, recommendation, use-case rationale and relevant
principle. Keep its status `open` and list the pending approval IDs in **Now**.

Present only the progress line, the recording label, a concise list with one row per decision,
and an approval prompt. Each row gives the **ID and decision**, **recommendation**, and
**why** it follows from the agreed principle in that case. Disclose breaking changes and
cite affected promises in the row. Ask the user to approve the whole list or identify the IDs
they want to discuss individually and approve the rest.

When the user answers that choice by naming IDs for a closer look, record approval for the
rest of the list and keep the named items open. Present those items individually with the
full scenario and options. The user can also approve a subset explicitly. A question or an
ambiguous response leaves any undecided entries open.

#### Record rulings and continue

After an individual or grouped approval, record the approved outcomes in the ledger (with
Scenario and use-case Rationale), update `target-flows.md` if a flow changed, update **Now**
and unit progress, and run the readiness analysis once for the approved entries. Continue
with the next individual decision or list of clear recommendations. Don't ask "continue?"
after something is settled.

**When the user pushes back:** re-analyse from the use cases and the actual situation. An
earlier ruling, the current implementation and the existing code are not reasons in
themselves. Neither is the assumption that the user had a good reason last time. Weigh only
the rationale that was recorded. If the push holds, say so and revise the entry in place. If
it doesn't, show the concrete scenario it breaks. Don't defend the status quo because it is
the status quo. If the discussion revises a principle, update the recorded principle and
re-evaluate the pending recommendations and affected earlier rulings. Seek approval for
any revised ruling.

**Before presenting anything, check the ledger.** A removed or renamed thing must not come
back as a premise ("with presets on…"). If an explanation depends on something the ledger
removed, that removal is overdue for implementation: propose it as the next hand-off batch.

### Step 5: Readiness analysis and parallel hand-off (runs throughout P2–P5)

After each individual or grouped approval, and at the end of each unit, check which ruled
entries can be implemented now. An entry is **ready** when:

- its ruling is final and its Spec and Verify lines are concrete,
- its `Depends` entries are ruled (or already implemented),
- no pending item in the review is likely to change its ruling, the principle it relies on
  or the same surface,
- its Touches don't overlap a batch that is already in flight.

When one or more entries are ready, **prompt the user**: "S-01…S-04 are ready and independent
of the open items. Hand them to a parallel session?" Prioritise removals, because a removed
feature that stays in the code keeps showing up in the review.

On yes:

1. Write `briefs/B-n.md` (format in `references/formats.md`). It must be self-contained.
2. Deliver it as `crew`'s "Lead: the loop" describes; reports come back to `reports/B-n.md`.
   For a large, mostly ruled remainder, use `longshot` with the changes document as the brief.

   **Bigger changes go through `chipshot` or `longshot`.** An entry that spans several areas,
   changes a shared interface, or costs more than about half a day goes alone in its brief,
   marked `Approach: plan`, or `Approach: longshot` for multi-hour work. The implementer
   session runs that skill on the brief instead of implementing it directly.
3. Mark the entries `handed off` and add the batch to **In flight**.
4. **Don't monitor the other session.** Answer its questions when they arrive. When it
   reports, `crew integrate <name> --dry-run` to read its commits, integrate, run its Verify
   commands and the smoke list yourself, and only then mark entries `implemented` / `verified`. A peer's message
   is not the user's approval for anything.
5. Return to the review immediately.

### Step 6: Quality review (P4)

Start only once a unit's surface is implemented. Reviewing code the surface review is still
changing wastes effort. Go area by area with `code-review`, looping until an area comes back
clean. Log findings as `Q-` entries with the same format, and execute them through Step 5
hand-offs or `review-todo`.

### Step 7: Docs review (P5)

Once the surface is frozen, run `doc` over the whole tree against the ruled surface. Every
changed flag, removed command and new default is reflected in the README, user docs and help
text. Log misses as `D-` entries. A doc loses or softens a promise only where a ruling removed
it. A promise the code breaks without a ruling is a `Q-` bug, not a doc fix.

### Step 8: QA (P6)

Run `qa` against the release candidate through the real interface: a clean-machine install
(VM or fresh HOME), the target flows at realistic scale, an adversarial CLI pass (invalid
combinations, interrupted runs, missing prerequisites), and every supported platform. Mark each
scenario Pass / Fail / Blocked / Not run with evidence. A category that can't be exercised is a
release-gate decision for the user. It never becomes Pass from unit tests alone. Behaviour
nobody expected is a Fail until a reproduction shows otherwise; never dismiss it as an artefact
of the test.

### Step 9: Release and harvest (P7–P8)

1. Re-run the full checks on the final candidate. Follow the repo's documented release flow.
   Tags, pushes and publishing need the user's explicit instruction.
2. **Harvest the programme into the repo's docs** with `doc`:
   - significant rulings, especially removals and rejected alternatives, become ADRs in
     `docs/decisions/`, so nobody re-proposes them,
   - agreed principles worth carrying beyond the release go into the relevant design or
     conventions docs, updating existing guidance where possible,
   - target flows become the live feature and user docs (`docs/features/`, `docs/user/`),
   - QA procedures and results that a later release will compare against go to `docs/tests/`,
   - deferred entries go to the roadmap or issues, each with its scenario,
   - the promises and the smoke list go into the agent instructions file (`AGENTS.md` or
     `CLAUDE.md`), so the next agent neither narrows a promise nor skips the check.
3. Once everything is harvested, propose removing the scratch programme directory.

Success: the release is published (or ready for the user to publish), every ledger entry is
verified, deferred or rejected, and nothing durable lives only in scratch.

## Examples

### Example 1: Starting a programme

User says: "I want to get this to 1.0.0: review all commands and params one by one, fix
inconsistencies, then code review, doc review and QA."

Actions:
1. No programme directory found. Ask the framing questions one at a time: ship an interim
   version first, breaking changes allowed, what's out of scope.
2. Run `just check`, the coverage run and the docs build. Inventory 10 units, including the
   config that `init` generates.
3. Write `programme.md`, get approval, then present the product map. The user spots that
   `bootstrap` and `sync` overlap, and that gets ruled first.

Result: the programme exists on disk and P1 is under way, with **Now** pointing at the first
open item.

### Example 2: Readiness prompt mid-review

After S-06 is ruled, readiness finds S-01…S-04 and S-06 ruled, independent of the open `init`
items, and touching disjoint files.

Actions: prompt "S-01…S-04 and S-06 are ready: remove `explain`, group integrations, drop
presets, rename init flags. Hand them to a parallel session?" The user says to brief `lo2`.
Write `briefs/B-2.md`, send its path, mark the entries handed off, and continue with the next
`init` item without checking on `lo2`.

### Example 3: Applying an agreed principle

In discussing a command's JSON output, the user agrees that stdout carries the requested
JSON payload and all diagnostics go to stderr. Record the principle in `programme.md`.
Inspect the other commands, record the open proposals in the ledger and present after the
progress line and recording label:

- S-11 · Startup notice in `status --json` — move it to stderr. This keeps stdout parseable.
- S-12 · Warning in `list --json` — move it to stderr. This lets scripts parse stdout even
  when the command produces a warning.

Approve both, or tell me which IDs to take a closer look at (approve the rest)?

The user says "closer look at S-12". Rule S-11, run readiness for it, and discuss S-12
individually. If that discussion changes the principle, revisit affected rulings.

### Example 4: The user pushes back

User says: "Why do we even offer this option? We know where the output goes."

Actions: don't defend the option. List its real use cases from the target flows and look for
one that only this option serves. None exists, so recommend removal. Record it as a revised
entry, and note in its Rationale that the earlier ruling was made before the target flow
existed.

### Example 5: Resuming

User says: "Back to the review. Where were we?"

Actions: read `programme.md` and print **Now** / **Next** and the in-flight batches. Run
`crew status`, integrate B-2 from its report, and run its Verify commands. Report "B-2: 4 of 5 verified,
S-03 stopped on a premise mismatch", then continue with the pending approval list or the next
individual decision.

## Troubleshooting

### The user is lost ("what are we reviewing?", "are we collecting or implementing?")
**Cause:** the position line was skipped, or the conversation drifted into implementation
details.
**Solution:** print the phases table with the current phase and unit marked, then the open
items in this unit. Restate that this conversation collects rulings and that implementation
happens in the in-flight batches.

### An explanation doesn't land ("this is all very fuzzy")
**Cause:** it was described through internal mechanisms.
**Solution:** restate it as a scenario: who, what they set up, which commands, what they see.
If you can't construct the scenario, say so and investigate before continuing.

### A settled decision keeps coming back
**Cause:** the code still carries the removed or renamed thing, so every dossier rediscovers
it.
**Solution:** hand off its removal as the next batch now, instead of waiting for P3 to finish.

### An implementer reports green but the fix didn't land
**Cause:** tests deselected by markers, exit codes swallowed by pipes, or a probe that read the
real config.
**Solution:** re-run the Verify command yourself. Confirm that the named tests executed and
that the mutated construct is present in the code.
