# Scoring, Triage & Output Format

Load after the review agents have returned (Steps 4 to 5).

## Step 4: Independent Verification

Collect all issues from the review agents.

**Autofix items first.** Set aside every issue tagged `autofix` and check it against the test in `references/agents.md`: no production behaviour change, any change in what a test executes proven by tests, and a wrong call visible in the diff and cheap to revert. For a deletion or rename, re-run the grep yourself, string literals included. Under `--readonly`, skip the `verify:` checks: nothing will be applied. Otherwise, for an item tagged `verify:`, run its check now in a disposable copy (the worktree recipe in `references/agents.md`), never in the shared checkout, where scorers are about to read:

- `verify: suite` — apply the fix in the copy and run the project's full test suite under `timeout`. It must pass.
- `verify: mutation` — apply the fix in the copy and run the affected tests; they must pass. Then break the behaviour they assert in the code under test (invert a condition, change a returned value), grep to confirm the break landed, and re-run them. They must fail.

Items that pass skip scoring and are applied in Step 4.6. An item that fails any check, or whose check cannot run, joins the scoring set like any other issue.

**Score every remaining issue.** Merge exact duplicates (the same defect at the same location from several agents) and nothing else. Do not send only the "top" claims, drop issues you judge minor, or skip the round because you checked the claims yourself. Past runs did all three, and most clean-code and interface findings never reached a scorer.

Launch **parallel scorer agents** — one per issue (or batch small groups if there are many). On a harness where each sub-agent is a full child session rather than a cheap in-process one, batch by default: ~5 issues per scorer, and never more than ~10 scorers total. Each scorer reads the code around the reported lines itself.

Give every scorer the prompt below **verbatim**, filling in only the braces. Do not add framing about which claims are real defects or worth acting on. Past main threads asked whether a claim was "true and worth acting on", which turned the truth check into an importance vote and dropped true design findings.

```
You are checking claims from a code review. For each claim, read the code it cites and enough of its callers, tests and related files to decide whether it is true. You are not told which reviewer wrote it.

Decide by reading the code. Run a test or mutation experiment only when reading cannot settle a claim: at most 3 in total, only the test files covering that code, each under `timeout 120`, and only in a disposable copy outside the checkout, never in it. If an experiment cannot run or runs over, give the verdict the reading supports.

Project guidelines:
{relevant AGENTS.md / CLAUDE.md excerpts}

Claims:
{n}. {file}:{line} — {the claim as the reviewer wrote it, with its stated consequence}

Return, for each claim:
- verdict: traced | unverified | unconfirmed | false. Whether the claim is TRUE, meaning the code does or contains what it describes. This is not how much it matters.
    traced       you followed every link of the claim in the code and it holds
    unverified   probably true, but at least one link in the chain is unchecked
    unconfirmed  you could not confirm or refute it from the code
    false        the code does not do this, or the claim misreads it
  A true claim about structure (duplication, naming, coupling, a leaky or misleading interface, dead code) is as traced as a true claim about a crash. "No bug today", "cosmetic" and "a maintainability point" describe impact; put them in impact, never in the verdict.
- evidence: one line naming the file:line you checked. A traced verdict without one counts as unverified.
- impact: critical | should | suggestion
    critical    a verified path causes data loss, a security failure, a materially wrong operation, or makes a core workflow unusable without reasonable recovery
    should      an ordinary supported workflow demonstrably fails or repeatedly imposes substantial friction, or a concrete design defect creates meaningful maintenance cost
    suggestion  a worthwhile improvement with small practical impact, including optional polish, local simplification, and rare recoverable edge cases
- calibration: grade the consequence, realistic reachability, and recovery against project priorities; no category or missing convention sets a severity floor.
- effort: S | M | L, for the fix the claim proposes, judged from the code it would touch
    S  one file, local, no public interface or test changes needed
    M  several files, or new or changed tests
    L  changes a public or exported interface, needs a migration, or touches callers in other modules
- likelihood: routine | plausible | rare | theoretical | structural (definitions below)
- blast_radius: low | medium | high
- reachability: for rare, how you checked; for theoretical, the file:line of the guard, type or validation that excludes it.
```

Paste the likelihood and blast-radius tables from Step 4.5 under the prompt.

The scorer should NOT know which agent found the issue. It evaluates purely based on the code and the claim.

**Filter**: Only `traced` issues with a `file:line` in `evidence` enter graded findings. Put relevant
`unverified` or `unconfirmed` claims in Validation gaps with the specific check still needed;
exclude them from finding counts. Drop false claims. The scorer's `impact` sets each survivor's section in Step 5, and its `effort` orders it within that section.

## Step 4.5: Likelihood & Blast-Radius Triage

The verdict answers "is this claim true?". It does not answer "will this ever happen?" — an issue can be 95/100 real and still require a once-in-the-universe alignment of conditions. This step adds that second axis so improbable findings stop being presented as work to do.

**Same dispatch, no extra agents.** The Step 4 prompt already asks for `likelihood` and `blast_radius`. Discard the triage fields for any issue that fails the `traced` gate.

### Likelihood buckets

The scorer must state *how* it checked reachability — trace the callers with Grep/Read and name the specific upstream guard, validation, or type constraint it found.

| Bucket | Definition |
|---|---|
| `routine` | Occurs on a normal request or common input; the path is already exercised. |
| `plausible` | Needs an ordinary but specific condition that *will* occur in production eventually — load, timeout, retry-after-failure, restart, malformed-but-realistic input. |
| `rare` | Needs an unusual combination — crafted or adversarial input, a narrow race window, or an invariant elsewhere already broken. |
| `theoretical` | Provably excluded given the actual call sites and validation. **The scorer MUST cite the exact `file:line` of the guard, type, or validation that excludes it.** Without that citation it may not use this bucket — fall back to `rare`. |
| `structural` | Not an event: the finding is about the code's shape (duplication, naming, coupling, interface design, dead code). Its cost is paid on every change, so "how often does it happen" does not apply. |

The citation requirement exists to stop `theoretical` from becoming a vibes-based "probably never happens" escape hatch.

### Blast radius

| Rating | Definition |
|---|---|
| `low` | Cosmetic or local; no data or user impact. |
| `medium` | User-visible bug, recoverable. |
| `high` | Data loss, security breach, outage, financial harm, or corruption. |

### Routing rule

| Likelihood | Blast radius | Destination |
|---|---|---|
| `routine` / `plausible` / `structural` | any | Normal severity section, untagged. |
| `rare` / `theoretical` | `low` / `medium` | `Improbable / Not Worth Handling` appendix. One line, no fix guidance. |
| `rare` / `theoretical` | `high` | **Stays in its normal severity section**, tagged inline `(rare — <reachability reason, <=8 words>)`. |

That last row is load-bearing: rare-but-catastrophic is never suppressed, only flagged as low-frequency.

**Scope:** triage applies only to the itemized findings from the internal aspect agents (Agents 1–10), matching Step 4's scope. Preflight cleanup results, applied `autofix` items and external advisor prose are not discrete scoreable issues — leave them untouched.

**Do not push this upstream to Step 3c.** Aspect agents must not self-assess likelihood at emit time, for the same reason Step 3c already forbids them assigning verdicts: an agent that just found an edge case is motivated to describe it as plausible rather than "will basically never happen." Emission and likelihood-judging stay separate.

## Step 4.6: Apply Autofix Items

Under `--readonly`, apply nothing: render each passing `autofix` item in its severity section.

Apply the `autofix` items that passed the check in Step 4, using the same edit that was verified. Do this after triage and before rendering, so the report describes the code as it now is. If an edit shifts lines in a file that also has a scored finding, update that finding's line number.

These edits are part of the review, not the fix prompt: they are listed under `Applied automatically` in Step 5 and never offered in Step 6.

## Step 4.7: Merge Findings That Share a Cause

Step 4 kept every claim apart so each reached a scorer. Now that they are scored, several aspects often describe one defect: architecture calls a function a god closure, clean-code calls it too long, interface calls it untestable. Report that once.

Go through the traced findings and group those that share one underlying cause: the same code is wrong in the same way, and a single fix would resolve all of them. A finding that also raises a second, separate defect joins the group for the shared one; split its other defect out as a finding of its own first. Replace each group with a single finding that:

- states the cause once, keeping any trigger or consequence a member adds;
- cites every `file:line` its members cited;
- names every aspect that found it, e.g. `(architecture, cleancode, interface)`;
- takes the highest `impact` among them, which sets its section, and the largest `effort`;
- is routed by Step 4.5 using its most reachable member: if any member would go to a normal section, the merged finding does too.

Never merge findings that only share a file, a function, a theme or a kind of fix. Two different defects in the same function stay two findings, and so do two places with the same smell that need separate fixes. When unsure, keep them apart.

Applied `autofix` items, Validation gaps and external advisor prose are not merged.

## Step 5: Format Output

Print these sections in full in your reply. The snapshot's `findings.md` (Step 5.5) is a record for `--re`, not the report: never replace this output with a summary of it or a link to it. When a caller names a file for the report, write this same output there.

Open with one count line: the claims sent to scorers, how many were traced, and the findings left after Step 4.7 with the number of merged groups, e.g. `146 claims scored, 125 traced, 111 findings after merging 11 shared causes (0 Must Fix, 5 Should Fix, 94 Suggestions, 12 improbable)`. Every finding count you or a caller reports is this post-merge number.

Only include sections with findings from the agents that actually ran. If an aspect was not selected, omit it — do not render an empty section. Place each surviving finding in the section matching its scorer's `impact`. Within a section, list `S` findings first, then `M`, then `L`, and prefix each with its effort tag: `[S]`, `[M]` or `[L]`.

### Critical Issues (Must Fix)
[List verified consequences meeting the Must Fix threshold in SKILL.md.
 Tag any rare/theoretical + high-blast-radius issue inline: `(rare — <reason>)`]

### Improvements (Should Fix)
[List verified workflow failures, substantial friction, or meaningful maintenance costs meeting Should Fix.
 Same `(rare — <reason>)` tagging rule applies.]

### Suggestions (Nice to Have)
[List worthwhile small-impact improvements; omit unsupported stylistic preferences]

### Applied automatically
[Render only if non-empty. One line per item:
 {file}:{line} — {what changed} ({aspect that found it}; add `verified: suite` or `verified: mutation` for items that ran a check)]

### Improbable / Not Worth Handling
[Render only if non-empty. One line per item, no fix guidance:
 {file}:{line} — {one-line issue} — {bucket}: {one-line reachability reason}]

This section is terse and placed last by convention — "collapsed" means one-liners at the bottom, not a UI disclosure widget. Terminal output has no working `<details>`; don't add one.

### Validation gaps
[Material unresolved claims or checks, with the evidence missing and the narrow verification
needed. These are ungraded and are not included in finding counts or fix selections.]

### External Advisor Reviews (--multi only)

If `--multi` was used, add one subsection per advisor that responded, titled with the advisor's name as reported by `second-opinion`:

#### {advisor name}
{that advisor's review}

#### Cross-Model Agreement
{note areas where the external advisors agree/disagree with the Claude agents - highlight consensus issues (flagged by multiple models) as higher confidence}

For each issue, explain:
1. What the problem is
2. Why it matters
3. How to fix it (with code example if helpful)

## Next: back to SKILL.md Step 6

**Printing this output does not end the run.** Return to `SKILL.md` and do **Step 5.5** (snapshot the reviewed state) and **Step 6: Offer to Fix** — the mandatory AskUserQuestion prompt letting the user pick a fix scope. Do not end the turn on the formatted output alone.
