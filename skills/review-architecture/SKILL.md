---
name: review-architecture
description: Review system architecture — layering, module boundaries, coupling/cohesion, pattern fit, quality attributes (scalability, resilience, evolvability), folder layout, and architectural smells. Triggers "review architecture", "architecture review", "system design review", "check architecture", "how should we structure the repo/folders", "review folder structure", "propose a folder layout".
argument-hint: '[--staged | --unpushed | --changed | --all | --multi]'
effort: xhigh
---

<!-- Generated from https://github.com/nielsmadan/agentic-coding — edits here are overwritten. -->

# Review Architecture

Macro-level review of system structure: how modules, layers, and components fit together. Complements `review-cleancode` (micro/code smells) and `review-interfaces` (single-interface design).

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

## Usage

```
/review-architecture                  # Review context-related code
/review-architecture --staged         # Review staged changes against the surrounding architecture
/review-architecture --unpushed       # Review all unpushed commits against the surrounding architecture
/review-architecture --changed        # Review unstaged changes against the surrounding architecture
/review-architecture --all            # Full system audit (parallel agents per category)
/review-architecture --multi          # Also get external advisor opinions
```

## Scope

| Flag | Scope | Method |
|------|-------|--------|
| (none) | Context-related code | Files from the current conversation context. If no context, ask the user to specify a target or use `--staged`/`--changed`/`--all`. |
| `--staged` | Staged changes + their architectural context | `git diff --cached --name-only`, then read each file's surrounding module/layer to judge fit |
| `--unpushed` | Unpushed commits + their architectural context | `git diff --name-only '@{u}...HEAD'`, then read each file's surrounding module/layer to judge fit |
| `--changed` | Unstaged changes + their architectural context | `git diff --name-only`, then read each file's surrounding module/layer to judge fit |
| `--all` | Full system | Map directory/module structure, then parallel agents per category |
| `--multi` | Add external opinions | Combines with any scope; invokes `second-opinion --quick` |

`--unpushed` compares the current branch's upstream merge base to `HEAD`. Verify the upstream and merge base with `git rev-parse --verify '@{u}'` and `git merge-base '@{u}' HEAD`, then use `git diff '@{u}...HEAD'` or `git diff --name-only '@{u}...HEAD'` for paths. If any command fails or the diff is empty, report the reason and stop that scope. Follow the calling workflow's default-scope fallback if one applies. Otherwise ask for another scope when prompting is allowed.

## Gotchas
- Architecture issues are **structural** — a small staged diff can introduce a major architectural problem (e.g., a UI file importing from the database layer). Always read the surrounding module, not only the diff.
- "Looks modular" ≠ "is modular". A folder split with shared mutable state, or many files all importing one "manager", is the **modular mirage** — flag it.
- Project-specific architecture (documented in `CLAUDE.md`, `docs/`, ADRs) overrides generic best practice. Read those first; do not flag a deliberate deviation as a violation.
- Don't re-litigate `review-cleancode` (SOLID at class level) or `review-interfaces` (single-function/class design). Architecture is about **between** modules, not within one.
- Single-file or single-module changes rarely have architectural impact. If `--staged` only touches isolated leaf code, say so and stop — do not invent issues.

## Workflow

1. **Read project conventions first** — `CLAUDE.md` (root + relevant subdirs), `docs/architecture/`, `docs/adr/`, any ADR-style markdown. These define the intended architecture; the review checks alignment to it, not to a generic ideal.
2. **Determine scope** based on flags (see Scope table).
3. **Map the structure**:
   - For `--staged` or `--changed`: identify which modules/layers the changed files belong to and what they import from.
   - For `--all`: build a quick mental map of top-level modules, their dependencies, and the dominant pattern (layered, hexagonal, event-driven, modular monolith, microservices).
4. **Review against the 7 categories** in the Architecture Checklist below.
5. **Parallelize** if `--all` or the diff scope spans >5 modules: spawn one sub-agent per category, each scanning across the scope. Merge and deduplicate findings.

   Dispatch workers that return findings without editing files. Disable delegation tools where supported; read-only access alone does not prevent delegation. Any coordinating role needs explicit subtasks, a descendant limit, and a stopping condition in its brief.
6. **External opinions** (if `--multi`): invoke `second-opinion --quick`, which queries every advisor it has configured, in parallel (the roster lives in the `second-opinion` skill). Phrase the diff source according to the resolved scope (`git diff --cached` for `--staged`, `git diff` for `--changed`, the whole repository for `--all`):

```
Read-only architecture review. Review the architecture of the <diff source> and their surrounding modules in this repository. Focus on: module boundaries and coupling, layering violations, pattern consistency, support for stated quality attributes (scalability, resilience, evolvability), and architectural smells (god modules, circular deps, leaky abstractions, manager classes, modular mirage). Provide a focused review in 300 words or less.
```

Wait for all external results before proceeding to step 7.

7. **Classify severity** using Review grading; justify the impact with evidence.
8. **Report findings** grouped by severity using the Output Format below.

## Architecture Checklist

### 1. Layering & Boundaries

- **Layer respect**: Does each file import only from layers it is allowed to depend on? (e.g., domain → no infrastructure imports; UI → no direct DB imports.)
- **Bounded contexts**: Are domain boundaries clear, and does data cross them through explicit contracts (DTOs, events, ports) rather than shared mutable models?
- **Leaky abstractions**: Does an abstraction expose details of its implementation (e.g., a "Repository" returning ORM-specific types, a "transport-agnostic" interface that takes HTTP headers)?
- **Public vs internal**: Are module exports curated, or is everything public by default?
- **Dependency direction**: Does the dependency graph point inward (toward stable, abstract code) or is it tangled?

### 2. Module Structure & Coupling

- **Circular dependencies**: Module A imports from B which (transitively) imports from A. Trace initialization, deployment, or change-cost consequences before grading.
- **God module**: A module that everyone imports from and that imports from everyone (high fan-in *and* fan-out).
- **Modular Mirage**: Folders look modular but share global state, a singleton "manager", or a fat utility module — structural split without semantic cohesion.
- **Manager / orchestrator centralization**: One module containing all the orchestration logic that other modules merely defer to. Often emerges from AI-generated code; redistribute behavior to the modules that own the data.
- **Shotgun coupling**: A single conceptual change requires edits across many modules — boundaries are drawn on the wrong axis.
- **Cohesion**: Are the things in a module actually about the same concept, or just colocated?

### 3. Pattern Fit & Consistency

- **Right pattern for the problem**: Layered, hexagonal/ports-and-adapters, event-driven, modular monolith, microservices — does the chosen pattern match the system's scale, team structure, and change rate?
- **Consistency**: Is the dominant pattern applied consistently, or do some features bypass it (one feature talking to the DB directly while everything else goes through a repository)?
- **Communication patterns**: Sync vs async, request/response vs events — used consistently and for the right reasons?
- **Data ownership**: Each piece of data has exactly one writing module; others read via API/event.
- **Anti-patterns**: Distributed monolith (microservices that must deploy together), anemic domain (logic lives in services, models are bags of fields), big ball of mud (no discernible structure).

### 4. Quality Attributes

For each attribute the project cares about, check whether the architecture actively supports it. Don't grade attributes the project doesn't claim.

- **Scalability**: Stateless vs stateful boundaries; horizontal scale points; cache layers; data partitioning; single points of contention.
- **Resilience**: Failure isolation between modules; timeouts, retries, circuit breakers at integration points; graceful degradation paths. Trace nested retry layers for traffic amplification, shared retry budgets, backoff/jitter policy where contention warrants it, and cascading failures. Check existing dependency policies before proposing another layer. Individual operation termination, cancellation, and duplicate side effects belong to `review-correctness`.
- **Evolvability**: Seams for change at the points the project says will change. Are the modules likely to change together actually together?
- **Observability**: Consistent logging, tracing, metrics — established at module boundaries, not bolted on per-call.
- **Security boundaries**: Trust zones (untrusted input vs internal); auth checks at the edge; sensitive data minimized in transit between modules.
- **Performance architecture**: Hot paths identified; expensive work on async boundaries; N+1 risks at module integration points.

(Specific deep dives belong to `review-security` and `review-perf` — here, look for **structural support or lack of support**, not specific bugs.)

### 5. Cross-Cutting Concerns

- **Auth/authz**: Enforced at one consistent layer, not duplicated/skipped per feature.
- **Error handling**: A coherent strategy across modules (e.g., domain errors → application layer translates → transport layer serializes), not ad-hoc per file.
- **Configuration**: Centralized loading and typing; not scattered `process.env` reads.
- **Logging/tracing**: Established once, used uniformly; correlation IDs flow across module boundaries.
- **Validation**: Parse at module boundaries into contracts the interior can trust; flag validation scattered or repeated across modules. Representation details belong to language review; conflicting rules or validation after an irreversible effect belong to `review-correctness`.

### 6. Conventions, Decisions & Debt

- **Alignment with documented architecture**: `CLAUDE.md`, `docs/`, ADRs. Flag deviations *and* note when documentation is stale relative to the code.
- **Decisions without rationale**: A surprising structural choice with no ADR or comment explaining why — flag for documentation, not necessarily for change.
- **Architectural debt**: Workarounds, "temporary" shims, suppressed lint at module boundaries, comments like "TODO: split this module".
- **Evolution path**: Is there a credible way to grow this architecture for the next 6-12 months without a rewrite? If the answer requires "and then we rewrite X", flag it.

### 7. Folder Layout

Read `references/layout.md` before judging a layout or proposing one. It has the principles with their sources, how to calibrate for size, framework and project type, the commands that measure a tree, and the format for layout proposals.

- **Fit to the seams**: Do the folders match the clusters in the import graph, and can the code be divided into areas by path? Families that exist only as filename prefixes in a flat folder are missing modules.
- **Over-structure**: Many folders of one to three files, nesting past three or four levels, or layers with a single implementation, where the framework does not require them.
- **Grab-bag folders**: `utils/`, `helpers/`, `common/` or `shared/` with dozens of unrelated files. Check each file's importers: single-area helpers move into their area.
- **Proportion**: Judge against the code's size and complexity. A small repo with one level and one `utils` folder can be the right layout.

For `--staged`, `--changed` and `--unpushed`, judge only where the new files went: a new file in a grab-bag folder, a new one-file folder, or code placed outside the area that uses it.

## Architectural Smells (quick reference)

| Smell | Signal | Consequence to verify |
|-------|--------|--------------------|
| Circular module dependency | A → B → A | Initialization failure or coupled changes |
| Layer inversion | Lower layer imports from higher | Concrete dependency or testing constraint |
| God module | Imported by ~everything, imports ~everything | Measured change surface or ownership conflict |
| Modular mirage | Split folders + shared mutable state / singleton manager | Cross-module behavior or change coupling |
| Leaky abstraction | Interface exposes implementation type | Caller breakage when implementation changes |
| Anemic domain | Logic in services, models are data bags | A cost beyond disagreement with the chosen style |
| Distributed monolith | Services must deploy together | Required deployment independence is blocked |
| Shotgun surgery axis | One change touches many modules | Repeated, concrete maintenance cost |
| Manager centralization | One module orchestrates, others are passive | Bottleneck or ownership problem |
| Hidden coupling | Modules sync via shared DB table / global state instead of API | Traced failures or costly coordination |
| Grab-bag folder | `utils/` or `common/` with dozens of unrelated files | Helpers used by one area, dead files, or import cycles routed through it |
| Prefix families | A flat folder where `attempt_*`, `poll_*` stand in for modules | Areas cannot be separated by path; a change spans the whole folder |
| Folder confetti | Many folders of one to three files, deep nesting | Navigation cost with no boundary hidden behind it |

## Output Format

```markdown
## Architecture Review: {scope}

### Summary
{1-3 sentences: dominant pattern, biggest risk, overall health}

### Critical Issues (Must Fix)
- {module or file:line} - {category}: {description}
  **Impact:** {what breaks or becomes risky}
  **Fix:** {direction — not necessarily a full design}

### Improvements (Should Fix)
- {module} - {category}: {description}
  **Fix:** {direction}

### Suggestions (Nice to Have)
- {module} - {description}

### Documentation Gaps
- {decisions that lack an ADR or comment explaining why}
```

If `--multi` was used, append:

```markdown
### External Opinions

Add one subsection per advisor that responded, titled with the advisor's name as reported by `second-opinion`:

#### {advisor name}
{that advisor's review}

#### Cross-Model Agreement
{areas where the external advisors agree/disagree with the Claude review — consensus issues (flagged by multiple models) get higher confidence}
```

## Examples

**Staged change introduces a layering violation:**
> /review-architecture --staged

A new file in `src/ui/` directly imports `db/connection.ts`. The review reads the surrounding module, sees that all other UI code goes through `services/`, and reports the layer inversion as Should Fix only if it creates a concrete testing or maintenance cost; otherwise as Nice to Have with the fix to route the call through the existing service.

**Full audit finds a god module:**
> /review-architecture --all

Parallel agents per category. Finds `lib/utils.ts` imported by 80+ files and itself importing from auth, db, and HTTP layers. Traces representative changes and caller constraints. Reports Should Fix if the coupling causes meaningful repeated work; otherwise a useful split is Nice to Have. Import counts alone do not set priority.

**Cross-model architecture review on a contested refactor:**
> /review-architecture --multi --staged

Runs the 6-category review plus the external advisors. Cross-model agreement highlights that multiple reviewers flag the same circular dependency between `orders` and `billing`, raising confidence.

## Troubleshooting

### Review reports "no architectural impact" on a real change
**Solution:** The diff may be leaf-level but introduce a coupling not visible from the file alone. Re-run with a wider lens — read the parent module's imports and exports, and ask whether this change shifts where data flows or who owns what.

### Findings overlap with `review-cleancode` or `review-interfaces`
**Solution:** Architecture findings should be about **relationships between modules**. If a finding is fully describable inside a single class or function, it belongs in `review-cleancode`. If it's about a single interface's signature, it belongs in `review-interfaces`. Drop the overlap.

### Disagreement on the "right" pattern
**Solution:** Pattern choice is a project decision, not a universal one. If `CLAUDE.md`/`docs/` document the intended pattern, judge against that. If not, flag the absence of a documented decision rather than imposing one.

### `--all` is too slow on a large codebase
**Solution:** Restrict scope to a top-level module: `/review-architecture src/orders/` or similar. Architecture review is most valuable per bounded context, not whole-repo at once.

## Notes

- Always read project documentation (`CLAUDE.md`, `docs/`, ADRs) before flagging deviations as violations.
- Prefer **describing the structure first**, then judging it. A finding without a stated structural fact is hand-waving.
- Architectural fixes are usually larger than code-review fixes. The output should give a *direction*, not a fully-designed solution.
- For `--all`, parallelize one agent per category (7 agents).
- A single change rarely warrants full architectural rework; recommend the smallest fix that restores the property, plus a follow-up if needed.
