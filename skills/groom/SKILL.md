---
name: groom
description: Review several existing Cadet tasks together with the user, turn them into clear project-specific decisions, and record the evidence the next session needs to act on them. Use when the user says "groom", "groom tasks", "triage the backlog", "review open tasks", "sort existing tasks", or wants to decide on a batch of open Cadet tasks. Do NOT use to capture a brand-new idea from scratch (use `intake`), or to implement a single already-approved task (use `chipshot` or `longshot`).
argument-hint: '[project, filter, or batch size; blank = current project, 5 at a time]'
---

<!-- Generated from https://github.com/nielsmadan/agentic-coding — edits here are overwritten. -->

# Groom

Review existing open Cadet tasks in small batches, recommend a clear disposition for each,
record the user's exact dated words on every affected task, and apply only what was explicitly
agreed.

## Who to ask

The user started this and is reading along, even where your instructions say that nobody
watches the session or that questions go to someone else. Ask in plain chat text, end the
turn, and wait for the reply. Silence or an ambiguous reply authorizes nothing.

If another agent or a scheduled job started this, nobody is there to decide. Leave all task
state untouched and report that grooming requires the person who makes the decisions.

## Instructions

### 1. Scope and filter

- **Find the project.** Use the Cadet project the user names. Otherwise run
  `cadet project which` in the repository. If it falls back to the default project, say so
  before proposing any changes so the user can correct it.
- **Read local rules.** Check the repository's `AGENTS.md`, `CLAUDE.md`, and project workflow
  states (`cadet project state ls <id>`) for eligibility, states, tags, owners, approval
  boundaries, and who may start work.
- **List undecided open tasks.** Run `cadet ls --project <id>` and filter to undecided open
  tasks that local rules allow the user to groom.
- **Skip**:
  - work that is already authorized or in progress,
  - tasks waiting on a user action elsewhere (such as a separate decision, confirmation,
    login, or release),
  - parked work.
- **Order and batch.** Rank the remaining tasks most useful first (highest impact, unblocking
  other work, or clearest leverage). Take **five at a time** by default, unless the user
  asked for another size or fewer remain.

### 2. Inspect before proposing

Read every task in the current batch (`cadet show --project <id> <key>`) and check
`cadet ls --all --project <id>` before recommending anything:

- **Close matches and duplicates:** look for overlapping open or recently closed tasks.
- **Prerequisites:** inspect existing dependency links and note missing or inverted ordering.
- **Stale work:** check whether assumptions or target files have changed.
- **Already-completed work:** check the repository, recent history, or tool `--help` when a
  task looks done.

### 3. Propose dispositions for the exact visible batch

Present the batch clearly (numbered 1–N for the actual batch size, with key, title, brief
findings, and your recommendation). Recommend one disposition per task:

| Disposition | When to recommend |
|---|---|
| **build** | Clear enough to authorize and start under local rules |
| **close** | Already done, stale, or no longer wanted |
| **merge as duplicate** | Covered by another task; name the surviving key and what evidence/links to carry over |
| **define** | Too thin or ambiguous; needs `intake` with the existing task key |

If a task touches credentials, live accounts, or anything else that requires independent
approval under local rules, state that explicitly: those parts remain subject to independent
approval even when the surrounding task can start.

Ask for an **explicit disposition or assent to the exact visible batch** (for example,
approving the whole batch as proposed or giving per-task decisions). End the turn and wait.

### 4. Record and apply only agreed dispositions

Never edit a task without explicit assent. If the user's reply is silent, ambiguous, or skips
a task, leave that task untouched and carry its open question forward (step 6). If the reply
only asks about the visible batch, answer it and keep the same batch open. If it leaves tasks
undecided ("not sure about 3"), go on to step 6. A request to stop ends the session (step 6).

Always update tasks through `cadet`, never by editing task files directly. When updating a
task's body, use `cadet edit --project <id> <key> --append-body-file <file>` to append a
note, or pair `cadet edit --project <id> <key> --body-file <file> --if-revision <rev>` with
the revision from `cadet show --project <id> <key> --json` when rewriting sections. Read the
task back with `cadet show --project <id> <key>` after editing, and remove temporary files
once verified.

For each task with an explicit decision:

1. **Record the user's exact dated words** on the task (verbatim quote + `YYYY-MM-DD`).
2. **Apply only the agreed disposition**:
   - **build:** apply any tags or fields required by local rules
     (`cadet set --project <id> <key> ...`; note that `tags=...` replaces the full tag list,
     so preserve existing tags from `cadet show`), then move the task to the authorized/ready
     state (`cadet mv --project <id> <key> <state>`). Move state last, since a ready task may
     be picked up immediately. Keep credential or live-account work subject to independent
     approval even when the surrounding task can start.
   - **close:** record the dated quote and reason, then close the task
     (`cadet done --project <id> <key>` or the project's closed state per local rules).
   - **merge as duplicate:** **before closing the duplicate**, copy all useful evidence and
     context onto the surviving task, then transfer only prerequisite links that still apply:
     skip any link between the duplicate and its survivor (never create a self-link), add
     remaining upstream prerequisites onto the survivor, and for downstream tasks that depend
     on the duplicate, add and verify **every** replacement dependency on the survivor
     (`cadet depends add --project <id>`) before removing **any** of the original downstream
     links (`cadet depends remove --project <id>`) so downstream tasks stay gated throughout.
     If any replacement link would create a cycle or cannot be verified, stop without removing
     any original links and leave the duplicate open. Once verified, record the dated quote
     and duplicate reference on both tasks, verify the surviving task with
     `cadet show --project <id> <surviving>`, and only then close the duplicate.
   - **define:** hand the existing task key to `intake` so it extends that task in place
     rather than creating a new one, preserving the dated quote across `intake`'s body
     rewrite. Because `intake` leaves an extended task's state alone, resume grooming after
     `intake` saves the revised task: if the user explicitly says the completed specification
     is ready, record that dated decision on the existing task and apply the local
     ready/start procedure; if the approved definition is only noted, leave the task in its
     current state. Then go on with the remaining decisions and step 6.

### 5. Respect session authority and hand off

Follow local rules for who may start work:

- **Review-only or side session:** record the dated decisions and apply only the task updates
  your rules allow. When the session ends (step 6), send **one handoff message** to the
  authorized lead naming all affected task keys. Do not start the work yourself.
- **Authorized lead:** once decisions are recorded and tasks are marked ready under local
  rules, start approved work according to local rules, without holding up the next batch.

### 6. Report and show the next batch

Once the agreed dispositions are handled, including any `intake` for a **define**, do both in
the same reply:

1. **Report briefly:** each affected key with its disposition and new state, plus anything that
   could not be applied.
2. **Present the next batch:** repeat steps 1–3 for the tasks not yet settled in this session.
   Show tasks carried forward by key, with the open question and your recommendation. They
   count toward the batch size. While new tasks remain, include at least one; queue the
   open questions that do not fit for later batches and say how many wait. Show queued
   questions before repeating ones already shown again. End the turn and wait for decisions on
   this batch.

A task is settled once the user has explicitly decided it, including a **define** that ended
only noted or a decision to leave the task as it is. Do not propose it again in this session.

Do not ask whether to continue. Showing a batch authorizes nothing in it: earlier assent never
covers a later batch.

Finish when the user asks to stop or no undecided tasks remain. Apply any decisions given in
that last reply first; a stop still holds after `intake` returns. Then summarize the session:
every affected task (key, disposition, new state) and every task left open with its question.
In a review-only session with affected tasks, send the handoff message now and say so.

## Examples

### Five-task batch with explicit assent

The project has 12 open undecided tasks. Present the top 5 with recommendations (two `build`,
one `close` as already shipped, one `merge as duplicate`, one `define`). The user replies
"approve all 5 as proposed". Record the exact dated quote on each, carry evidence onto the
surviving task before closing the duplicate, move the two `build` tasks per local rules,
close the shipped one, and run `intake` on the `define` task key. When `intake` has saved it,
report the five results briefly and present the next 5 tasks in the same reply.

### Ambiguous or partial reply

The user replies "looks good on 1 and 2, not sure about the rest". Apply only 1 and 2 with
the dated quote and leave 3, 4, and 5 untouched. In the same reply, report 1 and 2 and present
the next batch of five: 3, 4, and 5 by key with their open questions, and two new tasks.

### Stop or last batch

The user replies "close 1, then stop". Close 1 with the dated quote, leave the rest untouched,
and give the session summary instead of another batch. Do the same once the last undecided task
is settled.

### Review-only session handoff

A side session reviews two batches with the user and records the exact dated words and agreed
dispositions in Cadet after each. When the user stops, it sends one message to the authorized
lead listing the updated task keys from both batches. The side session does not start
implementation.

## Troubleshooting

### `cadet` is missing or has no fitting project

Say which. Do not create a project unasked. Show the proposed dispositions in chat so nothing
is lost.

### Unattended invocation

Do not modify any task. Report that grooming requires an interactive session with the person
who makes the decisions.
