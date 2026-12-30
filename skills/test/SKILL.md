---
name: test
description: "Assess test state and run the right action (default, no args): run the suite, then find failures, coverage gaps, quality issues, and slow or redundant tests and route into fix, generate, review, or thin. Explicit modes: review (--review, check test quality), generate (--generate TARGET, create lean tests), thin (--thin [TARGET], measure and safely remove redundant tests). Scope: --staged, --unpushed, --changed, --all, or context-based. Use when unsure what the tests need, or for test quality, creation, or thinning."
argument-hint: "[ (no args = assess) | --review | --generate <target> | --thin [target]] [--staged | --unpushed | --changed | --all]"
effort: high
---

<!-- Generated from https://github.com/nielsmadan/agentic-coding — edits here are overwritten. -->

# Test

Assess, review, generate, and safely thin tests following consistent principles.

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

## Which mode runs — read first

**Bare `/test` with no mode flag → Assess, over the whole suite. Always.**

- Do **not** infer `--review`, `--generate`, or `--thin` from conversation
  context. "We just finished a feature", "just committed", or "recent changes"
  do **not** narrow a bare `/test` — assess runs the whole suite and surveys
  the full state.
- Run an explicit mode **only when the user types the flag** (`--review`,
  `--generate`, `--thin`). Don't pick one for them.
- Don't substitute "I know what's needed, so I'll just review/generate/thin."
  Run the full assess and let its plan (Fix/Generate/Review/Thin) surface what
  you'd skip.

## Modes

All modes share one lens — *compare the tests against the code and the
principles* — and differ in what they do with the result:

| Mode | Intent | Writes? | Default scope |
|------|--------|---------|---------------|
| **(no args) — assess** | Run the suite, survey failures / gaps / quality / bloat, propose & run an action plan | No → plan, then runs your picks | whole suite + code surface |
| `--review [target]` | Check test quality against the principles | No → findings | context (or `<target>`) |
| `--generate <target>` | Create lean tests for behavior that lacks them | Yes — new/extended test files | the target |
| `--thin [target]` | Measure timings, find slow/duplicate/overlapping tests, and prove which can go safely | No → report, then removes only approved & proven groups | whole suite (or `<target>`) |

**Assess is the default** — it's what a bare `/test` runs (see "Which mode runs"
above). It runs the suite, classifies what's required, and routes into the modes
below. The explicit modes are opt-in via their flag.

## Usage

```
/test                              # Assess test state (run suite, find failures/gaps/issues/bloat), propose a plan, run your picks (default)
/test --staged                     # Assess, scoped to what staged changes touch
/test --review                     # Explicit review mode (quality only)
/test --review --staged            # Review staged test files
/test --review --unpushed          # Review test files changed across all unpushed commits
/test --review --changed           # Review unstaged test files
/test --review --all               # Review all tests (parallel agents)
/test --generate <target>          # Generate tests for file/module/feature
/test --generate --staged          # Generate tests for staged code changes
/test --generate --unpushed        # Generate tests for code changed across unpushed commits
/test --generate --changed         # Generate tests for unstaged code changes
/test --thin                       # Measure suite, find slow/redundant candidates, prove safe removals
/test --thin <target>              # Thin a specific test file, directory, or module
/test --thin --staged              # Thin test files touched by staged changes
/test --thin --unpushed            # Thin test files changed across unpushed commits
/test --thin --changed             # Thin unstaged test files
/test --thin --all                 # Thin the entire suite
```

## Testing Principles

Assess, review, generate, and thin modes all follow these principles. Review checks conformance; generate applies them; thin uses them to spot bloat and cross-level overlap.

The numerical guides below (about 90% unit coverage on new/changed logic, about 15 cases in a parameterized test, and about one success and one failure per entry point for integration tests) are **optional judgment aids only**. Do not enforce hard limits on suite duration or test count, and never fail a check or review solely on those numbers.

### 1. Test at the Lowest Level That Exposes the Behavior

Test each behavior at the lowest level that can catch the bug. If a unit test already covers a case, a higher-level test for that same case can go.

### 2. Keep Unit Tests Small and Fast

Unit tests start no external programs (no subprocesses) and use no network, no disk, and no waiting or sleeping. Separate logic from I/O so unit tests need no mocks.

### 3. Cover Our Own Logic, Not Dependencies

- Test the behavior that matters rather than writing a test for every public function, method, or exported component by rote.
- Put full coverage only in unit tests, and only of our own logic. Do not chase 100%; as a judgment guide, about 90% on new and changed logic is enough.
- Keep integration tests few: they show that the parts work together. As a judgment guide, one success and one failure per command or entry point is enough; put all other cases in unit tests.
- Do not test dependencies — not the language, the framework, Git, SQLite, or third-party libraries. Test our own decisions at integration boundaries and rely on each dependency's own tests.

### 4. Test Behavior, Not Implementation

Assert observable outputs and side effects — not internal state, private methods, or which internal functions were called when the observable result can be checked.

### 5. Mock Only External Boundaries

Separate logic from I/O so unit tests need no mocks. When a test must cross an external boundary (third-party services, network, I/O), mock only that boundary and keep internal modules real.

### 6. Meaningful Assertions

Every test must have at least one assertion that can fail; a test with no assertions proves nothing. Assert what the code does, not what it does not do — a negative assertion earns its place only when the absence itself is the behavior under test and names a specific thing that would otherwise have happened.

### 7. No Brittle Timing

Never use `setTimeout`/`sleep` to wait for async work; wait for the actual condition instead.

### 8. Independent Tests

Each test must set up its own state and not rely on execution order or shared mutable state.

### 9. Test Only Edge Cases the Code Treats Differently

Do not apply a fixed checklist of edge cases to every function. Test only the boundary values, empty/null inputs, error paths, or special characters that the code actually branches on or treats differently.

### 10. Combine Duplicates Within Clear Bounds

One test checks one behavior.

- Add a case to an existing parameterized or table-driven test **only** when the called function or command, the setup, and the assertion are the same and only input and expected value differ.
- Write a **separate test** as soon as a case needs different setup, another assertion, or an `if`/`switch` in the test body.
- Every case in a parameterized test must have its own name and be reported on its own.
- If a test's name needs "and", split it.
- Above about 15 cases (judgment guide), check whether several cases exercise the same code path.

### 11. Avoid Low-Signal Patterns

- **Named constants over magic values:** Use named constants for test inputs and expected values so intent is clear, and never compute the expected value with the code under test.
- **No constant-restating tests:** A test that only asserts a constant, config value, or enum member equals its literal (`expect(MAX_RETRIES).toBe(3)`) duplicates the source and catches no bug. Generate never writes one; review flags each for removal or replacement with a test of the behavior the value drives.
- **No Cartesian option matrices:** Do not test every combination of options — test only combinations that affect each other.
- **No repeated whole-output comparisons:** Do not compare entire rendered outputs (full snapshots, full blobs, full stdout) across many tests — one test is enough, and the rest check only their own part.

### 12. Measure First

Before optimizing or removing tests, measure run times with the project's own runner and look at the slowest tests first.

For BAD/GOOD code examples of these principles, see `references/principles-examples.md`.

---

## Gotchas
- `--staged`, `--unpushed`, and `--changed` review and thin filter by filename pattern (`*test*`, `*spec*`). A test file in `__tests__/payment.ts` (no "test" in the filename) is missed by the glob.
- Red-Green Verification (run → green, revert → red, re-apply → green) applies to new feature tests as well as bug fixes to confirm the test actually validates the implementation.
- A mutation or revert that silently fails to apply looks identical to a passing test. Always grep or diff the mutated construct to confirm the edit landed before drawing any conclusion.

## Assess Mode (default)

The no-args entry point. Use it when you don't know what the tests need: it
establishes the current state of the suite, classifies what's required, hands
you a prioritized action plan, then runs the parts you choose. It never
generates, rewrites, or removes tests without your go-ahead — the plan comes first.

### Workflow

1. **Establish the suite state.**
   - Detect the framework and test command (`package.json` scripts,
     `pyproject.toml`/`pytest`, `python3 -m unittest`, `go test`, `flutter test`,
     `Makefile`). Show the command before running it.
   - **Run the suite** — or the scoped subset (see Scope) — using the runner's
     timing flag when available (see `references/framework-mapping.md`) so the
     slowest tests are visible right away. Capture pass/fail counts, total
     duration, slowest tests, and each failure. If it's long-running, run it in
     the background. If running isn't feasible or safe (missing deps,
     integration tests that hit real services), say so and fall back to static
     analysis only.
   - If a coverage script exists, run it (or read the latest report) for the
     in-scope files. Focus coverage checks on unit tests of our own logic.
   - Map the code surface → existing tests to find untested behavior that
     matters, and note obvious bloat (slow unit tests starting subprocesses,
     duplicate tests, or cross-level overlap).

2. **Classify into action lanes (priority order):**
   - **Failing tests → Fix (top priority).** A red suite outranks everything;
     don't generate, review, or thin on top of a broken suite. List each failure
     as `file:test` with the error. Escalate persistent failures instead of
     looping on the same fix.
   - **Coverage / untested behavior → Generate.** Behavior that matters with no
     tests; missing error paths and edge cases the code treats differently.
   - **Quality issues → Review.** Existing tests that violate the principles
     (wrong level, subprocess/I/O in unit tests, testing dependencies,
     over-mocking internals, no meaningful assertions, brittle timing,
     order-dependence, implementation-coupling, low-signal patterns).
   - **Slow or redundant tests → Thin.** Slowest tests, tests spawning
     processes unnecessarily, likely duplicates, and checks repeated on two
     levels that warrant a `--thin` pass.

3. **Report state + action plan.** One categorized, sequentially-numbered list:
   ```markdown
   ## Test Assessment: {scope}
   State: {suite green/red — X passed, Y failed, T s total} · coverage {Z}% · slowest: {file:test (D s)}

   ### Fix (failing — do first)
   1. {file}:{test} — {error}

   ### Generate (missing behavior)
   2. {code_file}:{fn} — no tests / missing {branch or edge case the code handles}

   ### Review (quality)
   3. {test_file} — {smell}

   ### Thin (slow / redundant candidates)
   4. {test_file}:{test} — {duration or overlap / duplication signal}

   ### Healthy
   - {what's already solid — so the user knows it was checked}
   ```
   Always emit *this* assess report (titled **Test Assessment**) with **every
   lane present even when empty** (write "none — …" with the reason). Don't let
   a passing suite collapse assess into a plain quality review and skip the
   **Generate** or **Thin** lanes. Number actionable findings sequentially across
   tiers so the user can select by number.

4. **Offer to execute.** Ask which to run (numbers, `all`, or `none`;
   multi-select where supported). **Generate**, **Review**, and **Thin** run
   the matching mode's logic from this skill; **Fix** drives the failing tests
   back to green. `none` → stop. Nothing is generated, rewritten, or removed
   without a selection.

### Scope

Defaults to the whole suite + code surface. To bias toward recent work, add
`--staged` / `--unpushed` / `--changed` (assess only what those changes touch —
run just those tests, check coverage/gaps/bloat there) or a `<target>` (assess
one feature/area).

---

## Review Mode (`--review`)

Checks tests against the principles above. (Assess routes here for the quality
lane; run it explicitly to review without running the suite first.)

### Scope

| Flag | Scope | Method |
|------|-------|--------|
| (none) | Context-related tests | Find tests for recently discussed code |
| `--staged` | Staged test files | `git diff --cached --name-only -- '*test*' '*spec*'` |
| `--unpushed` | Test files changed across unpushed commits | `git diff --name-only '@{u}...HEAD' -- '*test*' '*spec*'` |
| `--changed` | Unstaged test files | `git diff --name-only -- '*test*' '*spec*'` |
| `--all` | All test files | Glob `**/*test*.{ts,js,py,dart}` etc. |

`--unpushed` compares the current branch's upstream merge base to `HEAD`. Verify the upstream and merge base with `git rev-parse --verify '@{u}'` and `git merge-base '@{u}' HEAD`, then use `git diff '@{u}...HEAD'` or `git diff --name-only '@{u}...HEAD'` for paths. If any command fails or the diff is empty, report the reason and stop that scope. Follow the calling workflow's default-scope fallback if one applies. Otherwise ask for another scope when prompting is allowed.

### Workflow

1. **Get file list** based on scope
2. **Review** (directly if ≤5 files, parallel workers if more). Workers return
   findings without editing files. Disable delegation tools where supported;
   any coordinating role needs explicit subtasks, a descendant limit, and a
   stopping condition.
   Review never edits the checkout, not even to mutation-test and restore:
   other reviewers may be reading the same files. Run mutation probes in a
   disposable copy (`git worktree add --detach <scratch dir> HEAD`, then apply
   `git diff HEAD --binary` there) and remove it afterwards. Always confirm
   that any mutation actually landed (e.g., grep for the mutated construct)
   before interpreting the test result.
3. **Report findings** by priority. Treat numerical guides (~90% coverage, ~15
   parameterized cases, one success/one failure per entry point) as judgment
   aids — flag concrete duplication, wrong-level tests, or slowness, not raw
   counts alone.

### Checklist

For the review checklist, see `references/generate-templates.md`.

### Coverage Check

If a coverage script exists, run it to identify gaps in unit coverage of our own logic:

```bash
# Check for coverage scripts
grep -E "coverage|test:cov" package.json 2>/dev/null
cat pyproject.toml 2>/dev/null | grep -A5 "pytest"
```

**Common coverage commands:**
- `npm run test:coverage` or `npm run coverage`
- `pytest --cov`
- `go test -cover`
- `flutter test --coverage`

Report uncovered lines/branches for behavior that matters in scope. Do not treat 100% as a requirement.

### Output Format

```markdown
## Test Review: {scope}

### Critical Issues (Must Fix)
- {file}:{test} - {verified consequence}

### Improvements (Should Fix)
- {file}:{test} - {verified consequence}

### Suggestions (Nice to Have)
- {file}:{test} - {small practical benefit}

### Supporting coverage evidence
- {code_file}:{function} - missing test for {behavior that matters}
- {code_file}:{function} - missing test for error case
- {code_file}:{function} - missing test for edge case handled in code: {scenario}

### Coverage Report
(if coverage script available)
- Overall: {X}% statements, {Y}% branches
- Uncovered behavior in scope:
  - {file}:{lines} - {description}

### Supporting pattern evidence (--staged)
- {test_file} - setup pattern differs from existing tests
- {test_file} - mocking approach inconsistent with {example_file}

### Supporting test-design evidence
- {file}:{test} - {smell}

```

---

## Generate Mode (`--generate`)

Create lean, fast tests for code following the principles above.

### Red-Green Verification

When generating tests for a bug fix (and when verifying new feature tests):

1. Run the new test with the fix/implementation applied — confirm PASS (green)
2. Temporarily revert the fix or introduce the bug in a disposable copy (confirming the edit landed via grep/diff)
3. Run the test again — confirm FAIL (red)
4. Remove the disposable copy (or restore the fix/implementation)
5. Run the test — confirm PASS again (green)

Only claim the test is valid if it fails without the fix and passes with it. This prevents tests that pass for unrelated reasons.

### Scope

| Flag | Scope | Method |
|------|-------|--------|
| `<target>` | Specific file/function/module | Read the code, generate tests |
| `--staged` | Staged code changes | Generate tests for what changed |
| `--unpushed` | Unpushed code changes | Generate tests for what changed across unpushed commits |
| `--changed` | Unstaged code changes | Generate tests for what changed |

### Workflow

1. **Detect framework** — Jest, Vitest, pytest, unittest, Go testing, Flutter, etc. from the project.
2. **Analyze existing test patterns** — read 2-3 existing test files to learn:
   - File naming and location conventions
   - Suite/test structure and nesting style
   - Setup/teardown patterns (beforeEach, fixtures, factories)
   - Mocking approach (jest.mock, manual mocks, DI)
   - Assertion style and common matchers
   - Parameterization style (`test.each`, `pytest.mark.parametrize`, generated `unittest` case methods, `t.Run` — see `references/framework-mapping.md`)
   - Test data patterns (inline, fixtures, builders)
3. **Read the code** — identify the behaviors that matter, the branches/edge cases the code treats differently, and the lowest test level that can expose each behavior. Where logic is tangled with I/O, note if separating it avoids mocks and subprocesses.
4. **Check existing tests** — avoid duplicates and cross-level overlap. Extend an existing parameterized test only when the called function/command, setup, and assertion are identical and each case is named and reported on its own; otherwise write a separate test.
5. **Generate tests** following both the principles AND project patterns:
   - Put logic cases in small, fast unit tests (no subprocesses, network, disk, or waiting).
   - Keep integration tests to wiring at boundaries (about one success and one failure per command/entry point as a guide).
   - Do not test dependencies, restate constants, or compare whole outputs across many tests.

For framework detection rules and cross-framework terminology, see `references/framework-mapping.md`.

### Test File Placement

Follow project conventions:
- `__tests__/` directory (common in JS/TS)
- `*.test.ts` or `*.spec.ts` alongside source
- `test/` directory at project root
- `*_test.py` alongside source or in `tests/`

### What to Generate

For generate templates (function, component, service, staged changes), see `references/generate-templates.md`.

### Output

Generate test files directly, matching project patterns:
- Place in location matching existing test file structure
- Use same describe/it nesting style as other tests
- Match setup/teardown patterns (beforeEach, fixtures, etc.)
- Separate logic from I/O where possible; match existing boundary-mocking conventions when needed
- Match assertion style and matchers
- Use consistent test data patterns (inline, fixtures, builders)
- Give every parameterized case its own descriptive name

**Before generating, show the patterns found:**
```markdown
## Detected Test Patterns

**Location:** `__tests__/` alongside source
**Structure:** `describe` per class/module, `it` per behavior
**Setup:** `beforeEach` with factory functions
**Mocking:** DI for logic, boundary mocks for external APIs
**Assertions:** jest matchers, testing-library queries
**Parameterization:** `test.each` with named cases

Generating tests following these patterns...
```

---

## Thin Mode (`--thin`)

Find slow, duplicate, and cross-level overlapping tests, prove which ones can be removed safely without losing defect detection, and prepare removals only after approval.

### Scope

| Flag | Scope | Method |
|------|-------|--------|
| (none) / `--all` | Entire test suite | Measure and inspect all test files |
| `<target>` | Specific test file, directory, or module | Measure and inspect tests in `<target>` |
| `--staged` | Staged test files | `git diff --cached --name-only -- '*test*' '*spec*'` |
| `--unpushed` | Test files changed across unpushed commits | `git diff --name-only '@{u}...HEAD' -- '*test*' '*spec*'` |
| `--changed` | Unstaged test files | `git diff --name-only -- '*test*' '*spec*'` |

### Workflow

1. **Verify safe-run & green baseline, measure first, and report candidates.**
   - Check that running the scoped suite is feasible and safe (no unintended writes to real services or missing required deps). If running isn't feasible or safe, say so and stop after static candidate listing without proposing removals.
   - Run the scoped suite using the project's own test runner with its timing output (see `references/framework-mapping.md`, e.g. `pytest --durations=20`, `python3 -m unittest --durations=20`, `go test -v`). Record the exact command, scope, total test count, total runtime, and baseline coverage using the project's coverage command (or record honestly that no coverage command is configured).
   - **Require a green baseline:** if any test in the scoped suite fails, stop and fix the failures first — never thin on top of a broken suite.
   - Inspect the measured results and test source to list **candidates** in four buckets:
     - **Slowest tests** (ranked by measured duration),
     - **Process starts & heavy I/O** (tests spawning subprocesses/binaries or touching network/disk/sleep, especially in unit suites),
     - **Likely duplicates** (multiple tests exercising the same code path or repeating whole-output assertions),
     - **Cross-level overlap** (higher-level/integration tests checking cases already covered by unit tests).
   - **Never infer redundancy from a passing history.** A test that has never failed may be guarding a critical invariant; passing history is never evidence that a test can be removed.
   - Clearly distinguish **candidates** from **confirmed removals** — at this stage, nothing is a confirmed removal.

2. **Check provenance and prove full redundancy with intentional defects in a disposable copy.**
   - **Check provenance first:** inspect git history (`git log -L` / `git log -S`), commit messages, and issue references for each candidate — including the original fix when available — to identify regression tests and the full set of behaviors the candidate was written to protect.
   - **Map every protected behavior:** a test may be removed **only** if every behavior it protects is mapped to a retained test and a matching demonstrated fault. A single shared failure does not prove redundancy across all behaviors a test protects, nor does it make a regression test eligible for deletion.
   - Create a disposable copy so the active checkout stays untouched while probing (e.g., `git worktree add --detach <scratch dir> HEAD` and apply `git diff HEAD --binary` if there are uncommitted changes, or copy to a temporary directory). Remove the disposable copy when done.
   - For each candidate group and each protected behavior:
     1. Identify the specific behavior or defect the candidate guards.
     2. Introduce an intentional defect in the code under test in the disposable copy.
     3. **Confirm the mutation landed** (grep or `git diff` on the mutated construct — a silent no-op looks identical to a passing test).
     4. Run the candidate test(s) to confirm they **fail** on that defect.
     5. Run the retained test(s) to confirm they **also fail** on that exact defect.
     6. Restore the mutated code before testing the next defect.
   - If the retained tests pass on any defect, if the candidate catches a distinct bug, or if any protected behavior or regression provenance is in doubt, **keep the test**.

3. **Preserve regression coverage.**
   - Tests written for a fixed bug (found via provenance or test comments/names) stay, or move to a lower level only after verifying in the disposable copy that the lower-level test catches the exact same bug.

4. **Report candidates vs. confirmed removals and ask for approval.**
   - Do not delete or edit tests in the working tree until the user approves the proposed removals.
   - Use the output format below so every proposed removal shows the candidate's provenance, every protected behavior mapped to a retained test, confirmation that each mutation landed, the failing candidate, and the retained test that caught it.

5. **Land removals in a separate PR with before/after metrics.**
   - Keep test removals in their own pull request, separate from feature or refactor changes.
   - Re-run the suite and coverage command using the **exact same scope and commands** as the baseline, and include before-and-after **test count**, **run time**, and **coverage** in the PR description (reporting unavailable data, such as a missing coverage tool, honestly).

### Output Format

```markdown
## Test Thinning Report: {scope}

**Command:** `{runner command with timing flag}`
**Baseline:** {N} tests · {T}s runtime · coverage {Z}% (or "no coverage command configured")

### Slowest Tests
- {file}:{test} — {D}s ({reason, e.g. spawns subprocess})

### Candidate Signals
- **Process starts / heavy I/O:** {file}:{test} — {what it starts or touches}
- **Likely duplicates:** {group} — {why they appear to overlap}
- **Cross-level overlap:** {higher-level test} vs. {unit test}

### Confirmed Removals (proven redundant across all protected behaviors)
1. Remove `{file}:{test}` (keep `{retained_file}:{retained_test}`)
   - **Provenance:** `{commit / issue or "feature test, no regression link"}`
   - **Protected behavior -> defect introduced:** `{behavior}` -> `{file}:{line}` — {change} (verified landed)
   - **Candidate result:** FAILED ({short error})
   - **Retained result:** FAILED ({short error})

### Candidates Kept (unique coverage, regression test, or insufficient evidence)
- `{file}:{test}` — {why kept, including provenance / observed overlap / unmapped behavior}

### Next Step
Approve removals (by number, `all`, or `none`) to apply them in a separate PR with before/after counts, runtime, and coverage.
```

---

## Examples

**Not sure what the tests need — just triage them:**
> /test

Detects the framework, runs the suite with timings, and checks coverage, then reports a
numbered plan: failing tests to fix first, missing behavior to generate tests for,
existing tests with quality smells to review, and slow or redundant candidates to thin —
plus what's already solid. Asks which to run and executes your picks.

**Generate tests for a payment function:**
> /test --generate lib/services/payment.ts

Detects the project's test framework and patterns, then generates lean unit tests covering the happy path, error handling (declined card, network failure), and edge cases the code treats differently (zero amount, currency mismatch), plus about one success and one failure at the integration boundary.

**Review staged tests catches over-mocking and wrong-level tests:**
> /test --review --staged

Reviews staged test files against the testing principles. Flags tests that mock internal modules instead of separating logic from I/O, tests duplicating unit cases at the integration level, and tests with no meaningful assertions.

**Thin a slow test module safely:**
> /test --thin tests/test_parser.py

Runs the module with the runner's timing flag, lists the slowest tests, process starts, likely duplicates, and cross-level overlaps, then tests candidate removals against intentional defects in a disposable copy (confirming each mutation landed). Reports confirmed removals separately from kept candidates and waits for approval before editing.

## Troubleshooting

### Generated tests fail immediately on first run
**Solution:** Verify the correct test framework was detected by checking the "Detected Test Patterns" output. If imports or setup are wrong, point `--generate` at an existing passing test file so the generator can match its patterns exactly.

### Cannot detect the project's test framework
**Solution:** Ensure a framework config file exists (`jest.config.*`, `vitest.config.*`, `pytest.ini`, or `pyproject.toml` with pytest section). If the project uses a non-standard setup, run `test --generate <target>` and specify the framework in your prompt.

### Assess wants to run a slow suite, or one that hits real services
**Cause:** Assess runs the suite to establish state. **Solution:** Scope it
(`/test --staged` or a `<target>`) to run only the relevant tests, let it run in
the background, or — if running isn't safe — tell it to skip the run and do a
static gap/quality assessment instead.

### Assess proposes generating or thinning tests while the suite is red
**Cause:** Misread priority. **Solution:** The plan orders **Fix** before
**Generate**, **Review**, and **Thin** for a reason — don't add or remove tests
on top of a broken suite. Fix the failures first, then re-assess.

### Runner does not support a timing flag
**Cause:** Some test runners lack a built-in `--durations` flag. **Solution:**
Use the runner's verbose or JSON/per-test timing output when available (see
`references/framework-mapping.md`), or time individual test files/groups to
locate the slowest areas first. State the measurement limit in the report.

## Notes

- Default (no args) is assess mode: run the suite, survey failures/gaps/quality/bloat,
  propose a plan, and run the user's picks. It's the entry point when you don't
  yet know what the tests need.
- All modes share the same principles — review checks, generate applies, thin
  measures and proves safe removals, and assess triages and routes.
- Reach for an explicit mode when you already know the action: `--review` for a
  quality pass; `--generate <target>` for new tests; `--thin [target]` for
  safely removing slow or redundant tests; assess when unsure.
- Use `--staged` before commits to catch issues or generate missing tests.
- Use `--all` periodically for comprehensive review or thinning.
- Sub-agents parallelize large reviews/generations.
- Separate logic from I/O so unit tests need no mocks, and keep integration tests few at the boundaries.
- The numerical guides (~90% unit coverage on new/changed logic, ~15 cases per parameterized test, one success and one failure per entry point) are judgment aids only — never hard limits on duration or test counts.
