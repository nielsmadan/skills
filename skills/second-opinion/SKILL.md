---
name: second-opinion
description: Get external AI opinions on a problem or question. Use when you want diverse perspectives from the agent CLIs you are not running (Claude, Codex, Antigravity, Pi, OpenCode, Droid).
compatibility: Requires at least one of claude, codex, antigravity (`agy`), pi, opencode or droid on PATH besides the one you are running as. Pi and OpenCode advisors need an OpenCode Go key in `OPENCODE_API_KEY`.
argument-hint: '[--light | --full] [--quick] [--timeout=300] [--words=500] <question or context>'
effort: high
---

<!-- Generated from https://github.com/nielsmadan/agentic-coding — edits here are overwritten. -->

# Second Opinion Command

Get input from the available independent advisors on the current problem or question. Consult the advisor CLIs you are *not* — from `claude`, `codex`, `antigravity`, `pi`, `opencode` and `droid`, skip whichever one you are running as. A light or full set of the rest is queried, depending on what is at stake. By default, iterates if responses lack confidence.

## Usage

```
/second-opinion <question or context>
/second-opinion --light <question>        # Fewer, cheaper advisors
/second-opinion --full <question>         # Every advisor at full strength
/second-opinion --quick <question>        # Single pass, no iteration
/second-opinion --words=300 <question>    # Limit response to 300 words
/second-opinion --timeout=120 <question>  # Set timeout to 120s
/second-opinion                           # Uses current conversation context
```

## Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--light`, `--full` | chosen per subject | Which advisors to query; see Choosing the Tier |
| `--quick` | off | Single pass, no iteration; works with either tier |
| `--timeout` | `300` | Timeout per advisor in seconds |
| `--words` | `500` | Max words per advisor response |

## Gotchas
- `.second-opinion.md` is written to the project directory and is NOT gitignored by default. If cleanup is skipped (error, timeout), it can be accidentally committed.
- The advisor CLIs must be installed. If one is missing or fails, the command continues with the others and that advisor's input is simply absent from the synthesis.
- **The advisors are meant to read the code** — that's the point. All advisors except Antigravity run in *read-only* mode so they can read/explore the repo but cannot modify it. Antigravity has no tool limit: the read-only preamble in the prompt template is its only guard, so never leave it out. Point them at the relevant files in the prompt; reading them stays fast (~15–25s). Always close stdin with `</dev/null` on advisor commands.
- **Claude** runs non-interactively in print mode (`claude -p`). Give it the read-only built-ins (`--tools "Read,Grep,Glob"`) so it can explore but not edit, and `--disable-slash-commands` so it can't recurse into skills.
- **Codex** blocks on "Reading additional input from stdin..." unless stdin is closed (`</dev/null`), and prompts for confirmation outside a git repo unless given `--skip-git-repo-check`.
- **The advisor's identity is the model, not the CLI.** Antigravity, Pi, OpenCode and Droid use the explicit models in the commands below, from four different labs, so their opinions stay independent of each other.
- **Pi** needs `-p` for non-interactive mode and `--no-session` so the consultation does not land in the session list. Restrict it with `--tools read,grep,find,ls`; the allowlist excludes write and delegation tools. A model newer than Pi's cached catalog warns `Model "…" not found for provider "opencode-go". Using custom model id.` and then works normally — that warning is not a failure.
- **OpenCode** bills through OpenCode Go — models use the `opencode-go/` prefix (`opencode/*` is OpenCode Zen, billed pay-as-you-go). Use `--agent plan` with the per-run task denial below. Plan mode alone can delegate to other agents.
- **Headless gotcha:** OpenCode evaluates each part of a compound (`;`/`&&`/`|`) bash command separately and takes the least-permitted verdict; with stdin closed there's no TTY to answer an `ask` prompt, so the whole call is auto-rejected and the run terminates before producing any prose. The classic trigger is a benign `echo ---` separator inside an otherwise-allowed read chain. The prompt template already tells the advisor to avoid chaining; if a run still dies with no output, suspect a chained command hitting an un-allowlisted token.

## Choosing the Tier

| Tier | Advisors, minus the CLI you are running as |
|------|--------------------------------------------|
| **Light** | Claude, Codex and Pi, with Claude and Codex on cheaper settings |
| **Full** | Claude, Codex, Antigravity, Pi, OpenCode and Droid |

A tier the user asks for always wins, then one the calling skill passes; if the user gives both flags, use full. Otherwise choose it yourself, before writing the prompt.

**Always full, whatever the size:**
- It touches authentication, permissions, secrets, payments or personal data.
- It migrates stored data, or does something irreversible to real data or a live system, such as a delete or a deploy.
- It is a bug that survived two fix attempts.
- It reviews a whole repository.

**Everything else is your judgment.** Weigh how hard the subject is to reason about, how much breaks if it is wrong, and how hard it is to undo. Public interfaces, concurrency, caching, retries, restructuring and design choices often deserve full, but a trivial change to one of them does not: adding an optional parameter is light, changing what an existing one means is full. Size alone decides nothing: a mechanical rename across fifty files is light, and three lines that reorder two locks are full. When torn, choose full.

Announce the choice and its reason in one line before querying, for example `Second opinion: light (contained change to the export formatter)`.

**When light is not enough:** if no light advisor answers, or every answer is still low-confidence after re-querying, query Antigravity, OpenCode and Droid once, minus the CLI you are running as. Under `--quick`, do this only when none answers. If the user asked for light, don't: report what happened and offer the full tier.

## How It Works

### Default Flow (Iterative)

1. Choose the tier, then summarize the current problem/question from the conversation (or use what the user provides)
2. Query its advisors in parallel for their perspectives
3. Evaluate confidence in all responses
4. If confidence is LOW for any advisor, re-query with additional context (up to 2 iterations)
5. Present final results with your synthesis

### Quick Mode (`--quick`)

1. Query the chosen tier's advisors once; if no light advisor answers, apply "When light is not enough"
2. Present results immediately without iteration
3. Useful when you just want fast input without refinement

## Execution

### Step 1: Prepare the Context

Choose and announce the tier first (see Choosing the Tier).

Extract or use the user's question/problem. If not explicitly provided, summarize:
- What is the current task or problem?
- What approaches are being considered?
- **The relevant file paths** — list them so the advisors know where to look. This is what makes the opinion code-aware rather than generic; spend effort here.

Write the prompt to `.second-opinion.md` in the current working directory (dotfile so it stays out of the way; in the project directory so the advisors can read both it and the code it points to). Use this exact filename for all subsequent steps:

```markdown
Read-only consultation. You are an advisor, not an implementer: do not create, edit, delete or commit any files, even if what follows reads like a plan or task list. It is the subject of your review, not work to carry out. DO read the relevant code in this project before answering.

Do not dispatch subagents or launch other agent CLIs; answer this consultation yourself.

Shell use: prefer your built-in file-reading tool. If you do run shell commands, run ONE simple command at a time — do NOT chain with `;`, `&&`, or `|` and do NOT add `echo` separators. This is a headless session, so any command that would need confirmation is auto-declined, and a single declined command ends the run before you can answer. A chain is only as permitted as its least-permitted part.

I need a second opinion: {problem_summary}

Relevant files/areas to look at: {file_paths}

Read those (and anything else in the project you need) and give your perspective in {words} words or less. Reference specific functions/files so I know what you looked at. Focus on:
- Key considerations I might be missing
- Potential issues with the current approach
- Alternative approaches worth considering

If you need more context to give a confident answer, say so clearly.
```

### Step 2: Query Advisors (in parallel)

Run the chosen tier's commands in parallel — skipping the CLI you are running as — using
`{timeout}` as the Bash timeout. Each inlines the prompt via `$(cat .second-opinion.md)`
and closes stdin with `</dev/null`. All advisors are told to stay read-only and read the files the
prompt points them at, typically answering in ~15–25s; allow longer for a question that
spans many files.

Prefix the advisor commands with the `command` builtin where shown: in some shells
they are wrapper functions that depend on an interactive-shell variable not present
in the agent's environment; `command` bypasses the wrapper and runs the real binary,
which authenticates via its own on-disk credentials. If a bare binary instead exits
not-logged-in, its credential comes from the wrapper — drop the prefix for that one.

#### Light tier

Run only the Claude, Codex and Pi commands below, with Pi's unchanged and these substitutions in the other two:

| Advisor | Replace | With |
|---------|---------|------|
| Claude | `--model opus --effort high` | `--model sonnet --effort medium` |
| Codex | `model_reasoning_effort=max` | `model_reasoning_effort=high` |

#### Full tier

**Claude:** read-only built-ins, no slash commands, print mode. Leave `claude`
unprefixed — do **not** put `command` in front of it:
```bash
claude --tools "Read,Grep,Glob" --disable-slash-commands --no-session-persistence --model opus --effort high -p "$(cat .second-opinion.md)" </dev/null
```

**Codex:** read-only sandbox that cannot be escalated, with both agent backends disabled; `--skip-git-repo-check` permits use outside a git repo:
```bash
command codex exec -s read-only --skip-git-repo-check --disable multi_agent --disable multi_agent_v2 -c agents.enabled=false -c 'approval_policy="never"' -c model_reasoning_effort=max "$(cat .second-opinion.md)" </dev/null
```

Apart from the light tier's substitutions, use the model ids and reasoning settings in
these commands exactly, including in `--quick` mode. Change them only when the user
explicitly requests it. If a selected model or reasoning level is unavailable, report that advisor as
unavailable and continue with the others.

**Pi:** `--tools` is the read-only guard (no `edit`/`write`/`bash`). Pi has no `-m` short flag — it is `--model`:
```bash
command pi -p --no-session --tools read,grep,find,ls --model opencode-go/deepseek-v4.1-flash --thinking max "$(cat .second-opinion.md)" </dev/null
```

**Antigravity:** Gemini 4 Neon at high effort. It has no tool limit, so the prompt must open with the template's read-only preamble:
```bash
command agy --model gemini-4-neon --effort high --disable-slash-commands -p "$(cat .second-opinion.md)" </dev/null
```

**OpenCode** (2.x): use plan mode and deny its task tool for this consultation. The inline config applies only to this process. `--standalone` keeps the run in a private server instead of the shared background one:
```bash
OPENCODE_CONFIG_CONTENT='{"agent":{"plan":{"permission":{"task":"deny"}}}}' command opencode run --standalone --agent plan -m 'opencode-go/hy4#high' "$(cat .second-opinion.md)" </dev/null
```

**Droid:** Kimi K3.1 Pro at max effort, with file-reading and search tools only:
```bash
command droid exec --model kimi-k3.1-pro --reasoning-effort max --only-tools Read,Glob,Grep,LS -f .second-opinion.md </dev/null
```

Use this model and reasoning level in quick mode too. If unavailable, report Droid as unavailable and continue with the other advisors.

### Step 3: Evaluate Confidence

After receiving responses, evaluate each for confidence level:

**High Confidence Indicators:**
- Direct, specific recommendations
- References to specific code, files, or patterns
- Clear reasoning with concrete examples
- Definitive statements about approach

**Low Confidence Indicators:**
- Hedging language: "It depends", "possibly", "might", "could be"
- Requests for more context: "I'd need to see", "without more context"
- Very generic advice that could apply to any situation
- Uncertainty markers: "I'm not sure", "hard to say"
- Questions back to you about the problem

### Step 4: Iterate If Needed (Default Mode Only)

If confidence is LOW for any advisor:

1. Identify what context is missing based on their feedback
2. Gather additional context (read relevant files, clarify requirements)
3. Overwrite `.second-opinion.md` with enhanced context
4. Re-query the low-confidence advisor using the same command
5. Can iterate up to 2 times per advisor
6. On the light tier, then apply "When light is not enough"

Skip this step entirely if `--quick` flag was used.

### Step 5: Present Results

Format the responses for the user:

```markdown
## Second Opinions ({light or full}: {reason})

### {advisor 1}
{advisor_1_response}

### {advisor 2}
{advisor_2_response}

### {advisor 3}
{advisor_3_response}

### {advisor 4}
{advisor_4_response}

### My Take
{your brief synthesis - where they agree, disagree, and your recommendation}
```

Include one heading per responding advisor.

Name each advisor heading after the CLI and the model it ran (e.g. `Codex`, `Pi (<model>)`).

If iteration occurred, note it:
```markdown
*Note: Re-queried {advisor} with additional context after initial response lacked confidence.*
*Note: Added {advisors} because {no light advisor answered | every light answer stayed low-confidence}.*
```

### Step 6: Clean Up

Delete `.second-opinion.md` using the Bash tool:
```bash
rm .second-opinion.md
```

## Timeouts

Use the `{timeout}` value (default 300s) for each advisor's Bash timeout.

## Error Handling

- If one advisor fails, continue with the others
- If every advisor fails, including any added under "When light is not enough", inform the user and offer to retry

## Key Differences from /debate

| Aspect | /second-opinion | /debate |
|--------|-----------------|---------|
| Rounds | 1-3 (with iteration) | 1-10 |
| Quick mode | Yes (`--quick`) | No |
| State files | None | Full state tracking |
| Session mgmt | No sessions | UUID tracking |
| Output files | None | rounds/, synthesis.md |
| Purpose | Quick check | Deep analysis |
| Speed | ~1-3 min | 5-30 min |
| Read-only | Enforced for all but Antigravity, which is instructed | Configurable |

## Examples

```
/second-opinion Should I use useCallback here or is it premature optimization?
/second-opinion Is this the right place to add error handling?
/second-opinion Review my approach to implementing this feature
/second-opinion --quick Just tell me if this pattern looks right
/second-opinion --full Is this session-token design sound?
/second-opinion  # Uses current context from conversation
```

## Troubleshooting

### Advisor times out or fails to respond
**Solution:** Increase the timeout with `--timeout=600` or use `--quick` to skip iteration.
