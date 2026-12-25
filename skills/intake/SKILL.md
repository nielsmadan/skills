---
name: intake
description: Turn an idea or request into a Cadet task with a spec that someone else can build from. Talks it through with the user, runs only the checks it needs (`ideation`, `blind-spots`, `approaches`, a design skill), then shows the task and saves it once approved. Use when the user says "intake", "make this a task", "add this to cadet", "write this up as a task", "spec this out for later", or brings an idea to be built by another session. Do NOT use to build it now (use `chipshot` or `longshot`), or to change or close an existing task without new thinking (use `cadet` directly).
argument-hint: '[idea or request; blank = take it from the conversation]'
---

<!-- Generated from https://github.com/nielsmadan/agentic-coding — edits here are overwritten. -->

# Intake

Turn what the user wants into a task that a session without this conversation can build
from, without asking them again. The result is the task. Build nothing beyond a design prototype
the user agreed to.

## Who to ask

The user started this and is reading along, even where your instructions say that nobody
watches the session or that questions go to someone else. For this skill, that includes the
skills it calls: the user settles every decision here in the chat, so skip any step of theirs
that sends decisions to someone else or gets them ruled on without the user. Ask in plain
chat text, end the turn, and wait for the reply. Silence settles nothing.

If another agent or a scheduled job started this, nobody is there to ask. Use the session's
usual route for open questions, and save the task as noted, never as ready.

## Instructions

### 1. Look before asking

- Restate the idea in one or two sentences. Keep the user's own words; step 4 quotes them.
- **Find the project.** Use the Cadet project the user names. Otherwise run
  `cadet project which` in the repository. If it only falls back to the default project, say
  so in step 5 so the user can correct it.
- **Look for an existing task:** `cadet ls --all --project <id>`, then
  `cadet show --project <id> <key>` on the close ones. If one covers this, show it and ask
  whether to extend it or add a new one. To extend, merge into its sections instead of
  appending, keep its state and owner, show the result, then save it as step 5 describes.
- **Look for something that already does it:** the repository, its docs, and the `--help` of
  the tools involved. If it exists, say so and ask what is missing.
- **Decide where the change belongs,** which may be another repository than the current one.
  If a `placement` skill is available, go through it.

### 2. Pick the checks

| The idea is… | Run |
|---|---|
| small and clear: one obvious way, nothing left to decide | nothing; go to step 4 |
| open: the user does not know yet what to build or what the problem is | `ideation` |
| clear in its goal, with decisions missing | `blind-spots` |
| clear, with several real ways that differ in something costly to change | `approaches` |
| a change to an existing screen | `design-review` of that screen |
| a new or reworked screen the user wants to see first | `design-workbench explore`, once they agree that it writes prototype stories into the repository |

Take the lightest that settles it. Usually that is one or none. When decisions are missing and
there are also several real ways, run `blind-spots` first and give its result to `approaches`.
The design skills exist only in projects that include them; without them, ask about the screen
in step 3.

Name the check you picked and why in one line, and start it in the same turn. If the user
would rather skip it, go on without it.

### 3. Run them

Call the skill; do not imitate it. Pass on what is known and settled, and that the caller is
`intake`: it returns its result here and does not hand off to an implementation skill.

Afterwards ask only what the task still needs and you cannot look up, with a
recommendation for each. If no check ran and nothing is missing, ask nothing.

### 4. Write the spec

```markdown
## Outcome
<what is different for whom once this is done>

## Why
<the problem or the wish behind it; mark it if you inferred it>

> <the user's own words, quoted> (<date>)

## Where the change belongs
<repository and part; other projects it touches; what exists already>

## Decisions
- <decision> — <reason>. <the user's words, where they decided it>

## Limits
<what must not change, and what is left out>

## Done when
- <something a reader can check>

## Open
- <question that may stay open, and who or what answers it>
```

Drop a section that would be empty. For a small request, Outcome, the quote and Done when
are often enough. Mark what you assumed as an assumption, so it is not read as the user's
decision. Leave the implementation design to whoever builds it, apart from what was decided.

Split the work only where the parts can be finished and checked on their own. Give each part
its own task, and link a part that has to wait with
`cadet depends add --project <id> <later> <earlier>`.

### 5. Show it, then save

First look up the states with `cadet project state ls <id>`, and the fields that similar
tasks carry with `cadet show --project <id> <key> --json`. Follow what the repository's
`AGENTS.md` or `CLAUDE.md` says about owners and tags. Set no owner unless they or the user
name one.

Show each task as it will be saved: project, title, priority, fields and the full spec. Ask
in one message whether it is right, and whether it is **ready to start** or only **noted**.
If the project has no separate state for work that may start, begin the spec of a noted task
with the line `Noted only, not ready to start.`

Save after the user agrees, always through `cadet`, never by writing the task file:

1. Write the spec to a file.
2. Save it. If `cadet add --help` lists `--body-file`:
   - **A new task** goes into the project's initial state, with `--priority` and
     `--set <field>=<value>` where needed. The command prints the key:
     `cadet add --project <id> --literal "<title>" --body-file <spec file>`
   - **A task you extend** is not added again. This replaces its whole description, so read it
     again just before and merge in what changed:
     `cadet edit --project <id> <key> --body-file <spec file>`

   Otherwise that Cadet is older. Add a new task with the same command without `--body-file`;
   for a task you extend, read it again and merge, and add nothing. Then put the spec in with an
   editor script, which also replaces the whole description:

   ```bash
   spec=<path to the spec file>
   editor=$(mktemp) && cat > "$editor" <<'EOF' && chmod +x "$editor"
   #!/bin/sh
   { awk '{ print } /^---$/ && ++n == 2 { exit }' "$1"; echo; cat "$SPEC"; } > "$1.new" &&
     cat "$1.new" > "$1" && rm "$1.new"
   EOF
   SPEC="$spec" EDITOR="$editor" cadet edit --project <id> <key>
   rm "$editor"
   ```

   Run it as one shell call, without the indentation. If it says the backend does not support
   edit, show the spec in the chat and say that this project needs a newer Cadet.
3. Read it back with `cadet show --project <id> <key>`: with an editor, `cadet edit` can exit 0
   without having saved. Delete the spec file once the task holds it.
4. Leave the state of a task you extended alone. If a new task is ready to start and the
   project has a separate state for that, move it there with
   `cadet mv --project <id> <key> <state>`. Do this last: a ready task may be picked up at
   once. Otherwise leave it in the initial state and say so.

Finish with the key, title and state of each task. Do not start the work.

## Examples

### A small request

`intake the export button should remember the last folder`: no existing task, one obvious
way, nothing to decide. No check runs. The task has an outcome, the user's sentence and two
checks. The user says "ready", and it is saved and moved.

### An idea with decisions missing

`intake weekly summary by mail`: the goal is clear, but not who gets it or what counts as a
week. `blind-spots` settles three decisions in the chat. They go into the task with the
user's words, and the mail provider stays under Open.

### It already exists

`intake a flag to skip the cache`: `--help` lists `--no-cache`. Say so and ask what it does
not cover. No task is written unless something is missing.

## Troubleshooting

### `cadet` is missing or has no fitting project

Say which. Show the finished spec in the chat so nothing is lost, and let the user choose the
project or set one up. Do not create a project unasked.

### The project is on another machine and cannot be reached

Cadet refuses to write then. Keep the spec in the chat and say what has to be reachable.

### The user wants it built right away

Save the task first if they want one, then hand its key to `chipshot` or `longshot`.
