---
name: comment-cleanup
description: Clean up code comments the agent added in the current change. Classify every added comment as an excuse (workaround / accepted issue / TODO / suppression), an explanation (how the code works) or docs (function/class docs), then fix minor excuses in code, surface the rest to the user, delete explanations the code doesn't need, and align docs with the repo's doc-comment pattern. Use after finishing code changes and before handing over to the user, when the devflow comment-cleanup Stop hook asks for it, and as the first step of devflow:review-loop.
---

# Comment cleanup

Scope: **only comments added or modified by this change** - added lines (`+`) in the diff,
including whole new files. Never touch pre-existing comments, generated code or vendored/third-party code
(if generated output is wrong, fix the generator or template instead, when it's part of this repo).

Determine the diff per touched repo: files edited in this session, or when called from
review-loop, `git diff <base>` + untracked files. Reread the current file content before editing.

## 1. Collect

From the added lines, collect every comment: line/block comments, trailing comments, doc comments
(`/** */`, `///`, `/// <summary>`, Python docstrings, JS/TS/JSX comments, shell/YAML/CMake `#`, HTML/Markdown `<!-- -->`),
and suppressions (`// NOLINT`, `#pragma warning disable`, `// eslint-disable`, `# type: ignore`,
`[SuppressMessage]`, `#if 0`). Also commented-out code.

## 2. Classify

| Class | What it looks like | Action |
|---|---|---|
| **Excuse** | Workaround, known limitation, accepted issue, `TODO`/`FIXME`/`HACK`, "for now", "temporarily", "should be fine", "ignore", "not ideal", "can't because…", suppressions, commented-out code, swallowed errors with a comment | Treat as an **issue to fix**, not a comment to keep (see 3). |
| **Explanation** | Describes *what/how* the code does: restates the code, narrates steps, describes the change ("added X", "now uses Y", "changed from…") | Delete. If the code is hard to follow without it, make the code self-explanatory instead (better name, extracted function/constant, clearer condition), then delete. Keep only a *why* that code cannot express: external API/library quirk, protocol or platform constraint, ticket reference for non-obvious behaviour - one short line. |
| **Docs** | Doc comment on a function/method/class/property/enum | Keep only if this repo documents comparable symbols (see 4). Rewrite to the repo's pattern; remove if it just repeats the signature. |

## 3. Excuses

- **Minor** (small, local, clearly in scope - e.g. missing null check, magic number, silenced
  warning with an easy real fix, leftover commented-out code, TODO you could just do): fix the code
  and remove the comment. Don't ask.
- **Not minor** (needs a design decision, touches another component/team, out of scope, risk
  trade-off, can't be verified here): don't fix silently and don't leave it as an unreported comment.
  Collect them and ask the user with one `AskUserQuestion` (≤4 questions; batch more as a list).
  Options per item, recommendation first: fix now / keep as tracked `TODO(<ticket>)` / accept and
  remove comment / other. When called from review-loop, hand them to review-loop as findings
  (`major`, `approach: yes` where a decision is needed) instead of asking separately.

## 4. Docs pattern

Find the dominant doc style by sampling existing (not newly added) doc comments: same file → same
directory → repo. Match it exactly: comment syntax (`/** @brief */` vs `///` vs `/// <summary>`),
tags (`@param`/`@return`/`<param>`), language, tense, capitalisation, line wrapping. If comparable
symbols in the area are undocumented, don't add docs to new ones unless they're public API.
Docs describe the contract (what, params, return, errors, threading), not the implementation.

## 5. Report

One short block to the user (or back to review-loop):
- counts: excuses fixed / excuses raised, explanations removed / kept, docs rewritten / removed
- the raised excuses with `file:line` and the decision needed
- any explanation kept, with the one-line reason

No per-comment walkthrough when nothing needs a decision.
