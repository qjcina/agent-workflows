---
name: decision-record
description: Create, accept, reject, retire or check decision records (ADRs) - why a choice was made, which options were rejected and what it commits the project to. Checks the new decision against existing records, marks the ones it overrides as superseded or amended, and keeps links and the index consistent. Sets up the records directory on first use. Use when the user asks to write, add or record a decision or ADR, says a recorded decision has changed, was settled or no longer applies, or asks to check the records. Not for routine changes, and don't create records unprompted; at most suggest one.
argument-hint: "[topic or short description of the decision] | check"
---

# Decision record

Records keep the reasoning behind a choice after the conversation and experiments are gone.
Living docs say how things are now; records say why, and what was rejected.

**The repo's own rules win.** Where its instructions, template or existing records differ from the
defaults here (location, scope, naming, sections, statuses, link lines, index), follow the repo.

Steps 1-7 create a record. To change the status of an existing one or to check the whole set, do
step 1 and then go to the section for it below.

## 1. Find the repo's setup

1. Look for where the repo says records live (`AGENTS.md`, `CLAUDE.md`, `docs/`), then for a
   directory such as `docs/decision_records/`, `docs/decisions/`, `docs/adr/` or `doc/adr/`.
2. Read its rules, its template and its index. With no template, follow the existing records;
   with no records either, use [TEMPLATE.md](TEMPLATE.md) beside this skill.
3. Nothing found → do the first-time setup below, then continue.

### First-time setup

Propose this to the user and get a yes before creating anything:

- `docs/decision_records/README.md`: what belongs in a record in **this** repo (areas taken from
  its code and docs), what doesn't and where that goes instead, the rules under "Defaults", and
  an empty `## Records` index.
- `docs/decision_records/TEMPLATE.md`: a copy of the bundled template, only if the repo needs to
  change it. Otherwise leave it out, so the bundled one keeps applying.
- One line in the root `AGENTS.md` (or `CLAUDE.md` if that is where the instructions live), with
  the real index path: "Before changing an area, check the index in
  `docs/decision_records/README.md` and read the records that cover it."

Don't backfill old decisions unless the user asks, and then only from reasoning that is written
down somewhere. Reconstructed reasoning is invented history.

## 2. Check that it deserves a record

Write one when the choice is costly to reverse, was settled by an experiment, or looks odd enough
that someone could undo it by mistake. Values meant to be tuned, choices the code already explains
and anything with no real alternative belong in the code or living docs. If it doesn't qualify, say
so and where it fits better; the user decides.

## 3. Gather the decision

From the conversation and `$ARGUMENTS`, establish the problem, the options considered, what was
chosen and why, and what is still open. Ask for missing key facts, above all which option was
chosen and why. Never invent numbers, options or reasons: report measurements with the data they
came from, mark what wasn't measured as untested, and call a judgement call a judgement call.

## 4. Check the existing records

1. Read the whole index, then in full every record on the same or a neighbouring topic. Search the
   bodies of the rest for the new decision's key terms, since overrides often hide in the Decision
   or Consequences of a record on another topic. With about ten records or fewer, read them all.
2. Classify each one against the new decision:
   - **supersedes**: its decision no longer holds at all;
   - **amends**: only part of it is replaced; note the section;
   - **related**: depends on it, constrains it or settles one of its open questions;
   - **none**.
3. If a match is already superseded, follow its link and classify the record that replaced it.
4. If any existing record would change, show the list (record, relation, one-line reason) and get
   confirmation first. Superseding versus amending is the user's call.

## 5. Write the record

1. Number: highest ever used + 1. Numbers are never reused, so also check
   `git log --all --name-only --format= -- <records dir>` for deleted records.
2. Follow the template. Drop optional sections with nothing to say, empty link lines and all
   guidance comments.
3. Status is `accepted` if the user has made the decision, `proposed` if it is still open. A
   proposal overrides nothing yet: give it only `Related` links, and name in Context the records it
   would supersede or amend. Those links and status changes are made when it is accepted.
4. When it supersedes or amends a record, say in Context what changed since then.

## 6. Update the linked records and the index

Edit only the header of an existing record; its body stays as written.

| The new record | Edit in the old record |
|---|---|
| supersedes it | status → `superseded by NNN`, add `Superseded by` |
| amends it | status unchanged, add `Amended by` with the section |
| is related | add the new record to `Related` |

Append to a link line that already exists and never add the same link twice. Add the new record to
the index with a one-line summary of the choice, and mark superseded entries there. If living docs
(such as feature records) describe the old behaviour, link to a record that is now superseded, or
repeat reasoning the record now holds, list them for the user instead of editing them. List too
the feature records this decision shaped, which should gain a link to it.

## 7. Verify and report

Check that every header link resolves and has its counterpart in the other record, that
`superseded by NNN` statuses match their links, that no guidance comments are left, and that the
index lists every record.

Report the new file, each record changed and how, and any living docs to update. Don't commit
unless asked.

## Changing a record's status

Only the user settles a decision; don't infer it from the code having been written.

- **Accept a proposal**: status → `accepted`, date → today. A proposal's body may still be edited,
  so first bring Decision, the option verdicts and Open questions in line with what was agreed.
  Then do steps 4, 6 and 7 again, since other records may have changed since it was proposed.
- **Reject a proposal**: status → `rejected`, date → today, with the reason in Decision. Keep the
  file, so the same idea isn't proposed again without knowing why it failed.
- **Retire an accepted record**: when what it was about is gone and nothing replaces it, status →
  `retired (YYYY-MM-DD): <reason>`; its date and body stay. If another decision takes its place,
  write that record and supersede this one instead.

Mark rejected and retired records in the index.

## Checking the records

When asked to check, read every record and report without editing:

- what step 7 covers, for the whole set;
- proposals that look settled, and accepted records whose subject is gone from the code;
- accepted records that contradict each other, or that the code no longer follows (`file:line`).

Then offer the fixes. Which side of a contradiction is right is the user's call.

## Defaults

- One decision per file, `NNN_short_topic.md`: three digits, lowercase, underscores.
- Statuses: `proposed`, `accepted`, `rejected`, `superseded by NNN`,
  `retired (YYYY-MM-DD): <reason>`.
- An accepted record isn't rewritten when the decision changes; a new one supersedes or amends it.
- Links go both ways, as `[NNN: Title](NNN_short_topic.md)`.
- The index is the `## Records` list in the records directory's `README.md`:
  `- [NNN: Title](NNN_short_topic.md): the choice in one line.`
