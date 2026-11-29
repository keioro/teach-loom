# Checkpoints reference

Contents: 1 Question types · 2 Writing good multiple choice · 3 Free-form rubrics · 4 `frame` / `assess` usage · 5 Manual fallback · 6 Mapping results to records · 7 What the tooling does not do

## 1. Question types

| Kind (record `--kind`) | Use for | Proves |
|---|---|---|
| `recall` | Cued or uncued retrieval of a fact/step | Weak: they know it right now |
| `discriminate` | Choose between close alternatives | Moderate: they can tell concepts apart |
| `predict` | "What will this output / happen?" | Moderate: they have a working mental model |
| `explain` | Free-form teach-back | Strong: free-form |
| `apply` | Do a task using the idea | Strong: free-form |
| `transfer` | Same idea, new surface | Strongest: free-form |

"Secured" requires at least one of `explain`, `apply`, `transfer` (see `method.md` §9).

## 2. Writing good multiple choice

- 3–4 options plus "I don't know yet" (the tool adds that).
- **Same length and grammar for all options** (within ~30% word count). The right answer must not be the longest, most specific, or only reasoned one.
- **Distractors come from real misconceptions** (things learners actually believe). Give each a `misconception` description; it is revealed after the attempt and drives repair.
- No "all/none of the above", no double negatives, no joke options.
- The stem should be answerable without seeing the options.
- **Don't choose the correct position yourself.** `loom.py frame` shuffles it. LLMs notoriously put the right answer first; the shuffle is the fix.
- One idea per question. Avoid trick questions: test understanding, not reading comprehension.

## 3. Free-form rubrics

Write the rubric **before** asking and keep it in the lesson (or the record note):

```
Question: Why does the second query run faster after adding the index?
Must include: (1) index avoids scanning every row, (2) lookup by key is logarithmic/direct
Common error: "because the table is smaller" (misconception)
```

Grade by counting must-haves. Result: all present → `accurate`; right idea with a wrong detail or one missing must-have → `needs-repair`; absent or "no idea" → `knowledge-gap`. Tell the learner what was present and what was missing, in that order.

## 4. `frame` / `assess` usage

`frame` reads a JSON question from stdin or `--file`, shuffles the options, saves the answer key under `.loom/checkpoints/<token>.json`, and prints the learner-visible card (no key, no rationale).

```bash
python3 scripts/loom.py frame <<'EOF'
{
  "concept": "Index lookup",
  "kind": "discriminate",
  "prompt": "A table has 1M rows. Which change makes `WHERE email = ?` fast?",
  "choices": [
    {"text": "Add an index on the email column", "correct": true,
     "why": "An index lets the database jump to matching rows instead of scanning all of them."},
    {"text": "Add an index on the id column instead", "misconception": "Any index speeds up any query."},
    {"text": "Select fewer columns in the query", "misconception": "Speed depends on how many columns are returned, not on rows examined."}
  ]
}
EOF
```

Show the learner the printed card verbatim and wait. Then:

```bash
python3 scripts/loom.py assess <token> B --record index-lookup
```

`assess` accepts a letter or `idk`; it reveals the verdict, the rationale, and the misconception behind a wrong pick; deletes the token (single use); and with `--record <slug>` writes the learning record in the same step. Results: correct → `accurate`; wrong → `needs-repair`; `idk` → `knowledge-gap`.

`frame` rejects questions with no/multiple correct options, fewer than 3 or more than 5 options, or duplicate options, and warns on length skew and "all of the above".

## 5. Manual fallback (no script or shell)

1. Write the options, then **place the correct one deliberately away from where you'd instinctively put it**: rotate positions across questions (A, C, B, D, …) and keep a running count in `STATE.md` so no letter dominates.
2. Equalise option lengths by rewriting, not by padding.
3. Show the question without the answer or rationale. Wait for the learner's answer. Then reveal verdict + rationale + misconception.
4. Record by editing `learning-records/<slug>.md` per `workspace-files.md`.

## 6. Mapping results to records

| Result | Meaning | Action |
|---|---|---|
| `accurate` | Correct and (for free-form) rubric met | Box up (unless already accurate today); next review later |
| `needs-repair` | Wrong belief or partial | Repair protocol now; re-check with a fresh item; review tomorrow |
| `knowledge-gap` | Didn't know | Teach, then re-check with a fresh item; review tomorrow |

## 7. What the tooling does not do

- It cannot hide the answer from someone who reads the tool call or the `.loom/` file. This is a discipline aid (shuffling, consistent grading, one-time tokens, bookkeeping), not an exam-proctoring tool.
- It does not grade free-form answers; that's your judgement against the rubric. Say so if the learner asks how reliable it is.
- It does not schedule reminders; it only tells you what's due when a session starts.
