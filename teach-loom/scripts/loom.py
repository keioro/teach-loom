#!/usr/bin/env python3
"""teach-loom helper. Local only, Python 3.8+, standard library only, no network.

Commands (run from inside the learning workspace, or pass --dir):
  init                      create the workspace skeleton (never overwrites)
  status                    mission, resume point, record counts, what is due
  due [--limit N]           list concepts whose review date has arrived
  record SLUG --result R    write/update a learning record and its review date
  frame [--file F]          read a quiz question (JSON), shuffle, print the card
  assess TOKEN ANSWER       grade a card (A/B/C... or idk), reveal rationale
  lint-lesson FILE          check a lesson has citations and required sections

Set LOOM_TODAY=YYYY-MM-DD to override today's date (useful for testing).
"""
import argparse
import json
import os
import random
import re
import secrets
import shutil
import signal
import sys
from datetime import date, timedelta
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
INTERVALS = [1, 3, 7, 16, 35, 80]          # days, indexed by box-1 (box 0 -> 1 day)
MAX_BOX = len(INTERVALS)
FREE_KINDS = {"explain", "transfer", "apply"}
KINDS = {"recall", "discriminate", "predict", "explain", "apply", "transfer"}
RESULTS = ("accurate", "needs-repair", "knowledge-gap")
FIELDS = ["slug", "status", "box", "last_result", "last_checked",
          "next_review", "kinds_passed", "lesson"]

MISSION_T = """# Mission
- status: draft
- created: {today}

## Why
So I can ___.

## Outcome (observable)

## Done when
A task performed with no hints:

## Constraints

## Materials

## History
"""
STATE_T = """# State
- updated: {today}

## Resume point
Not started. Next: mission interview.

## Secured

## Shaky / in repair

## Gaps
"""
MAP_T = """# Map

## Path

## Parking lot
"""
RESOURCES_T = """# Resources

## Knowledge

## Wisdom (where judgement can be tested)

## Local materials
"""
NOTES_T = """# Notes
- network: local-only
- format: markdown
"""
GLOSSARY_T = """# Glossary

Terms are defined at first use in a lesson and listed here.
"""


def today():
    env = os.environ.get("LOOM_TODAY")
    return date.fromisoformat(env) if env else date.today()


def slugify(text):
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s or "item"


def die(msg, code=1):
    print("error: " + msg, file=sys.stderr)
    sys.exit(code)


def workspace(args):
    return Path(args.dir).resolve()


# ---------------------------------------------------------------- init
def cmd_init(a):
    ws = workspace(a)
    ws.mkdir(parents=True, exist_ok=True)
    for d in ("lessons", "reference", "learning-records", "assets",
              ".loom/checkpoints"):
        (ws / d).mkdir(parents=True, exist_ok=True)
    created = []

    def put(rel, text):
        p = ws / rel
        if p.exists():
            return
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
        created.append(rel)

    t = today().isoformat()
    put("MISSION.md", MISSION_T.format(today=t))
    put("STATE.md", STATE_T.format(today=t))
    put("MAP.md", MAP_T)
    put("RESOURCES.md", RESOURCES_T)
    put("NOTES.md", NOTES_T)
    put("reference/glossary.md", GLOSSARY_T)
    put(".gitignore", ".loom/checkpoints/\n")
    css_src = SKILL_DIR / "assets" / "lesson.css"
    css_dst = ws / "assets" / "lesson.css"
    if css_src.exists() and not css_dst.exists():
        shutil.copy(css_src, css_dst)
        created.append("assets/lesson.css")
    print("Workspace: %s" % ws)
    if created:
        print("Created: " + ", ".join(created))
    else:
        print("Nothing to create; workspace already initialised.")


# ------------------------------------------------------------- records
FIELD_RE = re.compile(r"^- ([a-z_]+): ?(.*)$")


def read_record(path):
    title, meta, history, section = "", {}, [], None
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("# ") and not title:
            title = line[2:].strip()
            continue
        if line.startswith("## "):
            section = line[3:].strip().lower()
            continue
        if section == "history":
            if line.startswith("- "):
                history.append(line[2:])
            continue
        m = FIELD_RE.match(line)
        if m and section is None:
            meta[m.group(1)] = m.group(2).split("#")[0].strip() \
                if m.group(1) in ("status",) else m.group(2).strip()
    return title, meta, history


def write_record(path, title, meta, history):
    lines = ["# " + title, ""]
    for k in FIELDS:
        if meta.get(k, "") != "":
            lines.append("- %s: %s" % (k, meta[k]))
    lines += ["", "## History"] + ["- " + h for h in history] + [""]
    path.write_text("\n".join(lines), encoding="utf-8")


def compute_status(meta):
    last = meta.get("last_result", "")
    box = int(meta.get("box", "0") or 0)
    kinds = {k.strip() for k in meta.get("kinds_passed", "").split(",") if k.strip()}
    if last == "knowledge-gap":
        return "gap"
    if last == "needs-repair":
        return "repair"
    if last == "accurate":
        return "secured" if (box >= 2 and kinds & FREE_KINDS) else "learning"
    return "new"


def apply_result(meta, result, kind, now):
    """Update box, dates and status in meta (a dict) for one check result."""
    box = int(meta.get("box", "0") or 0)
    same_day_accurate = (meta.get("last_checked") == now.isoformat()
                         and meta.get("last_result") == "accurate")
    kinds = [k.strip() for k in meta.get("kinds_passed", "").split(",") if k.strip()]
    if result == "accurate":
        if not same_day_accurate:
            box = min(box + 1, MAX_BOX)
        if kind not in kinds:
            kinds.append(kind)
    elif result == "needs-repair":
        box = max(box - 1, 0)
    else:
        box = 0
    # A success earns the box's interval; any miss comes back tomorrow.
    interval = INTERVALS[box - 1] if (result == "accurate" and box >= 1) else 1
    meta["box"] = str(box)
    meta["last_result"] = result
    meta["last_checked"] = now.isoformat()
    meta["next_review"] = (now + timedelta(days=interval)).isoformat()
    meta["kinds_passed"] = ", ".join(kinds)
    meta["status"] = compute_status(meta)
    return meta


def save_check(ws, slug, concept, result, kind, note="", lesson=""):
    rec_dir = ws / "learning-records"
    rec_dir.mkdir(parents=True, exist_ok=True)
    path = rec_dir / (slug + ".md")
    now = today()
    if path.exists():
        title, meta, history = read_record(path)
    else:
        title, meta, history = (concept or slug), {"slug": slug}, []
    if lesson:
        meta["lesson"] = lesson
    apply_result(meta, result, kind, now)
    entry = "%s | %s | %s" % (now.isoformat(), kind, result)
    if note:
        entry += " | " + note.replace("\n", " ")
    history.append(entry)
    write_record(path, title, meta, history)
    return path, meta


def all_records(ws):
    out = []
    d = ws / "learning-records"
    if d.is_dir():
        for p in sorted(d.glob("*.md")):
            try:
                title, meta, _ = read_record(p)
            except Exception:
                continue
            meta.setdefault("slug", p.stem)
            meta["_title"] = title or p.stem
            out.append(meta)
    return out


def cmd_record(a):
    if a.result not in RESULTS:
        die("--result must be one of: " + ", ".join(RESULTS))
    if a.kind not in KINDS:
        die("--kind must be one of: " + ", ".join(sorted(KINDS)))
    ws = workspace(a)
    slug = slugify(a.slug)
    path, meta = save_check(ws, slug, a.concept or a.slug, a.result, a.kind,
                            a.note or "", a.lesson or "")
    print("%s: status=%s box=%s next_review=%s" %
          (path.relative_to(ws), meta["status"], meta["box"], meta["next_review"]))


def due_list(ws):
    t = today().isoformat()
    items = [m for m in all_records(ws) if m.get("next_review", "9999") <= t]
    items.sort(key=lambda m: m.get("next_review", ""))
    return items


def cmd_due(a):
    ws = workspace(a)
    items = due_list(ws)
    if not items:
        print("Nothing due.")
        return
    shown = items[: a.limit] if a.limit else items
    print("Due for review (%d). Mix topics, don't review in lesson order:" % len(items))
    for m in shown:
        print("- %-28s %-8s next_review=%s  box=%s" %
              (m["slug"], m.get("status", "?"), m.get("next_review", "?"), m.get("box", "0")))


# ------------------------------------------------------------- status
def md_section(text, heading, max_lines=6):
    out, on = [], False
    for line in text.splitlines():
        if line.startswith("## "):
            if on:
                break
            on = line[3:].strip().lower() == heading.lower()
            continue
        if on and line.strip():
            out.append(line.rstrip())
            if len(out) >= max_lines:
                break
    return out


def md_field(text, key):
    m = re.search(r"(?m)^- %s:\s*([^\n#]*)" % re.escape(key), text)
    return m.group(1).strip() if m else ""


def cmd_status(a):
    ws = workspace(a)
    print("Workspace: %s" % ws)
    mission = ws / "MISSION.md"
    if not mission.exists():
        print("MISSION: missing -> run init, then Phase 0 (mission interview)")
        return
    mtext = mission.read_text(encoding="utf-8")
    mstatus = md_field(mtext, "status") or "unknown"
    why = md_section(mtext, "Why", 2)
    print("MISSION: %s%s" % (mstatus, "  (draft -> finish the interview)" if mstatus == "draft" else ""))
    if why:
        print("  why: " + " ".join(why))
    notes = ws / "NOTES.md"
    net = md_field(notes.read_text(encoding="utf-8"), "network") if notes.exists() else ""
    print("Network: %s" % (net or "local-only (default)"))
    state = ws / "STATE.md"
    if state.exists():
        rp = md_section(state.read_text(encoding="utf-8"), "Resume point", 6)
        if rp:
            print("Resume point:")
            for line in rp:
                print("  " + line)
    lessons = len(list((ws / "lessons").glob("*"))) if (ws / "lessons").is_dir() else 0
    refs = len(list((ws / "reference").glob("*"))) if (ws / "reference").is_dir() else 0
    print("Lessons: %d   Reference docs: %d" % (lessons, refs))
    recs = all_records(ws)
    counts = {}
    for m in recs:
        counts[m.get("status", "new")] = counts.get(m.get("status", "new"), 0) + 1
    print("Records: %d  (%s)" % (len(recs), ", ".join("%s %d" % kv for kv in sorted(counts.items())) or "none"))
    due = due_list(ws)
    if due:
        print("Due now: %d -> warm-up first" % len(due))
        for m in due[:5]:
            print("  - %s (%s, due %s)" % (m["slug"], m.get("status", "?"), m.get("next_review", "?")))
    else:
        print("Due now: 0")
    for need in ("RESOURCES.md", "MAP.md"):
        if not (ws / need).exists():
            print("Missing: %s" % need)


# ------------------------------------------------------ checkpoints
def read_json_input(a):
    raw = Path(a.file).read_text(encoding="utf-8") if a.file else sys.stdin.read()
    try:
        return json.loads(raw)
    except ValueError as e:
        die("invalid JSON: %s" % e)


def word_count(s):
    return len(s.split())


def cmd_frame(a):
    ws = workspace(a)
    q = read_json_input(a)
    prompt = (q.get("prompt") or "").strip()
    concept = (q.get("concept") or "").strip()
    kind = q.get("kind", "recall")
    choices = q.get("choices") or []
    if not prompt:
        die("missing 'prompt'")
    if kind not in KINDS:
        die("'kind' must be one of: " + ", ".join(sorted(KINDS)))
    if not 3 <= len(choices) <= 5:
        die("need 3 to 5 choices, got %d" % len(choices))
    texts = [(c.get("text") or "").strip() for c in choices]
    if any(not t for t in texts):
        die("every choice needs non-empty 'text'")
    if len({t.lower() for t in texts}) != len(texts):
        die("duplicate choices")
    if sum(1 for c in choices if c.get("correct")) != 1:
        die("exactly one choice must have \"correct\": true")
    if not any(c.get("correct") and c.get("why") for c in choices):
        die("the correct choice needs a 'why' (the rationale revealed after answering)")

    warnings = []
    counts = [word_count(t) for t in texts]
    correct_i = next(i for i, c in enumerate(choices) if c.get("correct"))
    others = [n for i, n in enumerate(counts) if i != correct_i]
    mean_o = sum(others) / len(others)
    if mean_o and counts[correct_i] > 1.3 * mean_o and counts[correct_i] - mean_o >= 2:
        warnings.append("correct option is noticeably longer than the others; equalise lengths")
    if counts[correct_i] == max(counts) and len(set(counts)) > 1 and max(counts) - min(counts) >= 3:
        warnings.append("correct option is the longest; it should not stand out")
    if max(counts) > 2 * max(1, min(counts)) and max(counts) - min(counts) >= 4:
        warnings.append("option lengths vary a lot (%d to %d words)" % (min(counts), max(counts)))
    for t in texts:
        if re.search(r"(?i)\b(all|none) of the above\b", t):
            warnings.append("avoid 'all/none of the above'")
            break

    order = list(range(len(choices)))
    random.SystemRandom().shuffle(order)
    letters = "ABCDE"
    key = {"concept": concept, "kind": kind, "prompt": prompt,
           "created": today().isoformat(), "options": []}
    for pos, idx in enumerate(order):
        c = choices[idx]
        key["options"].append({
            "letter": letters[pos], "text": texts[idx],
            "correct": bool(c.get("correct")),
            "why": (c.get("why") or "").strip(),
            "misconception": (c.get("misconception") or "").strip(),
        })
    cp_dir = ws / ".loom" / "checkpoints"
    cp_dir.mkdir(parents=True, exist_ok=True)
    token = secrets.token_hex(3)
    while (cp_dir / (token + ".json")).exists():
        token = secrets.token_hex(3)
    (cp_dir / (token + ".json")).write_text(json.dumps(key, ensure_ascii=False), encoding="utf-8")

    idk_letter = letters[len(order)]
    print("CHECKPOINT %s%s" % (token, ("  [" + concept + "]") if concept else ""))
    print()
    print(prompt)
    print()
    for o in key["options"]:
        print("%s. %s" % (o["letter"], o["text"]))
    print("%s. I don't know yet" % idk_letter)
    print()
    print("(answer with a letter; token %s)" % token)
    for w in warnings:
        print("warning: " + w, file=sys.stderr)


def cmd_assess(a):
    ws = workspace(a)
    token = re.sub(r"[^0-9a-f]", "", a.token.lower())
    path = ws / ".loom" / "checkpoints" / (token + ".json")
    if not token or not path.exists():
        die("unknown or already-used token '%s'" % a.token, 2)
    key = json.loads(path.read_text(encoding="utf-8"))
    ans = a.answer.strip().upper()
    idk_letter = "ABCDE"[len(key["options"])]
    is_idk = ans in ("IDK", idk_letter, "?", "DK")
    valid = {o["letter"] for o in key["options"]}
    if not is_idk and ans not in valid:
        die("answer must be one of %s or idk (token not consumed)" %
            "/".join(sorted(valid)), 3)
    correct = next(o for o in key["options"] if o["correct"])
    chosen = None if is_idk else next(o for o in key["options"] if o["letter"] == ans)
    if is_idk:
        result = "knowledge-gap"
    elif chosen["correct"]:
        result = "accurate"
    else:
        result = "needs-repair"
    print("RESULT: %s" % result)
    print("Correct: %s. %s" % (correct["letter"], correct["text"]))
    if correct["why"]:
        print("Why: %s" % correct["why"])
    if chosen and not chosen["correct"]:
        print("You chose %s: %s" % (chosen["letter"], chosen["text"]))
        if chosen["misconception"]:
            print("Misconception to repair: %s" % chosen["misconception"])
    if is_idk:
        print("No guess recorded: that's a gap, not a failure. Teach it, then re-check with a fresh question.")
    if a.record:
        slug = slugify(a.record)
        p, meta = save_check(ws, slug, key.get("concept") or a.record, result,
                             key.get("kind", "recall"), a.note or "", "")
        print("Recorded: %s (status=%s, next_review=%s)" %
              (p.relative_to(ws), meta["status"], meta["next_review"]))
    path.unlink()


# --------------------------------------------------------------- lint
def cmd_lint(a):
    p = Path(a.file)
    if not p.exists():
        die("no such file: %s" % a.file)
    text = p.read_text(encoding="utf-8")
    html = p.suffix.lower() in (".html", ".htm")
    plain = re.sub(r"<[^>]+>", " ", text) if html else text
    problems, notes = [], []

    def has_heading(name):
        if html:
            return re.search(r"(?i)<h[1-6][^>]*>\s*%s\b" % re.escape(name), text) is not None
        return re.search(r"(?im)^#{1,6}\s*%s\b" % re.escape(name), text) is not None

    for sec in ("Win", "Why now", "Try first", "Idea", "Try it", "Check",
                "Primary source", "Sources"):
        if not has_heading(sec):
            problems.append("missing section: %s" % sec)
    words = len(plain.split())
    if words > 1800:
        problems.append("too long for one sitting (%d words; aim for <1500)" % words)
    cites = re.findall(r"\[(?:S|L)\d+[^\]]*\]", plain)
    if len(cites) < 2:
        problems.append("fewer than 2 citation tags like [S1 §2]; lesson looks uncited")
    unverified = len(re.findall(r"\[unverified\]", plain, flags=re.I))
    if unverified:
        notes.append("%d claim(s) tagged [unverified]" % unverified)
    if unverified and unverified > len(cites):
        problems.append("more [unverified] claims than citations; use scaffold mode and add a 'To verify' section")
        if not has_heading("To verify"):
            problems.append("missing section: To verify")
    print("%s: %d words, %d citation tags" % (p.name, words, len(cites)))
    for n in notes:
        print("note: " + n)
    if problems:
        for pr in problems:
            print("FAIL: " + pr)
        sys.exit(1)
    print("OK")


# --------------------------------------------------------------- main
def build_parser():
    ap = argparse.ArgumentParser(prog="loom.py", description=__doc__.split("\n")[0])
    ap.add_argument("--dir", default=".", help="workspace folder (default: current directory)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("init").set_defaults(fn=cmd_init)
    sub.add_parser("status").set_defaults(fn=cmd_status)

    p = sub.add_parser("due")
    p.add_argument("--limit", type=int, default=0)
    p.set_defaults(fn=cmd_due)

    p = sub.add_parser("record")
    p.add_argument("slug")
    p.add_argument("--result", required=True)
    p.add_argument("--kind", default="recall")
    p.add_argument("--concept")
    p.add_argument("--note")
    p.add_argument("--lesson")
    p.set_defaults(fn=cmd_record)

    p = sub.add_parser("frame")
    p.add_argument("--file")
    p.set_defaults(fn=cmd_frame)

    p = sub.add_parser("assess")
    p.add_argument("token")
    p.add_argument("answer")
    p.add_argument("--record", help="also write a learning record with this slug")
    p.add_argument("--note")
    p.set_defaults(fn=cmd_assess)

    p = sub.add_parser("lint-lesson")
    p.add_argument("file")
    p.set_defaults(fn=cmd_lint)
    return ap


def main(argv=None):
    if hasattr(signal, "SIGPIPE"):          # exit quietly when output is truncated (| head)
        signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    args = build_parser().parse_args(argv)
    args.fn(args)


if __name__ == "__main__":
    main()
