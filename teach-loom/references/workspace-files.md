# Workspace file formats

Contents: MISSION.md · STATE.md · MAP.md · RESOURCES.md · NOTES.md · lessons · reference · learning-records · .loom

General rules: plain UTF-8 Markdown. Read a file before editing it; the learner may have changed it. Don't delete learner-written content. Keep files small and scannable. Write as things happen.

## MISSION.md

```markdown
# Mission
- status: active            # draft | active | met | paused
- created: YYYY-MM-DD

## Why
So I can ___.

## Outcome (observable)
...

## Done when
A task the learner performs, with no hints: ...

## Constraints
Time per week, deadline, tools, accessibility needs.

## Materials
Books, courses, notes, code the learner owns.

## History
- YYYY-MM-DD: re-scoped from "..." to "..." because ...
```

## STATE.md

Rewritten at the end of every session (and when something important changes).

```markdown
# State
- updated: YYYY-MM-DD

## Resume point
Lesson 004 "...": step 5 (learner try). Next question to ask: "...".

## Route
(see MAP.md) current node: ...

## Secured
- concept-slug, concept-slug

## Shaky / in repair
- concept-slug: misconception about ...

## Gaps
- concept-slug

## Position tally (manual fallback only)
A:3 B:2 C:4 D:3
```

## MAP.md

```markdown
# Map
## Path
- [x] 1. variables
- [ ] 2. functions  (needs: 1)
- [ ] 3. HTTP request (needs: 2)
- [ ] 4. outcome: ___

```mermaid
flowchart LR
  A[variables] --> B[functions] --> C[HTTP request] --> D((outcome))
```

## Parking lot
- Question raised off-path: ... (date)
```

## RESOURCES.md

See `sources.md` §3.

## NOTES.md

Learner's teaching preferences and facts that shape teaching. Only what they said.

```markdown
# Notes
- network: local-only            # or: allowed
- format: markdown               # or: html
- prior knowledge: ...
- known gaps: ...
- preferences: short messages; examples before theory; ...
- corrections: "lesson 2 assumed X; I don't know X" (date)
```

## Lessons: `lessons/NNN-slug.md` (or `.html`)

Start from `assets/lesson-template.md`. Required sections: **Win**, **Why now**, **Try first**, **Idea**, **Try it**, **Check**, **Primary source**, **Sources**. Under ~1,500 words. Cite with `[S1 §3]`. Link sibling lessons and `reference/` files. For HTML, start from `assets/lesson-template.html` and link `../assets/lesson.css` (offline, no external resources).

## reference/

Compressed documents to return to: `glossary.md` (terms defined at first use), cheat sheets, algorithms, command tables. Cite sources the same way.

## learning-records/NNN or `<slug>.md`

One file per concept. `loom.py record` maintains the header; the history is append-only.

```markdown
# Index lookup

- slug: index-lookup
- status: learning            # new | learning | repair | gap | secured
- box: 1
- last_result: accurate       # accurate | needs-repair | knowledge-gap
- last_checked: 2026-11-28
- next_review: 2026-11-29
- kinds_passed: recall
- lesson: lessons/003-indexes.md

## History
- 2026-11-28 | recall | accurate | picked the index on email
```

Manual box intervals (days) after a success: box 1 → 1, 2 → 3, 3 → 7, 4 → 16, 5 → 35, 6 → 80. Miss → box −1 (repair) or 0 (gap), next review tomorrow. `secured` = box ≥ 2 and one of `explain / apply / transfer` passed.

## .loom/

`.loom/checkpoints/<token>.json`: single-use quiz keys. Scratch; safe to delete. Not meant for sharing; add to `.gitignore` (done by `init`).

## Sharing

The workspace is a plain folder. To share a course, commit everything except `.loom/` and `NOTES.md` if it holds private details. Lessons are self-contained files.
