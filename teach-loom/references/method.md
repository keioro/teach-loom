# Method reference

Contents: 1 Mission quality bar · 2 Frontier diagnostics · 3 The map · 4 Choosing the next lesson (ZPD) · 5 Knowledge phase vs skill phase · 6 The connection loop · 7 Repair protocol · 8 Transfer and teach-back · 9 Spacing and interleaving · 10 Exit criteria · 11 Why this works (and its limits)

## 1. Mission quality bar

A mission is good when a stranger could tell whether it was achieved.

| Weak | Strong |
|---|---|
| "Learn Docker" | "Deploy my Flask app in a container and diagnose a crash from the logs, within 6 weeks" |
| "Understand transactions" | "Choose the right isolation level for a small web app and justify it" |
| "Get better at guitar" | "Play the intro of song X cleanly at 80 bpm and change chords without stopping" |

Missions can be re-scoped; record the old version in `MISSION.md` under *History* instead of deleting it.

## 2. Frontier diagnostics

Goal: find the exact edge between secure knowledge and uncertainty, cheaply.

1. List the 4–8 prerequisite ideas the mission needs.
2. Order easy to hard. Start in the middle; move down after a miss, up after a hit.
3. Mix question types: one checkpoint, one "explain in your own words", one tiny task.
4. After each miss ask one follow-up: "What were you thinking?" Classify:
   - **Slip**: they can fix it unaided. Note, move on.
   - **Gap**: no knowledge. Becomes a map node.
   - **Misconception**: confident and wrong. Becomes a map node placed **before** anything built on it.
5. Stop after two misses in a row on the same branch. Don't grind the learner down.
6. Save each result as a learning record (`kind: recall` or `explain`, whichever was used).

Never let the diagnostic feel like an exam. Frame it: "Two minutes to find where we start so I don't waste your time."

## 3. The map

```
known idea → necessary connection → new idea → practical outcome
```

- 4–9 nodes. If more, the mission is too big; split it.
- Every node has: one-line description, prerequisite(s), and a status (`todo / learning / secured`).
- Prefer a vertical slice (a thin path to a working outcome) over breadth.
- The learner approves the map. If they reject a node, ask why; it may be a missing prerequisite or a mission change.

Mermaid is fine for 5+ nodes; below that, draw:

```
[variables] → [functions] → [HTTP request] → [your API call works]
```

## 4. Choosing the next lesson (zone of proximal development)

Pick the node that satisfies all of:

1. On the path to the done-when test.
2. All prerequisites `secured` (or at worst `learning` with a recent accurate check).
3. Not already `secured`.
4. Learner can *plausibly* do the learn-try step with your help; if the frontier diagnostic suggests it would need two unknown ideas at once, split it or teach the prerequisite first.
5. Tie-break: the node that unlocks the most downstream nodes, or the one with a repair pending (misconceptions first).

Signals you aimed too high: blank stares, "I guess", answers that are guesses with confidence. Too low: instant correct answers with no hesitation. Adjust the next lesson, and record the correction in `NOTES.md` if it is a stable preference.

## 5. Knowledge phase vs skill phase

| | Knowledge phase (new idea) | Skill phase (use it fluently) |
|---|---|---|
| Aim | Understand | Retain and perform |
| Difficulty | Keep low: it consumes the working memory needed to understand | Raise it on purpose ("desirable difficulty") |
| Tools | Worked examples, anchors, diagrams, one idea per message, defined terms | Retrieval practice, spacing, interleaving, varied contexts, generate-before-reveal |
| Feedback | Immediate, explanatory | Tight loop: attempt, result, fix, re-attempt |

Rule of thumb: first exposure is easy and guided; every later encounter is harder and less guided.

## 6. The connection loop (one connection per lesson)

1. Why this is needed now (tie to mission).
2. Learner predicts/attempts (productive failure is fine).
3. Anchor in something secured.
4. Make the dependency explicit: "this works because of ___, which you secured in lesson 3".
5. Teach minimally; worked example; limits of the idea.
6. Learner performs a task.
7. Check (≥2 checks, ≥1 free-form or applied).
8. Repair if needed; re-check with a fresh item.
9. Save; cite one primary source to read.

## 7. Repair protocol

1. Ask them to explain their answer. Don't correct yet.
2. Find the faulty premise (the one wrong belief, not the whole topic).
3. Show a **contrast case**: a minimal example where their belief predicts X and reality gives Y.
4. Re-explain with a **different anchor** than before.
5. Re-check with a **fresh item** testing the same idea from a new angle.
6. Record: first result `needs-repair`/`knowledge-gap`, then the re-check result.
7. Still failing after two cycles → the prerequisite is missing. Step back one map node.

## 8. Transfer and teach-back

Use at least one per connection:

- **Teach-back**: "Explain it to someone who has never seen it." Rubric: 2–4 must-have points, plus one common error to listen for.
- **Near transfer**: same idea, new surface ("now with a different language/dataset/key").
- **Far transfer**: a task from the mission context.
- **Predict-then-run** (code/CLI/experiments): predict the output, then execute to verify.
- **Error-spotting**: show a flawed solution; ask what's wrong and why.

## 9. Spacing and interleaving

`loom.py record` uses a simple Leitner schedule: after successful checks the interval grows 1, 3, 7, 16, 35, 80 days; a miss drops the concept back one box (`needs-repair`) or to the start (`knowledge-gap`). Repeated successes on the **same day** don't advance the box; the point of spacing is that time passes.

A **secured** concept needs: box ≥ 2 **and** at least one free-form/applied success (`explain`, `transfer`, `apply`).

Warm-ups: 2–4 due items, **mixed across topics**, retrieval before any hint; hints and reveals only after the attempt. Keep them short; they are a ramp into the lesson, not the lesson.

If nothing is due, skip the warm-up; don't invent one.

## 10. Exit criteria

- All path nodes `secured` → run the done-when test as a real task (no hints). Pass → declare the mission met, stop creating lessons, offer **practice mode**: review-only sessions plus real projects, and a closing note in `MISSION.md`.
- Several lessons with no new secured concepts → pause and diagnose (wrong level? missing prerequisite? lost motivation?) instead of producing another lesson.
- Mission changed → re-run Phase 0 briefly, keep records that remain valid.

## 11. Why this works, and its limits

Principles used: retrieval practice, spacing, interleaving, generation before explanation, worked-example fading, dual coding (diagram + words), and a ZPD-guided sequence tied to a real goal. They improve long-term retention more reliably than re-reading or listening to explanations.

Limits worth stating to the learner when relevant: a language model can be wrong; free-form grading is the model's judgement, not a test; the schedule only works if the learner returns; and none of this replaces real practice or a human teacher for judgement-heavy skills.
