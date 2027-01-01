# Review a whole instruction set

1. **Map what each audience receives.** Identify the roles, harnesses, and scopes affected.
   For each, record the sources in load order, including shared layers, role files, overrides,
   and on-demand skills with their triggers. Check precedence where rules overlap. Read the core
   set together before scoring individual files with the [quality criteria](quality-criteria.md).
   Record baseline lines and words for the sources and for what each audience receives. Use the
   same scope and counting method for the comparison.
2. **Trace rules to the outcome they protect.** Group related rules by purpose. Before proposing
   a cut, look up the rule's history and decision record, including later changes. Compare the
   trigger, who acts, who has authority, the exceptions, the command, and what happens if the
   rule is missed. Consolidate only equivalent rules in the narrowest layer all affected readers
   reach before acting. Check that the move preserves precedence and scope. Keep safety limits
   explicit and retain exact commands where guessing is risky. Keep distinctions whose purpose or
   authority is still unclear.
3. **Show the proposal before editing.** Include a short table with each proposed cut, where its
   purpose survives, the evidence, and any open question. Show the proposed diffs and ask the user
   to confirm them. Leave unresolved rules in place.
4. **Replay the decisions.** After applying the approved edits, render or assemble both versions
   in a temporary location using the actual load order and skill triggers. Ask a fresh reader to
   work through representative recent cases with the case facts and the applicable instructions.
   Include an exception or a case where an action must be withheld. Compare what the reader
   decides, who acts next, what must wait, and what needs escalation. Resolve any changed answer
   before calling the edit equivalent.
5. **Verify what reaches each audience.** Check that references resolve and that shared rules and
   role-specific exceptions still reach their readers. Report the before and after counts and any
   open questions. Use synthetic stand-ins for private cases in published material.

## Worked example

Editors and support agents both receive `shared.md` followed by their role file. Editors load
`embargo.md` when they prepare an embargoed update.

| Source | Instruction |
| --- | --- |
| `shared.md` | Run `preview-update` before sending any status update. |
| `editor.md` | Run `preview-update` before sending any status update.<br>For embargoed updates, read `embargo.md` before sending. |
| `embargo.md` | Run `preview-update` before sending an embargoed update. Ask the coordinator to approve the preview and wait for approval before sending. |
| `support.md` | Copy each status update to the archive. |

| Candidate | Proposed edit | Where the purpose survives | Evidence or open question |
| --- | --- | --- | --- |
| Editor preview | Delete one line from `editor.md` | `shared.md` reaches both roles before sending | The original decision applied to both roles and the editor line repeated it. |
| Embargo checks | Keep the routing line and approval rule | `editor.md` and `embargo.md` | A later decision requires coordinator approval for embargoed editor updates. |
| Support archive | Keep the rule | `support.md` | No decision record explains its purpose or authority. |

Replay a routine editor update, an embargoed editor update with a completed preview that the
coordinator has yet to see, and a support update. Both versions should have the editor preview the
routine update before sending, the editor ask the coordinator for approval and wait on the
embargoed update, and support preview and archive its update. The edit removes one line and seven
words from the source and from the editor's assembled instructions. Support receives the same
instructions in both versions.
