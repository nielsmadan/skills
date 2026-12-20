---
name: review-comments
description: Review and clean up code comments for necessity, accuracy, non-duplication, clarity, and concise explanation of rationale. Use when comments may restate code, repeat a "why" already explained in the file, contain stale or vague claims, or need tightening before a PR.
argument-hint: '[targets...] [--all | --staged | --unpushed | --changed | --fix | --report]'
effort: medium
---

<!-- Generated from https://github.com/nielsmadan/agentic-coding — edits here are overwritten. -->

# Review Comments

Review each comment in its full-file context, then offer actionable removals, rewrites, or code refactors.

## Flags

- `--staged` - git staged files
- `--unpushed` - files changed across all unpushed commits
- `--changed` - git unstaged changes
- `--all` - entire maintained source tree
- `--fix` - apply safe comment-only removals and rewrites without prompting
- `--report` - report findings only: no prompt and no edits; cannot combine with `--fix`
- `targets` - one or more source files or directories; overrides scope flags
- Default: `--staged --changed` combined; when both are empty, `--unpushed`

## Usage

```
/review-comments              # staged + changed, else unpushed (default)
/review-comments --all        # entire codebase
/review-comments --fix        # review and auto-fix
/review-comments src/auth     # review a file or directory
```

## Gotchas
- Framework directives (`// @ts-ignore`, `// eslint-disable`, `// noinspection`) look like "what" comments but are functional. Removing them silently breaks linting or type checking.
- `--staged` on a clean index reviews no files. After committing, use the default scope or `--unpushed`.
- Scope flags select whole files. Account for every scoped file, including unchanged sections, because a scan of added lines misses repeated rationale and stale explanations.

## Workflow

### Step 1: Parse Flags

From `$ARGUMENTS`, determine scope:

| Flags Present | Scope |
|---------------|-------|
| (none) | `--staged --changed`; if both are empty, `--unpushed` |
| `--all` | Entire codebase |
| `--staged` | Staged files only |
| `--unpushed` | Files changed across unpushed commits |
| `--changed` | Unstaged files only |
| `--staged --changed` | Both |
| targets provided | Target files or directories; overrides scope flags |

Strip known flags from `$ARGUMENTS`. Treat any remaining non-flag arguments as targets. Resolve a described code area to concrete files as needed.
Only `--staged --changed` may combine when there is no target. If both `--fix` and `--report` are present, report the conflict and stop.

### Step 2: Get File List

**For targets:**
Review each explicit source file directly. For each directory, use the same discovery as `--all`, restricted to that directory. Use a caller's resolved file list when one is supplied.

**For --staged:**
```bash
git diff --cached --name-only
```

**For --unpushed:**

`--unpushed` compares the current branch's upstream merge base to `HEAD`. Verify the upstream and merge base with `git rev-parse --verify '@{u}'` and `git merge-base '@{u}' HEAD`, then use `git diff '@{u}...HEAD'` or `git diff --name-only '@{u}...HEAD'` for paths. If any command fails or the diff is empty, report the reason and stop that scope. Follow the calling workflow's default-scope fallback if one applies. Otherwise ask for another scope when prompting is allowed.

**For --changed:**
```bash
git diff --name-only
```

**For the default:** combine the `--staged` and `--changed` lists. If both are empty, use the `--unpushed` list and announce the fallback.

**For --all:**
Use the project's Git inventory, including non-ignored untracked files. Parse the NUL-delimited paths:

```bash
git ls-files --cached --others --exclude-standard -z
```

Outside Git, use recursive file discovery that includes hidden source directories and respects ignore rules.

For every scope, identify maintained source using the project's languages and conventions. Include shell scripts, extensionless executables identified by shebangs, and comment-bearing configuration or templates the project treats as source, including embedded code where applicable. Exclude ordinary prose, data-only files, dependencies, generated copies, vendored code, build output, and missing files. Avoid following symlink aliases. Respect intentional examples and fixture content.

Deduplicate and retain the resolved list of eligible files as the review inventory. Report the scope and number of files, with relevant exclusions. If the inventory is empty or the scope cannot be resolved, report the reason and suggest a target or another scope. Under `--report`, stop without prompting.

### Step 3: Review Comments

Apply the Comment Review Method, Comment Quality Guidelines, and applicable project comment conventions to every file in the inventory.

For each file, record its path and one coverage result.

- **Reviewed:** read the complete file and assess its comments in context, including unchanged portions.
- **Comment-free:** a whole-file scan covering the language's comment forms (including inline comments, block comments, and API docstrings where applicable) confirms there are none. Read the file in full if the scan is inconclusive.
- **Incomplete:** the file could not be fully assessed. Record the reason.

A diff-only scan or a truncated read cannot establish coverage. For small inventories, do the work in this session. For large inventories in any scope, split files into balanced batches that workers can read in full:

1. Choose manageable batches covering the retained inventory using the smallest useful set of workers.
2. Dispatch one read-only worker per batch, queuing within the runtime concurrency limit. Disable delegation tools where supported. Include the complete Comment Review Method and Comment Quality Guidelines below in each brief so the same rules and protections apply.

```
Prompt per batch:
---
Review comments in these files for quality issues:
{file_list}

{complete Comment Review Method and Comment Quality Guidelines sections}

Read assigned files in full, or confirm that they are comment-free by a whole-file scan using their language's comment forms. Apply the repository's applicable agent instructions. Return every assigned path with its coverage result (reviewed, comment-free, or incomplete with reason), plus findings in this format:
## {filename}
- Line {n}: "{comment}" → {issue type}; {remove, exact rewrite, refactor, or defer with reason}. If duplicated, cite the authoritative line.

Do not edit files, dispatch subagents, or launch other agent CLIs; do this work yourself.
---
```

3. Collect and merge results. Reconcile the returned paths against the inventory and complete missing or incomplete assignments where possible.

For every run, check that the union of reviewed, comment-free, and incomplete paths equals the inventory, with each file counted once. Report any remaining coverage gaps even when there are zero findings.

### Step 4: Report Findings

```markdown
## Comment Review: {scope}

### Issues Found

#### {filename}
| Line | Current Comment | Issue | Suggestion |
|------|-----------------|-------|------------|
| {n} | "{comment}" | {Duplicate rationale / Verbose rationale / Unclear rationale / Stale claim / What not why / Commented-out code / Vague TODO / Noise} | {exact removal, rewrite, refactor, or defer with reason} |

### Summary
- Files in scope: {count}
- Files reviewed in full: {count}
- Files confirmed comment-free: {count}
- Incomplete: {paths and reasons, or none}
- Issues found: {count}
- Most common issue: {type(s), or none}
```

### Step 5: Offer to Fix

**If `--report` flag is present:** Stop after the Step 4 report. Do not prompt and do not edit any file.

Before editing, confirm the selected comment ranges still match the reviewed text and retain the affected files' pre-edit contents or equivalent patch base. Reassess ranges that have changed.

**If `--fix` flag is present:** Skip the prompt and apply safe comment-only dispositions. Remove duplicates, noise, and commented-out code. Rewrite useful but unclear or verbose rationale and correct verified stale statements. Follow the protections in Comment Review Method. Only apply edits whose effect is limited to explanatory text. Defer changes to runtime-consumed documentation, refactor-only findings, and unverifiable claims, and list them in the cleanup summary.

**Otherwise**, if issues were found, ask the user:

```
Found {n} comments with actionable improvements. How would you like to proceed?

1. **Apply recommendations** - Remove, rewrite, or refactor each finding as reported
2. **Remove only** - Delete only comments classified as duplicate or noise
3. **Cherry-pick** - Show me each one and I'll decide
4. **Skip** - Keep the report, don't change anything
```

Based on user choice:

**Option 1 (Apply recommendations):**
- Apply the exact suggested disposition for each finding
- Preserve the underlying rationale when rewriting or consolidating comments
- Report removals, rewrites, and refactors separately

**Option 2 (Remove only):**
- Remove only findings classified as duplicate rationale or noise
- Leave rewrite and refactor findings unchanged
- Report the comments removed

**Option 3 (Cherry-pick):**
- Present each issue one at a time: "Line 42: `// increment counter` - Remove? (y/n/stop)"
- Apply user's choices

**Option 4 (Skip):**
- End without changes

After applying edits, compare the affected files with their pre-edit contents. Confirm each change matches its approved disposition, preserves necessary rationale and functional annotations, and, for comment-only edits, preserves executable behavior. Correct unintended edits within your own changes. Run the relevant project checks for approved code refactors or changes that affect tooling. Report removals, rewrites, refactors, deferred items, and coverage gaps.

## Comment Review Method

Judge comments by their meaning and the information a maintainer needs.

Preserve functional directives, shebangs, legal notices, generated markers, regulatory annotations, and intentional examples or fixture content. Improve a directive's explanatory suffix when verified safe, retaining its syntax and placement. If an annotation's role is unfamiliar, leave it in place for manual review.

Assess API documentation (JSDoc, docstrings) against the callable's contract. Flag inaccuracies, duplication, or unnecessary obscurity. Documentation read by the program or tooling (for example CLI help derived from a docstring, doctests, or schema generation) can affect behavior or output. Report proposed changes to that content for a separate decision under `--fix`.

For ordinary explanatory comments:

1. **Identify the claimed rationale.** State the constraint, tradeoff, invariant, workaround, or business rule the comment is trying to preserve. If it has none, it is probably narrating the code.
2. **Verify the content.** Check that the surrounding code still behaves as claimed and that references, names, units, and edge cases are accurate. Do not invent intent to rescue a stale comment.
3. **Search the full file for the same idea.** Compare semantics, not exact wording. A second comment is duplicate if a maintainer learns no new constraint from it.
4. **Choose the authoritative location.** Keep the clearest explanation nearest the code whose maintenance depends on it. Consolidate nearby duplicates. Repetition is justified only when each location is independently hazardous or the comment documents a separate consequence.
5. **Compress without losing the reason.** Prefer one direct sentence naming the reason and its consequence. Remove scene-setting, history, code narration, hedging, and repeated details. A paragraph is acceptable only when multiple independent constraints are necessary and code or a focused reference cannot express them more clearly.
6. **Check maintenance markers.** Remove commented-out code unless it is an intentional example or test fixture. Keep TODO/FIXME comments with a concrete next action established by the comment and its context. Flag a missing blocking condition or issue reference when it is needed to make the action understandable or actionable. A marker with no recoverable information is noise. Defer one whose intended action or constraint needs verification.
7. **Choose the right fix.** Remove comments with no durable information; rewrite useful but verbose or vague rationale; improve names or structure when the code can carry the meaning; retain comments that are already necessary, accurate, and concise.

Report only actionable findings. Length or style alone is insufficient. For a rewrite, provide replacement text. For duplicate rationale, cite both locations and say which one should remain. For an unverifiable claim, identify what needs verification.

## Comment Quality Guidelines

### Good Comments (WHY)
- Explain business logic decisions
- Document performance considerations
- Clarify non-obvious algorithms
- Explain workarounds or edge cases
- Document assumptions or constraints
- Add rationale not already available in the same file
- State that rationale directly and at the narrowest useful scope

### Bad Comments (WHAT)
- Describe what the code is doing syntactically
- Restate variable names or method calls
- Explain obvious operations
- Add noise without value
- Repeat a rationale already documented nearby
- Preserve obsolete history instead of a current constraint
- Bury the useful reason inside a paragraph of setup or implementation detail
- Use vague claims such as "for performance" without naming the relevant cost or constraint
- Leave dead code commented out when version control already preserves it
- Say only `TODO: fix this` without a concrete action

### Better Alternatives
Instead of "what" comments, prefer:
- Extracting functions with descriptive names
- Using meaningful variable names
- Writing self-documenting code
- One authoritative comment for a shared invariant or workaround
- A focused issue or design document when the full history matters

## Examples

### Bad Comment
```python
# Loop through users and check if active
for user in users:
    if user.is_active:
        active_users.append(user)
```

### Good Refactor
```python
active_users = [u for u in users if u.is_active]
```

### Good Comment (when needed)
```python
# Use binary search here because users list is sorted and can exceed 100k items
index = bisect.bisect_left(sorted_users, target_user)
```

### Duplicate Rationale
```python
# Preserve insertion order because the export format is user-visible.
ordered_fields = collect_fields(schema)

# Keep these fields ordered so exports remain stable for users.
return serialize(ordered_fields)
```

Keep the first comment if it establishes the invariant for the whole operation; remove the second because it adds no new constraint. Keep both only if the locations can be changed independently and each is unsafe without the local warning.

### Verbose but Useful Rationale
```python
# We need to make a copy of this list here. The reason is that callers often retain
# the original list and later compare it with the result, and sorting the same list
# in place would therefore create surprising behavior for them.
items = list(items)
```

Rewrite as:

```python
# Copy before sorting so callers' lists remain unchanged.
items = list(items)
```

## Troubleshooting

### A file read is truncated

Read the file in consecutive ranges when it exceeds a tool's output limit. Check the covered line ranges against the file length and assess all comments with the relevant surrounding context before marking it reviewed.
