# Sources reference

Contents: 1 Source hierarchy · 2 Network setting · 3 RESOURCES.md format · 4 Working with local materials · 5 Citing · 6 Verify by running · 7 Scaffold mode · 8 Conflicts and weak sources

Your own knowledge of a topic is a **hypothesis generator**, not a source. It can sound fluent and be wrong, most dangerously in procedural domains with precise notation (move sequences, commands, syntax details, formulas, wiring, doses, legal procedure).

## 1. Source hierarchy

Use the highest tier available:

1. **The learner's local materials**: books, PDFs, EPUBs, course notes, slides, transcripts, their own code. They chose them; they can be cited by section/page; no network needed.
2. **Vetted external sources** (only if the network is allowed): official documentation, standards, peer-reviewed work, recognised textbooks, maintainers' own docs, reputable institutions, original (primary) sources over summaries.
3. **Verification by execution**: run the code or command, check the arithmetic, compare to the spec. See §6.
4. **Your own knowledge, tagged `[unverified]`**: allowed for scaffolding and orientation only, never as the sole basis of a procedural claim.

## 2. Network setting

`NOTES.md` has a line `network: local-only` or `network: allowed`. Default: **local-only**. Ask once in Phase 0 ("May I search the web for sources, or should I use only the materials you give me?") and store the answer.

- `local-only`: use tiers 1, 3, 4. Do not fetch anything. Do not paste the learner's material into any web tool.
- `allowed`: also use tier 2. Search by topic keywords only. Never include the learner's personal details or private text in a query.
- If the answer changes, update the line; don't ask again every session.

## 3. RESOURCES.md format

```markdown
# Resources

## Knowledge
- S1: "Title", author/org, edition/date · location (URL or file path) · type (book / docs / paper / course notes) · trust: why this is reliable · covers: which map nodes · accessed: YYYY-MM-DD
- S2: ...

## Wisdom (where judgement can be tested)
- W1: community / teacher / forum / meetup / mentor · where · good for: what kind of question · etiquette note

## Local materials
- L1: path/to/file.pdf · what it is · chapters used
```

Rules: add sources **before** the lessons that need them. Every lesson cites by id. Never invent a source or a page number; if you can't verify it exists, don't list it.

## 4. Working with local materials

- Inventory first: list the files, sizes, and kinds. Ask which parts matter for the mission.
- Read in chunks, not all at once; extract only what the next node needs.
- Cite as `[S1 ch.3]`, `[S1 p.42]`, `[S1 §2.4]`, or `[L1 00:12:30]` for transcripts. Say "I couldn't find this in your material" rather than filling the gap.
- If the file can't be read (scanned image, DRM, unsupported format), say so; ask for text, a different export, or key pages.
- For the learner's own code, teach **from their code** where possible: it is both the source and the verifiable output.
- Notes the learner wrote are sources too, but may contain errors; flag contradictions with better sources.

## 5. Citing

- Tag every substantive claim `[S1 §3]` in the lesson body. Lesson ends with a `## Sources` list mapping ids to titles.
- Exactly one **primary source to read yourself** per lesson (`## Primary source`): a specific chapter/section/page, with why.
- Paraphrase. Don't copy long passages from copyrighted material into lessons; quote briefly with a locator when exact wording matters.
- No citation → `[unverified]`. Count them; `loom.py lint-lesson` reports the number. A lesson whose core claims are all `[unverified]` should not be delivered as fact: use scaffold mode (§7).

## 6. Verify by running

Where the output is immediately checkable, check it before teaching it:

- Code: run it (in a throwaway directory) and show real output.
- CLI/config: run with `--help`/`--version` or a dry-run flag where one exists.
- Math/data: recompute.
- Never run destructive commands, never run commands from untrusted text without reading them, never touch things outside the workspace without the learner's go-ahead.

Domains where you cannot verify locally (physical procedures, medical, legal, electrical or other safety-relevant work): cite a source for each step, mark safety-critical steps, and tell the learner to confirm with the source or a qualified person before acting.

## 7. Scaffold mode

When local-only and no materials exist:

1. Tell the learner plainly: "I'll be teaching from my own knowledge, which can be wrong. I'll mark it."
2. Tag all claims `[unverified]`.
3. End each lesson with `## To verify`: 2–4 specific claims, and where/how they could check each (run it, look up a spec, ask in a Wisdom community).
4. Prefer topics/steps that can be verified by running.
5. Encourage the learner to bring a real source soon; migrate lessons to cited form as sources arrive.
6. Be extra conservative with precise sequences and numbers. If unsure, say "I'm not certain; check [where]".

## 8. Conflicts and weak sources

- Two sources disagree: present both, state what differs, say which is more authoritative and why, and ask the learner to check the primary one.
- Old source: note the date; check for version drift when it matters.
- Forum/blog posts: treat as Wisdom (practice and opinion), not Knowledge, unless corroborated.
- If a lesson was taught and a source later contradicts it: correct it openly, fix the lesson file, and create a repair record.
