# Brief, report and hello formats

## Brief: `<work folder>/briefs/B-<n>.md`

A worker executes it without ever having seen the lead's conversation. A calling skill fills
the Rules and Items sections from its own ledger; the envelope stays as is.

For a dependency member, `Branch` is the dependency checkout's own branch, the `Base` line is
left out, and each item states the need (the call the lead will make, the behaviour it expects),
not the change inside the dependency.

```markdown
# Batch B-<n>: <one-line theme>

From: <lead session name> · Lead checkout: <absolute path> · Integration branch: <I>
Worker: <name> · Checkout: <absolute path> · Branch: <branch>
Chat: group:<chat> (or manual relay) · Lead: @<lead handle> · Worker: @<worker handle>
Base: <I> must contain <sha>. Run `crew sync` first.
Check command: <cmd> · Commit convention: <the repo's, e.g. feat/fix/chore, no scopes, no body>
Approach: <per-item loop | plan | longshot | dependency>
Report: <work folder>/reports/B-<n>.md, then post `@<lead handle> report <that path>` in the chat

## Rules
- If an item's premise does not match the code, stop that item and report it. Do not adapt it.
- Make the smallest change that does what the item asks. No renames, refactors, comment
  rewording, test moves or reformatting beyond it; report those as new items instead. Stay
  inside the item's Touches.
- Test through public behaviour. Confirm new tests actually ran: the count moved, or their
  names appear in the output.
- Read exit codes directly, never through a pipe.
- One commit per item; fold review fixes into the commit they belong to.
- Before reporting, `crew sync --rebase` and re-run the check command.
- Do not push. Do not touch <I> in the lead's checkout or any repo not named here.
<caller's own rules, e.g. risk flags with the instruction to stop on an unlisted one>

## Items
<each item verbatim from the caller's ledger: ID, what to do, where (path:line), Touches,
Depends, and how to verify it>
```

## Report: `<work folder>/reports/B-<n>.md`

```markdown
# Report B-<n> from <worker name>

Branch <branch> @ <sha>, rebased onto <I> @ <sha>.
Check after rebase: <command> → <summary line>, exit <code>

## Commits
| Commit | Subject | +/− | Item | Simpler alternative considered |
|---|---|---|---|---|
| a1b2c3d | fix: keep draft when sync fails | +24 −3 | ST-B2 | retry only, rejected: loses the draft offline |

## Stopped
- <ID> — <why: premise mismatch, rule tripped (which), blocking question> — <simplest alternative, if any>

## For the lead
<anything needed to verify: a manual step, a test that needs a device, a conflict resolved>
```

## Invite (a message, not a file)

Sent by the lead to a session the user named for the crew, by callboard dm when it has a handle:

```
crew invite from @<lead handle>: join as <name>, <lead | peers> mode, chat group:<chat>.
Run the crew skill's join: crew join <lead handle | lead checkout path> [--dependency] [--name <name>]
<one line on what the crew is working on, and this member's area or dependency>
```

## Hello (a chat post, not a file)

Posted in the crew chat, multi-line from stdin: `callboard group send <chat> < hello.txt`.

```
@<lead handle> crew hello from <name> (<harness>)
checkout <absolute path> · branch <branch> @ <sha>
check: <command> → <summary line>, exit <code>   (or: level with baseline <sha>, reused)
```
