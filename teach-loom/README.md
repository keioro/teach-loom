# teach-loom

A fully local, multi-session learning coach as a portable **Agent Skill** (a folder with a `SKILL.md`).
It combines the learning principles of two projects into one workflow:

| From | Principles kept |
|---|---|
| **The /teach skill** (Matt Pocock, aihero.dev) | Mission first; one topic per workspace; state lives in files, not chat; don't trust the model's memory, so cite vetted sources in every lesson; storage strength over fluency; retrieval, spacing, interleaving; zone of proximal development; short lessons with one win; reference docs for what you return to; shared lesson assets; "wisdom" questions get pointed at a community; don't let the learner skip the quiz |
| **Concept Loom** (Zproger) | goal → knowledge frontier → learning map → one connection → check → transfer; observable-outcome goals; find the edge of understanding first; slip vs gap vs misconception; learner approves a minimal dependency path; connection loop (why now, anchor, explicit dependency, attempt, check, repair); free-form/transfer checks, not just one right pick; concealed-answer, shuffled checkpoints with `accurate / needs-repair / knowledge-gap`; selective notes; saved route and exact resume point |

## What this version adds (gaps the two sources document in themselves)

- **A real knowledge-assessment step** (Phase 1) before any lesson.
- **Shuffled quizzes** via a local script; the correct answer is no longer predictably first. Option-length checks catch "longest answer is right".
- **Spaced-review scheduling** (Leitner boxes) from plain-text learning records, so a new session opens with what is due.
- **Explicit exit criteria**: a done-when test, then a switch to practice/maintenance mode.
- **Offline by default**: `network: local-only` unless you allow the web; user-supplied materials come first; a labelled *scaffold mode* with a "To verify" list when nothing can be cited.
- **No server, no dependencies**: replaces Concept Loom's MCP bridge with one optional Python 3.8+ standard-library script. Everything also works by hand if scripts can't run.
- A **lesson linter** (`lint-lesson`) that flags uncited lessons.

## Install

Copy the `teach-loom` folder into your agent's skills folder. For Claude Code that is `~/.claude/skills/` (all projects) or `.claude/skills/` (one project). Other agents that read `SKILL.md` folders use their own skills directory; check its docs. If your agent has no skills support, paste `SKILL.md` into its custom-instructions/`AGENTS.md` and keep the folder next to it.

## Use

1. Make an empty folder for **one** topic, e.g. `~/learning/<topic>`, and open your agent there.
2. Say: *"Use teach-loom. I want to learn ___ so I can ___."* (or just "teach me ___").
3. Come back any time: *"next lesson"*, *"continue"*, *"review"*. The state is in the folder.

The helper script (optional):

```bash
python3 scripts/loom.py init          # create the workspace files
python3 scripts/loom.py status        # where am I, what's due
python3 scripts/loom.py due           # what to review
python3 scripts/loom.py frame < q.json   # shuffled quiz card
python3 scripts/loom.py assess TOKEN B --record my-concept
python3 scripts/loom.py record my-concept --result accurate --kind explain
python3 scripts/loom.py lint-lesson lessons/001-intro.md
```

## What lands in your folder

`MISSION.md`, `STATE.md`, `MAP.md`, `RESOURCES.md`, `NOTES.md`, `lessons/`, `reference/` (incl. `glossary.md`), `learning-records/`, `assets/lesson.css`, `.loom/` (scratch).
Plain Markdown; commit it, grep it, edit it.

## Local guarantees

No network calls from the script. No telemetry. No installs. The agent is instructed not to fetch anything unless `network: allowed` is in `NOTES.md`, and never to send your materials anywhere. (Your agent itself may still send the conversation to its model provider; that is outside this skill's control. For fully offline use, run an agent with a local model.)

## Honest limitations

- A skill guides a model; it cannot force compliance. Weaker models may skip steps.
- Free-form answers are graded by the model against a rubric, not by code.
- The quiz key is on disk and the quiz JSON is visible in the tool call: this is a discipline aid, not a proctor.
- Review dates are shown when a session starts; nothing reminds you to come back.
- A model teaching without sources can be wrong. In scaffold mode everything is marked `[unverified]`; check the "To verify" list. Be especially careful with precise procedures and anything safety-relevant.
- Written from the published descriptions of the two sources (the /teach page and the Concept Loom README and docs), not by copying their code or prompts. I have tested `scripts/loom.py` directly; I have not run the skill inside every agent.

## Credits and licence

Ideas credit: Matt Pocock's /teach skill (aihero.dev/skills-teach) and Zproger's Concept Loom (github.com/Zproger/ConceptLoom, MIT). This folder is an independent rewrite, released under MIT (see `LICENSE`). Change the copyright line to yours if you redistribute.
