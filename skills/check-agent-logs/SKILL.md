---
name: check-agent-logs
description: Search past Antigravity, Claude Code, Codex, Cursor CLI, Devin CLI, Droid, OpenCode, and Pi session logs to recover context from earlier work across the current project and sibling checkouts. Use when a bug, topic, or decision was handled in a previous session but its agent or checkout is unknown; when the user says "we fixed/discussed this before", "find the session where", "recover prior context", "check agent logs", "check Claude projects", "search past sessions/transcripts", or "which checkout was that in". Do not use for aggregate failure-pattern analysis; use review-logs for that.
---

<!-- Generated from https://github.com/nielsmadan/agentic-coding — edits here are overwritten. -->

# Check Agent Logs

Recover prior context by searching stored agent transcripts with the
[`slimetrail`](https://github.com/nielsmadan/slimetrail) CLI, reading the relevant
session, and continuing from its diagnosis or decision. If `slimetrail` is not on
`PATH`, tell the user it needs installing; do not fall back to grepping the stores.

## Instructions

### 1. Choose a query and agents

Use a distinctive string such as an error message, symbol, ticket ID, or unusual
phrase:

```bash
slimetrail search "QUERY" [--agent AGENTS] [-i] [-E] [-w]
slimetrail search "QUERY" --agent antigravity,opencode
```

- Matching is a **literal substring with smart case**: a query with an uppercase
  letter is case-sensitive. Pass `-i` for case-insensitive, `-E` for a Rust regex
  (no look-around or backreferences), `-w` for whole words. Put `--` before a query
  that starts with `-`.
- `--agent` accepts comma-separated or repeated values. Use `antigravity`,
  `claude`, `codex`, `cursor`, `devin`, `droid`, `opencode`, or `pi` to select
  harnesses. The default is `all`, or the agents named in `--session` refs.
  `--agent current` selects the harness running the skill from `AGENT_HARNESS`.
- `--scope siblings` is the default: the current checkout and its sibling
  directories. `--scope current` searches only the current checkout; `--scope all`
  searches every recorded project. `--cwd DIR` changes the reference directory.
- `--app NAME` searches session cwd values containing `NAME` and overrides scope.
- `--days N` limits the search to recently updated sessions.
- **`--kind message` is the highest-value filter.** Every entry is classified as
  `message` (what was said), `tool` (calls and their output), or `meta`
  (reasoning and summaries). Tool traffic dominates raw match counts, so search
  conversation first and widen to `--kind tool` only when hunting a command or
  a stack trace.
- Text output lists the newest sessions first, each with its ref, title, cwd, last
  update, match count, score and snippets. `--sort score` ranks by weighted
  relevance (title 5, message 3, meta 2, tool 1) instead. `-l` prints only refs.
- `--format json` emits a versioned envelope; prefer it when a script or another
  agent consumes the output.

Run `slimetrail search --help` for result-limit, snippet and context controls.

**Search coverage may be compact.** By default slimetrail does not search reasoning
and searches only the last 2 KB of each tool result; such searches print a
`search_coverage` or `coverage_excluded` notice. When a command's output or a
stack trace should exist but does not match, tell the user that
`slimetrail index --coverage full` makes all of it searchable (a slow rebuild of a
large index) rather than concluding it is absent.

### 2. Read the candidate

Read the most likely session by the ref the search printed:

```bash
slimetrail read AGENT:SESSION_ID [--mode lite|full|log]
```

`--mode lite` is the default and prints conversation only; `full` adds reasoning
and summaries, `log` adds all tool traffic. Claude's progress updates (the short
status lines it shows while working) are stored as reasoning, so they appear only
from `full` up. The text output is the transcript alone; the session's cwd, branch
and title are in the search result, or in `--format json`.

Sessions reach hundreds of thousands of characters, so reads are capped at
`--max-chars` (200000 by default). A truncated page says on stderr:

```
Transcript truncated; continue with --offset 200000
```

Continue with that `--offset` in the same mode rather than re-reading, and stay in
`lite` unless the answer is genuinely in the tool output: `log` is often several
times larger.

**For one specific answer, distill instead of reading.** When the question is
narrow (what was the fix, what was decided, why something was rejected) and
`distill` is on PATH, pipe the whole transcript through it. A model on the GX10
reads the session and only its answer enters your context; a 200k-char session
came back in about 25 seconds.

```bash
slimetrail read AGENT:SESSION_ID --max-chars 700000 \
  | tee "${TMPDIR:-/tmp}/session-ID.txt" \
  | distill "What did this session conclude about TOPIC? Quote the decisive sentences verbatim."
```

The answer can paraphrase while looking like a quote. Before acting on a
recovered command, path, or fix, grep the saved file for the quoted sentence and
read around it; delete the saved copy once you have what you need. `NO_RELEVANT_CONTENT` means this session is not the one: move to
the next candidate rather than re-asking in other words. Read the transcript
directly when you need the whole arc of the work rather than one answer.
`distill` treats piped input as private: the transcript goes only to the GX10,
never to a hosted model, and 700k chars is its limit (continue a longer session
with `--offset`). If it reports the GX10 unreachable or unconfigured, read the
transcript directly instead; never add `--public` to a transcript.

**Cursor transcripts are thinner than the others.** The Cursor CLI's transcript
holds prompts, replies and tool calls but no tool output, so `--mode log` and
`--kind tool` show what was run, never what it returned. Chats from the Cursor IDE
are not searched.

**Devin sessions come from its `sessions.db`,** read from a private snapshot so a
running Devin is undisturbed. Only the chain Devin kept is read; reverted turns are
excluded, and each subagent is its own child session, `devin:ID/AGENT`.

Read more than one when attribution is ambiguous. Trust the printed `cwd` over
encoded storage paths. Transcripts can contain secrets or PII; use them as
context without repeating sensitive values to the user or writing them elsewhere.

### 3. Apply the recovered context

Continue the task using the prior diagnosis, fix, or decision. Cite the session's
agent, title, and date when summarizing what was recovered.

### When sessions ran

`slimetrail timeline` lists sessions active in a window instead of searching. It
takes the same agent and scope selectors and no query:

```bash
slimetrail timeline --since 2026-11-02 [--until 2026-11-03] [--idle-minutes 30] --format json
```

Each session's `spans` split its activity wherever the log goes quiet for longer
than `--idle-minutes`; a span's `prompts` counts only human prompts, so a span with
none was driven by another session, a scheduled wake-up or a compaction.
`daily_active_minutes` merges overlapping sessions into one active total per day.
A bare `--until` date includes that whole day, and `--days N` can stand in for
`--since`. Times are UTC; `--time-zone` sets the zone for bare dates and the daily
totals. A `timeline_missing_timestamps` diagnostic only means some records carried
no timestamp; it marks the result incomplete but loses no session.

### 4. Widen only as needed

If nothing matches, try an alternate query, remove `--days`, use `--app NAME`,
then use `--scope all`; an empty siblings-scope result says so with a
`siblings_scope` notice. Do not make an aggregate claim when the search reports
itself incomplete (exit 1, `search incomplete` in text, `incomplete: true` in JSON).

## Examples

### Find a regression without knowing the agent

User: "The KeyboardShortcut crash is back; didn't we fix it before?"

1. Run `slimetrail search KeyboardShortcut --app juggler --kind message`.
2. Read the best hit with `slimetrail read codex:019...`.
3. Apply the recovered fix and cite that session.

### Search only the invoking harness

User: "Find the session where this agent discussed the schema migration."

Run `slimetrail search -i "schema migration" --agent current --scope all`.

## Troubleshooting

### `index_required`

The named agents have more unindexed history than a query builds inline, so their
newest sessions are missing or stale. Ask the user to run `slimetrail index`, which
can take minutes on a large backlog, then search again.

### `refresh_in_progress` or `coverage_rebuild_pending`

Another slimetrail process is refreshing, or a coverage change has not been rebuilt.
The result is usable but incomplete. Retry later for the first; for the second, ask
the user to run `slimetrail index`.

### `--agent current` fails

`AGENT_HARNESS` is unset or names an agent slimetrail does not read. Run through the
repository's normal agent wrapper, or name the agents explicitly with `--agent`.

### A store is unavailable

Diagnostics on stderr name the agent and store. Narrow `--agent` only if the user
intends a narrower search; do not treat an incomplete empty result as proof that the
context never existed.

### Results are noisy

Use a more distinctive query, `--kind message`, `--days N`, or `--app NAME`. The
current session may match because it contains the user's search phrase; prefer an
older result whose title and snippets describe the actual prior work.
