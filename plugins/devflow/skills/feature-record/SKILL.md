---
name: feature-record
description: Create, update or check the doc for a single feature or subsystem - what it does, how it works at a high level, its key files and limits, with links to the decision records behind it. Updates the doc that already covers the feature instead of adding a second one. Use when the user asks to document a feature, write or update a feature record or feature doc, check whether such a doc still matches the code, or handle the doc of a renamed or removed feature. Not for recording why a choice was made (use devflow:decision-record), nor for a question about how something works that only needs an answer in chat. Also use it when the repo's instructions require a record for the change, such as a new feature; otherwise don't create records unprompted, at most suggest one.
argument-hint: "[feature or subsystem] [check]"
---

# Feature record

A feature record says how one feature works **now**. It is a living doc: it is edited in place when
the feature changes, for as long as the feature exists. Why a choice was made, and what was
rejected, belongs in a decision record, which this doc links to.

Write for a person who is new to the feature; agents read the same text.

**The repo's own rules win.** Where its instructions, template or existing docs differ from the
defaults here (location, naming, sections, language), follow the repo.

## 1. Set the scope

One feature per doc: something a user of the product would name, or one code subsystem. If it
can't be explained in one or two pages, propose a split and let the user choose. If `$ARGUMENTS`
and the conversation don't say which feature, ask.

## 2. Find the doc that already covers it

Search the repo's docs for the feature: `docs/`, design docs, and `README.md`/`AGENTS.md` files in
the code folders involved.

- **One covers it** → update that doc in its own structure and level of detail. Don't create a
  second one and don't restructure or shorten it unless asked.
- **It is only mentioned in passing** → create a record and link to what is already explained
  elsewhere instead of repeating it.
- **Nothing covers it** → create a record where the repo keeps such docs, named the way those are,
  otherwise as `docs/features/NNN_short_topic.md`: three digits, lowercase, underscores, the same
  as decision records. The number is the highest ever used + 1 and is never reused, so also check
  `git log --all --name-only --format= -- <features dir>` for deleted ones.

## 3. Read the code

Follow the feature from its entry points to its effects, and read its tests. The code is the
source of truth: comments, existing docs and the conversation are leads to verify. Every statement
in the record must be backed by code you read. Leave out what you can't confirm, or ask.

## 4. Write it

Use [TEMPLATE.md](TEMPLATE.md) beside this skill unless the repo has its own. Remove its guidance
comments.

- Stay high level: the idea, the main flow and the parts involved. Leave out function-by-function
  walkthroughs and anything a reader gets faster from the code.
- Name files and key types, not line numbers. Give a constant's name rather than its value, unless
  the value is needed to understand the feature.
- Add a Mermaid diagram only when a flow or set of states is hard to follow in text.
- Describe the present. No change history, plans or "now uses".

## 5. Link the decisions

Look for decision records (the index first, then a search for the feature's key terms) and link
those that shaped the feature, each with the choice in one line. Link the current record, not a
superseded one.

When the code shows a deliberate choice with no record, don't guess the reason in the doc. List it
in the report as a candidate for `devflow:decision-record`. Don't create the record yourself.

## 6. Make it findable

- Add a new doc to the docs index. If the repo has none, use a `README.md` in the folder with the
  records, created with the first one, and list them in number order under `## Records`:
  `- [NNN: Feature](NNN_short_topic.md): short summary.` A doc kept beside the code needs an entry
  only if the repo lists such docs.
- The summary is one or two sentences saying what the feature does and what it covers, so a reader
  can tell from the index alone whether to open the doc. Leave out how it works. Update it when the
  feature's purpose or scope changes.
- If the repo's instructions (`AGENTS.md`, or `CLAUDE.md` if they live there) don't yet say to read
  a feature's doc before changing it and to update it in the same commit, propose the missing part
  and add it only after a yes. With the real index path: "Before changing a feature, check the
  index in `docs/features/README.md` and read its doc; update it in the same commit."

## 7. Verify

Before reporting, check the finished doc: every link resolves, every named file and type exists, no
guidance comments or empty sections are left, no linked decision is superseded or retired, and the
index entry is there with a summary that still fits.

## Renamed or removed features

- **Renamed** → rename the doc and its title, keeping its number, then update the
  index and every link to it, except in the body of a decision record; list those instead.
- **Removed** → confirm in the code that it is gone, show the user the doc and the links to it, and
  delete it, its index entry and those links after a yes. If the doc also covers something that
  remains, remove only the feature's part. List decision records that only concerned this feature
  as candidates to retire with `devflow:decision-record`.

## Checking an existing doc

When asked to check a doc, or before updating one, compare each statement with the code: named
files and types exist, the flow matches, limits still hold, links resolve and no linked decision
is superseded or retired.

- **Asked only to check** → report mismatches with the doc's statement and the code that
  contradicts it (`file:line`). Don't edit.
- **Asked to update** → fix them. If the code looks wrong rather than the doc, report it instead
  of documenting a bug as intended behaviour.

## Report

Keep it short: the file created or updated, mismatches found, candidate decision records, and
anything you couldn't confirm. Don't commit unless asked.
