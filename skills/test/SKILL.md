---
name: test
description: "Assess test state and run the right action (default, no args): run the suite, then find failures, coverage gaps, quality issues, and slow, redundant, or valueless tests and route into fix, generate, review, or thin. Explicit modes: review (--review, check test quality), generate (--generate TARGET, create lean tests), thin (--thin [TARGET], rework an area into small unit tests plus a few boundary tests, and safely remove valueless or redundant tests). Scope: --staged, --unpushed, --changed, --all, or context-based. Use when unsure what the tests need, or for test quality, creation, or thinning."
argument-hint: "[ (no args = assess) | --review | --generate <target> | --thin [target]] [--staged | --unpushed | --changed | --all]"
effort: high
---

<!-- Generated from https://github.com/nielsmadan/agentic-coding — edits here are overwritten. -->

# Test

Assess, review, generate, and thin tests following consistent principles.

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
| `--thin [target]` | Cut upkeep and run time, one area at a time: move logic checks into small unit tests, keep a few boundary tests, shorten waits, and remove what is valueless or proven redundant | No → report, then makes only the approved changes | whole suite (or `<target>`) |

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
/test --thin                       # Measure suite, pick one area, propose what to move down, speed up, repair, or remove
/test --thin <target>              # Thin a specific test file, directory, or module
/test --thin --staged              # Thin test files touched by staged changes
/test --thin --unpushed            # Thin test files changed across unpushed commits
/test --thin --changed             # Thin unstaged test files
/test --thin --all                 # Thin the entire suite
```

## Testing Principles

Assess, review, generate, and thin modes all follow these principles. Review checks conformance; generate applies them; thin uses them to decide what to move to a lower level, keep, or remove.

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
- **No constant-restating tests:** A test that only asserts a constant, config value, or enum member equals its literal (`expect(MAX_RETRIES).toBe(3)`) duplicates the source and catches no bug. Generate never writes one; review flags each for removal or replacement with a test of the behavior the value drives. The exception is a literal that is itself a contract, such as a stored format or documented help text, when no other test checks it.
- **No Cartesian option matrices:** Do not test every combination of options — test only combinations that affect each other.
- **No repeated whole-output comparisons:** Do not compare entire rendered outputs (full snapshots, full blobs, full stdout) across many tests — one test is enough, and the rest check only their own part.

### 12. Measure First

Before optimizing or removing tests, measure run times with the project's own runner. Start with the slowest tests when the aim is speed; a fast test still costs upkeep, so judge its value too.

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
     duplicate tests, cross-level overlap, or tests without a useful assertion).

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
   - **Valueless, redundant, or slow tests → Thin.** Tests that protect none of
     our behavior (even fast ones), likely duplicates, checks repeated on two
     levels, logic tested through processes or I/O, unnecessary waits or process
     starts, and the slowest tests.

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

   ### Thin (valueless / redundant / slow candidates)
   4. {test_file}:{test} — {no useful assertion, overlap, level too high, wait, or duration}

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

Rework an area so that small unit tests cover its logic and a few tests above show that the parts work together. The suite gets easier to maintain and, where possible, faster. Every test has to be read, updated, and checked, so one that protects nothing we care about can go even when that saves no time. A test that protects behavior goes only when other tests demonstrably protect the same behavior.

### Scope

| Flag | Scope | Method |
|------|-------|--------|
| (none) / `--all` | Entire test suite | Measure all test files, then work through them area by area |
| `<target>` | Specific test file, directory, or module | Measure and inspect tests in `<target>` |
| `--staged` | Staged test files | `git diff --cached --name-only -- '*test*' '*spec*'` |
| `--unpushed` | Test files changed across unpushed commits | `git diff --name-only '@{u}...HEAD' -- '*test*' '*spec*'` |
| `--changed` | Unstaged test files | `git diff --name-only -- '*test*' '*spec*'` |

Work on **one coherent area at a time**: a module, command, or feature with the tests that exercise it. In a wider scope, start with the area that costs the most time or upkeep, report it, and list the areas that remain.

### Who Does What

Give each part to the least capable model that does it well, on whichever provider is available:

| Tier | Work |
|------|------|
| **low** | List the tests with their level, collect timings, find copied constants and tests of dependencies |
| **mid** | Separate logic from I/O, write the unit tests, run the fault probes |
| **high** | Decide what to keep, move, repair, or remove; check critical behavior; look for lost coverage |

Use the harness's own model for each tier. Give a worker one bounded part, the files it may change, and what to return; it does not delegate further. When no sub-agents are available, do the parts yourself in the same order, except the independent reading in step 4: without a reader or reviewer, candidates stay under Awaiting Proof. Only **high** decides whether a test is kept, moved, repaired, or removed; **low** hands it facts and candidates, **mid** hands it reworked code, tests, and probe results. Record the model that did each part, and its token usage where the harness reports it, so that runs can be compared.

### Workflow

1. **Measure a green baseline and list the tests** (low).
   - Check that running the scoped suite is feasible and safe (no unintended writes to real services or missing required deps). If not, say so and stop after a static candidate list without proposing changes.
   - Run the scoped suite with the project's own runner and its timing output (see `references/framework-mapping.md`). Record the exact command, scope, test count, runtime, and coverage from the project's coverage command (or that none is configured). Repeat the run when you will compare times; a difference smaller than the spread between runs is not a saving.
   - **Require a green baseline:** if any test in scope fails, stop and fix it first.
   - Read the tests, fast ones included. Give each its level (unit, integration, end-to-end) and the behavior it checks, and list **candidates**:
     - **Logic tested above its level:** a decision checked through a process, disk, network, or rendered screen,
     - **No apparent value:** restates a constant, tests only a dependency or the language, asserts internal calls although the result could be checked, or has no assertion that a fault in our code could fail,
     - **Likely duplicates** and **cross-level overlap** with lower-level tests,
     - **Assertions that may pass for the wrong reason,** for example because the fixture, a path, or a test name already contains the text they look for,
     - **Slowest tests, process starts, and heavy I/O.**
   - When run time is the aim, look at **waits first** (sleeps, polling intervals, timeouts that always run out), then at **oversized fixtures**. Fixing either keeps the test and often saves more time than removals do. Count upkeep saved separately from time saved.
   - Where the tools support it, coverage per test points to tests that run the same lines. That finds candidates; it never proves a duplicate.

2. **Decide what happens to each behavior** (high).
   - List the behaviors of the area that have to be tested, from the code and its contract rather than from the existing tests. For each, name the lowest level that can expose a fault in it.
   - **Move down:** logic goes into unit tests. Where it is tangled with I/O, plan a function that takes its inputs and returns its decision, and leave the I/O in a thin caller. Do not replace internal modules with mocks to get there; stand-ins are for external boundaries.
   - **Keep above:** a few tests of the real wiring, about one success and one failure per entry point as a guide, and whatever only the real boundary can show.
   - Take a small batch. For a test that protects behavior, keep it if the proof would cost more than the upkeep and time it saves; never shorten the proof. There is no minimum time saving for a removal, and no target for suite duration or test count.
   - Check the provenance of each test that may go or move: `git log -L` / `git log -S`, commit messages, issues, and test names or comments. If it is unclear, for example because history was squashed, record that and keep the test if it may guard a fixed bug. Then choose its route:
     - **No value:** go through the test assertion by assertion and say why losing each one loses no meaningful behavior of this project. That reasoning is the evidence; no retained test or fault is needed. If any assertion matters or is in doubt, use the next route or keep the test. A test that mixes empty assertions with a meaningful one is not without value.
     - **Protects behavior:** prove in step 4 that every meaningful assertion survives elsewhere.
     - **Fixed bug (overrides No value):** keep the test, or move it to a lower level once step 4 shows the new test catches the same bug.
     - **Broken assertion:** an assertion that cannot catch the fault it is meant for gets repaired, not removed. Show the fault it misses, and the check that will prove the repair: green on correct code, red on that fault.
   - A literal or table check has value when it is the only check of a meaningful contract, such as help text users rely on or a stored format. Use the **Protects behavior** route if another test covers that contract. Likewise, a test of a guarantee keeps its value when the current implementation happens to satisfy it, such as order independence while the data sits in an ordered map.
   - **When in doubt, keep it.** Passing history and equal coverage percentages are context, never proof.

3. **Rework in a disposable copy** (mid).
   - Work in an isolated copy (e.g. `git worktree add --detach <scratch dir> HEAD`, plus uncommitted changes) and remove it once the approved changes have landed or been declined. Confirm the tests load the code **from that copy**, e.g. by printing the module's `__file__` in Python: an editable install or stale build can silently test the original.
   - Separate logic from I/O without changing behavior: the existing tests must stay green before any of them goes.
   - Write the unit tests as Generate mode does. For **every new test and every new parameter row**, name the realistic fault in our code that it catches and none of the tests that will remain does. If there is none, leave it out. The tests it replaces do not count here, but keep them in the copy until step 4 has compared both.
   - Behavior that no test covers today is a gap, not part of this rework: list it in the report for Generate mode. If a test was meant to cover it, use the **Broken assertion** route instead.
   - When tests share setup, keep each behavior separately runnable, so that one failure does not hide another.
   - Shorten waits and shrink fixtures as step 4 describes.

4. **Prove that protected behavior survives, in the copy** (mid runs the probes; high judges them).
   - List each meaningful assertion of each candidate, separately for every parameter value, with the path, key, view, or state it exercises **and when it looks**. A value read after the first write and the same value read after the second are two behaviors.
   - **Ask one independent reader** (high; a sub-agent, or the project's normal reviewer when none is available) about every proposed removal and move, in both routes. It first gets the implementation, its contract or regression history, and the tests, **without your reasons**, and names the realistic faults only the candidate would catch. Only then show it your reasons. Test the faults it names. If it finds a meaningful assertion in a candidate on the **No value** route, move that candidate to the **Protects behavior** route or keep it. Until that is done, report the candidate as awaiting proof, not as a proposed removal or move.
   - For each assertion of a test that protects behavior:
     1. Run candidate and retained tests without a fault; all must pass.
     2. Introduce a realistic, local fault **where and when the candidate looks**: that branch, key, view, or state, at that point in the sequence. An example is dispatching to a neighboring action. A fault in shared code fails many tests and does not show that the retained test covers this case.
     3. Confirm that the fault landed (`git diff` or grep) and that the code still builds.
     4. Run them all. The candidate and at least one retained test must fail **at the assertion about this behavior**. A failure in import, startup, or setup proves nothing, unless that startup behavior is what the test checks. Where a test expects an error, it also counts when the call under test returns normally or raises a different error **because of the changed behavior**; an accidental crash from the edit itself, such as an undefined name, does not.
     5. Record the fault, the retained assertion that caught it, and the failure it printed. Restore the code.
   - Several retained tests may carry the proof together, a different one for each fault. Each fault gets its own entry.
   - If the retained tests pass on a realistic fault the candidate catches, keep the candidate or add the missing check to a retained test and prove it again.
   - A replacement or extended test may be written in the copy before approval; it needs the same proof. An **extended** test must also still catch the faults it caught before.
   - For a **smaller fixture** or a **shorter wait**, run the test at the old and the new size or duration: both must pass. Then, for each assertion the change can affect, introduce a realistic fault, confirm that it landed, and show that the test fails at that assertion at both. For a shorter wait, choose a fault that shows over time, such as a lock that gives up too early.
   - A smaller fixture must still cross the boundaries that matter, such as a batch size. Check that exact counts and tolerances still expose the original faults: a loose limit can hide one extra call per batch once there are only two batches.
   - To find out whether a test reads a result too early, delay the output it reads by less than the test's own timeout, for example the drawing of a screen: a test that then fails, or passes on old content, waits for the wrong thing.
   - Note behavior that only a snapshot or golden file would still cover.

5. **Report and ask for approval** (high). Do not change code or tests in the working tree until the user approves. Keep the report short, using the format below.

6. **Land the approved changes** (mid applies and re-runs them; high reviews).
   - **Pure removals** go in a separate PR, apart from feature, rework, and wait fixes.
   - **Everything else** (reworks, moves, repairs, wait and fixture changes) goes through the project's normal code review, and through its behavior checks when program code changes. A rework carries its new unit tests and the removal of the tests they replace.
   - Ask the final review of every change: **which behavior is no longer checked?** The reviewer looks beyond the recorded faults.
   - Re-run the baseline's exact commands and scope, then the project's ordinary full check. Give before-and-after test count per level, test lines or fixtures removed, run time, and coverage, naming anything unavailable.

### Output Format

Leave out sections that have no entries.

```markdown
## Test Thinning Report: {scope}

**Command:** `{runner command with timing flag}`
**Baseline:** {N} tests ({u} unit / {i} integration / {e} end-to-end) · {T}s runtime ({runs, spread}) · coverage {Z}% (or "no coverage command configured")
**Slowest:** {file}:{test} — {D}s ({what it spends the time on})
**Proposed saving:** {n} tests · {l} test lines · {fixtures/helpers} · {time, or "no measurable time"}
**Models:** {tier}: {model} — {part} · {tokens, or "usage not reported"}

### Waits and Fixtures (tests stay)
1. `{file}:{test}` — {wait or fixture size, before -> after} · {D}s -> {d}s
   - {boundary, count, or time that still matters} -> both pass without a fault -> fault: {change} -> failed at `{assertion}` before and after

### Move to Unit Tests
2. `{code_file}:{function}` — {logic separated from which I/O}
   - new `{unit_file}:{test}[{case}]` — catches {fault no remaining test catches}
   - replaces `{file}:{test}` — {one proof line per assertion and fault, as below}
   - stays above: `{file}:{test}` — {wiring it shows}

### Repair: Assertion Cannot Fail as Intended
3. `{file}:{test}` — `{assertion}` passes because {fixture, path, or name supplies the text}
   - Evidence: fault at `{file}:{line}`: {change} -> test still passed
   - Repair: {change to the test} -> expected: green on correct code, red on the same fault

### Remove: No Value
4. `{file}:{test}[{case}]` (or only `{assertion}`; the test stays) — {provenance}
   - `{assertion}` — {why losing it loses no behavior of ours}

### Remove: Behavior Protected Elsewhere
5. `{file}:{test}[{case}]` (or only `{assertion}`; the test stays) — {provenance}
   - `{assertion}` ({state and time it looks at}) -> fault at `{file}:{line}`: {change}
     - candidate: `{assertion}` — {failure printed}
     - retained: `{retained_file}:{test}` at `{assertion}` — {failure printed}
   - `{next assertion or fault}` -> … (the retained test may be another one)

**Checks:** code loaded from {path} · controls passed · faults confirmed landed · independent reader: {faults it named, results}
**Left to a snapshot only:** {behavior, or "none"}

### Awaiting Proof (not yet up for approval)
- `{file}:{test}` — {what is proven so far; faults still to be named or tested}

### Kept
- `{file}:{test}[{case}]` — {fault only it catches, fixed bug, or what is in doubt}

### Gaps Found (for `--generate`)
- `{code_file}:{function}` — {fault that every current test misses}

### Next Step
Approve by number, `all`, or `none`. Pure removals go in their own PR; everything else gets the normal code review. Areas left: {list}.
```

---

## Examples

**Not sure what the tests need — just triage them:**
> /test

Detects the framework, runs the suite with timings, and checks coverage, then reports a
numbered plan: failing tests to fix first, missing behavior to generate tests for,
existing tests with quality smells to review, and valueless, redundant, or slow candidates to thin —
plus what's already solid. Asks which to run and executes your picks.

**Generate tests for a payment function:**
> /test --generate lib/services/payment.ts

Detects the project's test framework and patterns, then generates lean unit tests covering the happy path, error handling (declined card, network failure), and edge cases the code treats differently (zero amount, currency mismatch), plus about one success and one failure at the integration boundary.

**Review staged tests catches over-mocking and wrong-level tests:**
> /test --review --staged

Reviews staged test files against the testing principles. Flags tests that mock internal modules instead of separating logic from I/O, tests duplicating unit cases at the integration level, and tests with no meaningful assertions.

**Thin a test module:**
> /test --thin tests/test_parser.py

Measures the module and takes it as one area:

- **Moved:** eight cases start the command only to check how a line is parsed. The parsing
  becomes a function that takes text, with five unit tests that each catch a fault of their
  own. One successful and one failing run of the command stay.
- **Removed, no value:** `test_options_fields` only reads back the values it passed to a plain
  data class. It takes no measurable time, but it still has to be maintained.
- **Removed, protected elsewhere:** the row `test_marks[open_then_done]` checks two marks. Drawing
  open tasks with the done mark fails its first assertion and `test_open_task`; drawing done
  tasks with the open mark fails its second assertion and `test_done_task`. Together the two
  retained tests cover the row, and the report lists each fault with the assertion that caught it.
- **Kept:** `test_first_save_sets_time` looks like a duplicate of `test_second_save_keeps_time`,
  and losing the timestamp altogether fails both. Losing it only on the first save fails only
  the first test, because the other one looks after the second save.
- **Repaired:** `test_error_names_file` looks for `config` in the output, and the temporary
  directory is called `config`. It still passes when the message leaves the name out. The repair
  looks for `config.toml`: green on correct code, red on that fault.

Reports all five with their evidence and waits for approval.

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
  moves logic checks down and, once approved, removes what protects nothing or is proven protected elsewhere, and assess triages and routes.
- Reach for an explicit mode when you already know the action: `--review` for a
  quality pass; `--generate <target>` for new tests; `--thin [target]` for
  an easier-to-maintain, faster suite; assess when unsure.
- Use `--staged` before commits to catch issues or generate missing tests.
- Use `--all` periodically for comprehensive review or thinning.
- Sub-agents parallelize large reviews/generations.
- Separate logic from I/O so unit tests need no mocks, and keep integration tests few at the boundaries.
- The numerical guides (~90% unit coverage on new/changed logic, ~15 cases per parameterized test, one success and one failure per entry point) are judgment aids only — never hard limits on duration or test counts.
