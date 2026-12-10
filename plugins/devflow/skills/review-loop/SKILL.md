---
name: review-loop
description: Code review of the current changes ("run code review", "review this", "review my changes", "get it reviewed", "/devflow:review-loop"). Spawns a fresh-context reviewer subagent that gets the issue/feature requirements plus the git diff and returns findings marked critical/major/minor; the main model fixes critical/major first, then minor, rebuts false positives, asks the user about approach/architecture changes, and sends the result back for another round (max 3). This is the default for any code review request. Use only when the user asks for a review, not automatically after every change.
---

# Review loop

A reviewer subagent with a **clean context** reviews the change against the requirement.
You (main model) own the fixes. The reviewer never edits files.

Keep the user-facing chat short: one line per round ("Round 1: 1 critical, 2 major, 3 minor - fixing"),
then a compact final summary. No walkthroughs.

## 0. Gather inputs

1. **Requirement** - what the change is supposed to do. In order of preference:
   - Issue key or number mentioned in the conversation or branch name (e.g. `PROJ-123`, `#42`) →
     fetch it with whatever tracker access is available (Jira/Linear MCP, `gh issue view`), take
     summary, description, acceptance criteria.
   - A plan / feature-preparation artifact / user description already in the conversation.
   - Otherwise ask the user in one short question. Do not invent requirements.
   Write it as `requirement.md` in the scratchpad: goal, acceptance criteria, constraints, and any
   decisions the user already made in this conversation (so the reviewer doesn't re-litigate them).
2. **Repos & base** - list every repo the change touches (a feature may span several). For each:
   - base = merge-base with the default branch (`git merge-base HEAD origin/HEAD`; if `origin/HEAD`
     is unset, use the repo's main branch). If the user names a base/commit range, use that.
   - diff = `git diff <base>` (committed + uncommitted) plus untracked files
     (`git ls-files --others --exclude-standard`, include their content as new-file diffs).
   - Skip generated output and vendored code unless the change is in the generator.
   Write all diffs to `diff.patch` in the scratchpad, with a `### repo: <path>` header per repo.
3. **Comment cleanup first** - run the `devflow:comment-cleanup` skill on the same diff before the first
   round, then regenerate `diff.patch`. Its non-minor excuses go into the triage below as findings.

## 1. Spawn the reviewer (round 1)

`Agent` with `subagent_type: "devflow:reviewer"`, description `"Review round 1"`, and a short
prompt with the inputs only - its review rules and output format are in its own definition:

```
Round 1.
Requirement: <scratchpad>/requirement.md
Diff: <scratchpad>/diff.patch
Repos: <repo paths>
```

Do not paste the diff into the prompt - give paths; the reviewer reads them and any repo file it
needs. It has read-only tools, so everything it needs must be in those files or the repos.
Note the agent's id/name: later rounds continue **the same reviewer** via `SendMessage`.
Wait for the completion notification; don't predict results.

## 2. Triage the findings

For each finding decide one of:

| Situation | Action |
|---|---|
| `approach: yes` (needs a different design, API/IDL change, architectural move, scope change) | **Ask the user** before touching it. Batch these into one `AskUserQuestion` (≤4 questions), each with the reviewer's suggestion and the current approach as options, your recommendation first. |
| critical / major, you agree | Fix now. |
| minor, you agree | Fix after all critical/major fixes are done. |
| You believe it's wrong (false positive, misread requirement, already handled elsewhere) | Don't fix. Write a rebuttal with evidence (`file:line`, requirement quote). |

Then:
- Apply fixes (critical → major → minor). Keep fixes minimal and in scope; don't refactor beyond what
  the finding asks.
- Build / run the relevant tests if the repo allows it in this environment (see AGENTS.md/CLAUDE.md for
  build and test commands). Report failures honestly; a failing build is itself a critical finding to fix.
- Run `devflow:comment-cleanup` again on the files you just changed (fixes often add excuse comments).
- Regenerate `diff.patch` (same base).

## 3. Next round (max 3 rounds total)

`SendMessage` to the same reviewer:

```
Round <N>. Updated diff: <path to diff.patch> (same base).
Responses to your findings:
- F1 fixed: <one line what changed>
- F2 rebutted: <reason + evidence>
- F3 user decision: <what the user chose>
Re-check each previous finding (resolved / not resolved / rebuttal accepted / rebuttal rejected)
and review only the code changed since the last round for new issues. Same output format.
```

Process the response with step 2. Escalation rules:
- Reviewer **rejects a rebuttal** on a critical/major → ask the user (show both arguments briefly).
- Reviewer rejects a rebuttal on a minor → don't loop on it; record it in the final summary.

**Stop** when no critical/major remain open and all agreed minors are fixed, or after round 3.
After round 3 hand over what is still open rather than looping further.

## 4. Final summary to the user

Short, chat-ready:
- Rounds run, and verdict (clean / open items).
- Table: `ID | sev | file:line | finding | outcome` (fixed / rebutted-accepted / user-decided / open).
- Open items and unresolved disputes first, each in one line, with what decision is needed.
- Build/test status (ran + result, or not run and why).

Don't commit unless the user asks.
