# Review Agent Briefs

Load at Step 3c, once the aspect selection and scope are resolved. Each agent
outputs a list of issues — what the problem is, where it is (`file:line`), and why
it matters. Agents do **NOT** assign verdicts or effort; scoring is a separate pass.

Delegating agents pass the resolved scope through per the translation table in
Step 3c. Inline agents work directly against the file list computed in Step 3b.

## Rules for every agent

Include these in every brief, delegated or inline.

**Read-only, including temporarily.** Do not edit, create, delete, revert, stage or format any file in the checkout, not even to mutation-test and restore it. The other reviewers read the same files at the same time, and in past runs they reported a test agent's mutation as a real bug. To run an experiment, make a disposable copy in a scratch directory (`$SCRATCH` below) and work there:

```bash
git worktree add --detach "$SCRATCH/cr-<aspect>" HEAD
git diff HEAD --binary | git -C "$SCRATCH/cr-<aspect>" apply
# copy any untracked files in scope, run the experiment, then:
git worktree remove --force "$SCRATCH/cr-<aspect>"
```

If you cannot make a copy, describe the experiment in the finding instead of running it.

**Experiments settle a claim; they are not a sweep.** Run a test or mutation experiment only to confirm or refute a specific finding you are about to report, when reading the code cannot settle it. At most 5 mutants per reviewer. Run only the test files that cover the mutated code, never the full suite per mutant, each run under `timeout 120`. If one targeted run takes longer than 2 minutes, stop experimenting and report the remaining claims with code evidence and `experiment not run`. A past test reviewer ran 36 mutants and took nearly two hours while every other reviewer waited.

**Tag safe fixes `autofix`.** A finding is `autofix` when its fix cannot change production behaviour, any change in what a test executes is proven by running tests, and a wrong call would be visible in the diff and cheap to revert. The fix may rest on judgment, as comment cleanup does, but must not need new prose, a design choice, or an edit to exported or public code. Examples: a doc or help line naming a symbol, flag or path the diff renamed or removed; an unexported import or helper whose last use the diff removed, with grep (string literals included) finding no other reference; a test name that names a renamed symbol. When the fix changes what a test executes, append the check it needs:

- `verify: suite` — test code moves unchanged; the full test suite must pass with the fix applied.
- `verify: mutation` — the fix substitutes different test code; the affected tests must pass, and must still fail once the behaviour they assert is deliberately broken. A green run alone cannot show that a substitution left the test asserting anything.

Anything else is a normal finding. `autofix` items skip scoring and are applied by the main thread.

## Agent 1: Correctness Review (`--correctness`, aliases `--logic` / `--defensive`)
Read `review-correctness` and apply both passes to the resolved scope and file list. Do this work yourself; do not dispatch sub-agents or launch other agent CLIs.
- Trace normal behavior, edge cases, state transitions, races, null handling, and off-by-one errors.
- Trace failure paths and changing assumptions: exhaustiveness, external unknowns, swallowed errors, masking defaults, invariants, deadlines, cancellation, and retry safety.
- When a diff extends a type or status set, search all consumers, including branches outside the initial file list.
- Verify concrete triggers and existing guarantees. Apply the skill's ownership boundaries; structural advice and capacity checks go to their specialist reviewers.

## Agent 2: Architecture Review (`--architecture`)
Invoke `review-architecture` with the scope-translated arguments.
- Check layering and module boundary respect
- Flag coupling/cohesion smells (god modules, circular deps, modular mirage, manager centralization)
- Verify pattern consistency with the rest of the system
- Check structural support for stated quality attributes (scalability, resilience, evolvability)
- Flag deviations from `CLAUDE.md`, `docs/`, and ADRs

## Agent 3a: Security Review (`--security`)
Operate on the file list from step 3b. Optionally also invoke `review-security` with the scope-translated arguments.
- Check for injection vulnerabilities (SQL, command, XSS, etc.)
- Verify input validation at trust boundaries
- Look for sensitive data exposure (secrets, PII, tokens in logs)
- Check auth/authz gaps
- Check attacker-controlled resource exhaustion and missing security bounds, including payload/read size and queue admission

## Agent 3b: Performance Review (`--performance`)
Operate on the file list from step 3b. Optionally also invoke `review-perf` with the scope-translated arguments.
- Identify performance bottlenecks (N+1 queries, unnecessary loops)
- Check algorithmic complexity
- Check for memory leaks and accumulated handles/listeners; inspect unbounded caches, buffers, queues, pagination, and file/payload reads against expected workloads
- Leave operation termination, cancellation, rollback, and lock release failures to correctness; check capacity and growth here
- Look for expensive work in hot paths

## Agent 4: Historical Context Review (`--history`) — inline
Operate on the file list from step 3b.
- Use git blame to understand code evolution
- Check for TODO/FIXME comments that need addressing
- Identify code that may be stale or unused

## Agent 5: Test Quality Review (`--test`)
Invoke `test --review` with the scope-translated arguments.
- Mutation-test only in a disposable copy and within the experiment budget (see Rules for every agent), never in the shared checkout
- Check for missing edge cases and coverage gaps
- For each new test and each new parameter row, ask which realistic faults in this project's code it would catch. Flag it for removal before merge only when it adds no fault coverage: there is no such fault, as with a test of a dependency or a copied constant that is not itself a contract, or other tests already catch every one of them. Name those tests, and of two new duplicates keep the one at the lowest level. Reading the code usually settles this
- Identify brittle or flaky test patterns
- Flag over-mocking and testing implementation instead of behavior
- Ensure tests have meaningful assertions

## Agent 6: Interface Design Review (`--interface`)
Invoke `review-interfaces` with the scope-translated arguments.
- Check for pit-of-success violations (multiple ways to do the same thing, easy to misuse)
- Flag poor naming, inconsistent vocabulary, weak types
- Identify over-engineered or YAGNI interfaces
- Check encapsulation and public surface area

## Agent 7: Clean Code Review (`--clean-code`)
Invoke `review-cleancode` with the scope-translated arguments.
- Check SOLID principles (SRP, OCP, LSP, ISP, DIP)
- Flag DRY violations, YAGNI, unnecessary complexity (KISS)
- Identify code smells (god classes, long methods, feature envy, primitive obsession, shotgun surgery)
- Check design principles (Law of Demeter, separation of concerns, composition over inheritance)

## Agent 7b: Functional Review (`--functional`)
Read `review-functional` and apply its checklist to the resolved scope or file list. Do this work yourself; do not dispatch sub-agents or launch other agent CLIs.
- Check effect placement, hidden shared state, mutation of caller-owned data, and determinism
- Check whether transformations are expressed directly and queries hide side effects
- Apply the skill's exclusions for local mutation, I/O entry points, language idioms, and justified hot-path mutation
- Exclude currying, point-free style, recursion, and monads

## Agent 7c: Consistency Review (`--consistency`)
Read `review-consistency` and apply its workflow to the resolved scope or file list. Do this work yourself; do not dispatch sub-agents or launch other agent CLIs.
- The parent gives this agent the scope only. It never lists the units to inventory or the precedents to compare against: building that inventory from every added or renamed identifier, file, component, prop, constant and type in the diff is the review. A past brief listed eight units, and the reviewer missed the naming inside two components the list left out.
- Inventory each unit the change adds and its kind, then collect existing same-kind precedents from the whole checkout, not only the scoped files
- Flag divergences in naming, placement, mechanism (errors, logging, config, existing helpers), sibling shape, and registration, citing at least two agreeing precedent `file:line`s or a written rule
- Documented project rules and the newer of two competing patterns win over older precedent
- Leave pattern quality to clean code and architecture, formatter style and stale references to the preflight cleanup
- Tag `autofix` only these: an unexported identifier renamed to the pattern its same-kind identifiers use, with every reference found by grep (string literals included); a missing entry in a documentation list that holds only names; test code (builders, data, helpers) moved unchanged to where its siblings keep it, tagged `verify: suite`; a test's ad-hoc mock or setup replaced by the established fixture or helper, tagged `verify: mutation`. Never tag public names, registrations, production code moves or mechanism swaps, a move into a `conftest.py` or anything else that widens fixture scope, or a move of code that resolves paths relative to its own file

## Agent 8: Language Review (`--typescript` / other `--<language>`) — conditional
Only if Step 3b.5 detected a language (or the flag was passed explicitly). For each applicable language, invoke its `review-<language>` skill with the scope-translated arguments.
- TypeScript → `review-typescript`: judgment-level type design a linter can't decide — type modeling (make invalid states unrepresentable, unions of interfaces, outputs no wider than needed), inference-vs-annotation calls, and casts/`any` that compile but hide a wrong upstream type or unvalidated boundary data. Deliberately non-overlapping with typescript-eslint.
- Swift → `review-swift`: judgment-level design a linter and the compiler can't decide — state modeling with enums and value types (make invalid states unrepresentable), optional/error/Codable modeling, concurrency isolation intent (actors, `Sendable`, state assumptions across `await`, `Task` lifetime), SwiftUI identity/lifetime/dependencies, ARC ownership, and escape hatches (`!`, `as!`, `try!`, `@unchecked Sendable`) that hide a modeling problem. Deliberately non-overlapping with SwiftLint, swift-format, and Swift 6 strict-concurrency diagnostics. Note it establishes a build-settings baseline first (language mode, default actor isolation, enabled SwiftLint rules) — isolation findings are unreviewable without it.

## Agent 8b: Project-Shape Review (`--cli` / `--react` / `--swiftui`) — conditional
Only for shapes selected in Step 3b.5. Read the matching `review-cli`, `review-react`, or
`review-swiftui` skill and apply it to the resolved scope. Do this work yourself; do not
dispatch sub-agents or launch other agent CLIs.
- SwiftUI → `review-swiftui`: presentation, accessibility, adaptive layout, localization,
  navigation, keyboard/focus behavior, and native macOS window commands. Leave Swift modeling,
  concurrency, ownership, state, identity/lifetime/dependencies, and rendering cost to
  `review-swift`. Establish platform/deployment targets before recommending APIs.

## Agent 9: Project-Specific Review (`--project`) — conditional
Only if Step 3b.5 found a `review-project` skill in the repo (or the flag was passed explicitly). Invoke the project's `review-project` skill with the scope-translated arguments. This agent checks issues unique to this codebase that the language-agnostic and language-specific agents don't know about.

## Agent 10: Library-Use Review (`--library-use`) — conditional
Only if Step 3b.5 found a `library-use` reference in the repo (or the flag was passed explicitly). Invoke `review-library-use` with the scope-translated arguments. This agent checks the scoped code against the repo's documented, version-specific library conventions (stale/renamed APIs, deprecated patterns, missing required setup) — non-overlapping with the language-agnostic and language-specific agents.

---

## The extensible layer (how 8, 9 and 10 plug in)

Language reviews and the project review sit on top of the 10 language-agnostic aspects:

- **Language reviews** live globally in `claude/skills/review-<language>/`. They hold checks that apply to *every* project in that language. To add a new language, create a `review-<language>` skill and add a row to the detection registry in Step 3b.5 — `code-review` will auto-route to it. Nothing else to wire.
- **The project review** is a skill the *project* defines at `.claude/skills/review-project/` for issues unique to that one codebase (conventions, gotchas, house rules that don't generalize). `code-review` calls it only when it exists — projects without one are unaffected. Minimal shape:

  ```markdown
  ---
  name: review-project
  description: Project-specific review checks for <this project>.
  argument-hint: [--staged | --unpushed | --changed | --all]
  ---
  # Review Project
  Review the scoped files (accept --staged/--unpushed/--changed/--all or a target)
  against this project's specific rules: <list the project-specific things reviewers
  keep missing>. Output findings as {file}:{line} — {issue} + fix, grouped by severity.
  ```
- **The library-use review** (`review-library-use`, global) checks the scoped code against the repo's `library-use` reference — the version-specific correct-usage conventions for its third-party libraries (generated by the `library-docs` skill). `code-review` auto-includes it when `.claude/skills/library-use/SKILL.md` (or `.agents/skills/library-use/SKILL.md`) exists; repos without one are unaffected. It flags only doc/version-specific library misuse.
