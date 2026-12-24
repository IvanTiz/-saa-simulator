#!/usr/bin/env python3
"""Checks of the study explanations in public/study/ (spec 027, data-model.md §3 and §4).

Called by tools/validate.py through check(). On its own:
  python3 tools/study_check.py           check every file and print the progress line
  python3 tools/study_check.py --index   rewrite public/study/index.json and schema.json from the files present, then check
"""
import json
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
from learn_check import fingerprint  # noqa: E402  same fingerprint as the mini-lessons

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "public" / "study"
INDEX = STUDY / "index.json"
SCHEMA = STUDY / "schema.json"  # {id: [main service, decision tree]} for "Il mio schema" (spec 039)
FILE = re.compile(r"^q-\d{4}\.json$")
STUDY_REQUIRED = True  # spec 027 T056: every question must have a study explanation (FR-020)
REF_HOSTS = ("docs.aws.amazon.com", "aws.amazon.com")
DIFF = ("base", "intermedia", "avanzata")
TOP = {"id", "h", "updated", "diff", "main", "topics", "tr", "ok", "an", "rules", "tree", "traps", "refs", "sum"}
OK_KEYS = ({"why", "req", "schema", "example"}, {"note"})
AN_KEYS = {"kw", "attr", "verbs", "impl", "steps", "matrix", "no", "deep", "cmp"}
FORBIDDEN = {"flash", "cards", "flashcards"}
MAX_TOTAL, MAX_CELL, MAX_SCHEMA_LINE = 12000, 200, 60
PLACEHOLDER = re.compile(r"\{(\d+)\}")
LETTER = re.compile(r"\b[A-F]\.")  # a bare option letter such as "B." instead of a placeholder


def _s(v):
    return isinstance(v, str) and v.strip() != ""


def _strings(v, path=""):
    """Yield (path, text) for every string inside v."""
    if isinstance(v, str):
        yield path, v
    elif isinstance(v, list):
        for i, x in enumerate(v):
            yield from _strings(x, f"{path}[{i}]")
    elif isinstance(v, dict):
        for k, x in v.items():
            yield from _strings(x, f"{path}.{k}" if path else k)


def _keys(v):
    if isinstance(v, dict):
        for k, x in v.items():
            yield k
            yield from _keys(x)
    elif isinstance(v, list):
        for x in v:
            yield from _keys(x)


def _valid_ref(u):
    p = urlparse(u) if isinstance(u, str) else None
    return bool(p) and p.scheme == "https" and any((p.hostname or "") == h or (p.hostname or "").endswith("." + h)
                                                    for h in REF_HOSTS)


def _table(where, name, cols, rows, E):
    if not all(isinstance(r, list) and len(r) == len(cols) and all(_s(c) for c in r) for r in rows):
        E.append(f"{where}: every row of {name} must have {len(cols)} non-empty cells")
    elif any(len(c) > MAX_CELL for r in rows for c in r):
        E.append(f"{where}: a cell of {name} is longer than {MAX_CELL} chars")


def check_one(x, q, name):
    """Errors and warnings of one study explanation x for question q (file name `name`)."""
    E, W = [], []
    where = f"study/{name}"
    if not isinstance(x, dict):
        return [f"{where}: must be a JSON object"], W
    bad = set(_keys(x)) & FORBIDDEN
    if bad:
        E.append(f"{where}: forbidden key(s) {', '.join(sorted(bad))} (no flashcards, spec 027)")
    miss, unk = TOP - set(x), set(x) - TOP
    if miss:
        E.append(f"{where}: missing field(s) {', '.join(sorted(miss))}")
    if unk - FORBIDDEN:
        E.append(f"{where}: unknown field(s) {', '.join(sorted(unk - FORBIDDEN))}")
    if miss:
        return E, W
    n = len(q["options"])
    right = set(q["answers"])
    wrong = {str(i) for i in range(n) if i not in right}
    if x["id"] != name[:-5] or x["id"] != q["id"]:
        E.append(f"{where}: id {x['id']!r} must match the file name")
    if not (isinstance(x["h"], str) and re.fullmatch(r"[0-9a-f]{8}", x["h"])):
        E.append(f"{where}: h must be 8 hex characters")
    elif x["h"] != fingerprint(q):
        E.append(f"{where}: spiegazione da rileggere: la domanda è cambiata (then: python3 tools/study_stamp.py {q['id']})")
    try:
        date.fromisoformat(x["updated"])
    except (TypeError, ValueError):
        E.append(f"{where}: updated must be an ISO date")
    if x["diff"] not in DIFF:
        E.append(f"{where}: diff must be one of {DIFF}")
    for k, hi in (("main", 120), ("topics", 160)):
        if not (_s(x[k]) and len(x[k]) <= hi):
            E.append(f"{where}: {k} must be 1-{hi} characters")
    # tr: Italian translation of question and options (only here, never in the quiz)
    tr = x["tr"]
    if not (isinstance(tr, dict) and set(tr) == {"q", "o"} and _s(tr["q"]) and isinstance(tr["o"], list)
            and len(tr["o"]) == n and all(_s(o) for o in tr["o"])):
        E.append(f"{where}: tr must be {{q, o}} with one translated option per option ({n})")
    elif len(right) > 1 and f"(Scegline {'due' if len(right) == 2 else 'tre'}.)" not in tr["q"]:
        E.append(f"{where}: tr.q must contain '(Scegline {'due' if len(right) == 2 else 'tre'}.)'")
    # ok: why the correct answer is correct
    ok = x["ok"]
    if not isinstance(ok, dict) or not OK_KEYS[0] <= set(ok) <= OK_KEYS[0] | OK_KEYS[1]:
        E.append(f"{where}: ok must have why, req, schema, example (note optional)")
    else:
        for k in ("why", "example", "schema"):
            if not _s(ok[k]):
                E.append(f"{where}: ok.{k} must be a non-empty string")
        if "note" in ok and not _s(ok["note"]):
            E.append(f"{where}: ok.note must be a non-empty string when present")
        if not (isinstance(ok["req"], list) and len(ok["req"]) >= 2
                and all(isinstance(r, list) and len(r) == 2 and all(_s(c) for c in r) for r in ok["req"])):
            E.append(f"{where}: ok.req must be >= 2 rows [requirement, how]")
        if _s(ok["schema"]) and any(len(line) > MAX_SCHEMA_LINE for line in ok["schema"].split("\n")):
            E.append(f"{where}: ok.schema lines must be at most {MAX_SCHEMA_LINE} characters")
    # an: analysis
    an = x["an"]
    if not isinstance(an, dict) or set(an) != AN_KEYS:
        E.append(f"{where}: an must have exactly {', '.join(sorted(AN_KEYS))}")
    else:
        kw = an["kw"]
        if not (isinstance(kw, list) and len(kw) >= 3
                and all(isinstance(t, list) and len(t) == 3 and all(_s(c) for c in t) for t in kw)):
            E.append(f"{where}: an.kw must be >= 3 triples [original, translation, hint]")
        else:
            qt = q["question"].lower()
            for t in kw:
                if t[0].lower() not in qt:
                    E.append(f"{where}: keyword {t[0]!r} is not in the question text")
        for k, lo in (("attr", 1), ("steps", 3)):
            if not (isinstance(an[k], list) and len(an[k]) >= lo and all(_s(s) for s in an[k])):
                E.append(f"{where}: an.{k} must be >= {lo} non-empty strings")
        if not _s(an["verbs"]):
            E.append(f"{where}: an.verbs must be a non-empty string")
        if not (isinstance(an["impl"], list) and len(an["impl"]) >= 2
                and all(isinstance(r, list) and len(r) == 2 and all(_s(c) for c in r) for r in an["impl"])):
            E.append(f"{where}: an.impl must be >= 2 pairs")
        m = an["matrix"]
        if not (isinstance(m, dict) and set(m) == {"cols", "rows"} and isinstance(m["cols"], list)
                and len(m["cols"]) >= 2 and all(_s(c) for c in m["cols"]) and isinstance(m["rows"], dict)):
            E.append(f"{where}: an.matrix must be {{cols (>= 2), rows}}")
        elif set(m["rows"]) != {str(i) for i in range(n)}:
            E.append(f"{where}: an.matrix.rows must have one row for every option (keys 0-{n - 1})")
        else:
            _table(where, "an.matrix", m["cols"], list(m["rows"].values()), E)
        for k in ("no", "deep"):
            v = an[k]
            if not (isinstance(v, dict) and set(v) == wrong and all(_s(s) for s in v.values())):
                E.append(f"{where}: an.{k} keys must be exactly the wrong options {sorted(wrong)}")
        c = an["cmp"]
        if not (isinstance(c, dict) and set(c) == {"cols", "rows"} and isinstance(c["cols"], list)
                and len(c["cols"]) >= 2 and all(_s(s) for s in c["cols"]) and isinstance(c["rows"], list)
                and len(c["rows"]) >= 3):
            E.append(f"{where}: an.cmp must be a table {{cols, rows}} with >= 3 rows")
        else:
            _table(where, "an.cmp", c["cols"], c["rows"], E)
    for k, lo in (("rules", 1), ("traps", 2)):
        if not (isinstance(x[k], list) and len(x[k]) >= lo and all(_s(s) for s in x[k])):
            E.append(f"{where}: {k} must be >= {lo} non-empty strings")
    for k in ("tree", "sum"):
        if not _s(x[k]):
            E.append(f"{where}: {k} must be a non-empty string")
    refs = x["refs"]
    if not (isinstance(refs, list) and refs and all(isinstance(r, list) and len(r) == 2 and _valid_ref(r[0])
                                                    and _s(r[1]) for r in refs)):
        E.append(f"{where}: refs must be >= 1 pair [url on {' or '.join(REF_HOSTS)}, topic]")
    # placeholders {i} (everywhere except tr), bare letters, total length
    total = 0
    for path, s in _strings({k: v for k, v in x.items() if k not in ("id", "h", "updated", "refs")}):
        total += len(s)
        if path.startswith("tr"):
            continue
        for i in PLACEHOLDER.findall(s):
            if int(i) >= n:
                E.append(f"{where}: {path}: placeholder {{{i}}} but the question has {n} options")
        if LETTER.search(s):
            W.append(f"{where}: {path}: bare option letter, use a placeholder {{i}}")
    if total > MAX_TOTAL:
        E.append(f"{where}: {total} characters of text (max {MAX_TOTAL})")
    return E, W


def files():
    return sorted(p.name for p in STUDY.glob("q-*.json") if FILE.match(p.name)) if STUDY.exists() else []


def schema_data(docs):
    """docs: {id: study explanation}. The two short texts the app proposes for the user's review schema."""
    return {"format": 1, "q": {qid: [x["main"], x["tree"]] for qid, x in sorted(docs.items())}}


def write_index():
    ids = [f[:-5] for f in files()]
    docs = {i: json.loads((STUDY / f"{i}.json").read_text(encoding="utf-8")) for i in ids}
    SCHEMA.write_text(json.dumps(schema_data(docs), ensure_ascii=False, separators=(",", ":")) + "\n",
                      encoding="utf-8", newline="\n")
    INDEX.write_text(json.dumps({"n": len(ids), "ids": ids}) + "\n", encoding="utf-8", newline="\n")
    return ids


def check(questions):
    """questions: {id: question} of bank.json. Returns (errors, warnings, info lines)."""
    E, W, docs = [], [], {}
    present = files()
    for name in present:
        qid = name[:-5]
        if qid not in questions:
            E.append(f"study/{name}: question {qid} is not in bank.json")
            continue
        try:
            x = json.loads((STUDY / name).read_text(encoding="utf-8"))
        except ValueError as e:
            E.append(f"study/{name}: invalid JSON ({e})")
            continue
        e, w = check_one(x, questions[qid], name)
        if isinstance(x, dict) and _s(x.get("main")) and _s(x.get("tree")):
            docs[qid] = x
        E += e
        W += w
    ids = [f[:-5] for f in present]
    try:
        idx = json.loads(INDEX.read_text(encoding="utf-8")) if INDEX.exists() else None
    except ValueError:
        idx = None
    if not (isinstance(idx, dict) and idx.get("ids") == ids and idx.get("n") == len(ids)):
        E.append("study/index.json: does not match the files present (then: python3 tools/study_check.py --index)")
    try:
        sch = json.loads(SCHEMA.read_text(encoding="utf-8")) if SCHEMA.exists() else None
    except ValueError:
        sch = None
    if sch != schema_data(docs):
        E.append("study/schema.json: does not match the explanations (then: python3 tools/study_check.py --index)")
    missing = sorted(q for q in questions if q not in ids)
    if missing and STUDY_REQUIRED:
        E.append(f"study: question(s) without a study explanation (FR-020): {', '.join(missing)}")
    have = set(ids)
    tot = Counter(q["topic"] for q in questions.values())
    got = Counter(q["topic"] for qid, q in questions.items() if qid in have)
    info = [f"study: {len(have & set(questions))}/{len(questions)} questions with a study explanation",
            "study by topic: " + " ".join(f"{t} {got[t]}/{tot[t]}" for t in sorted(tot))]
    return E, W, info


def main():
    bank = {q["id"]: q for q in json.loads((ROOT / "public" / "bank.json").read_text(encoding="utf-8"))}
    if "--index" in sys.argv[1:]:
        print(f"study/index.json: {len(write_index())} id(s)")
    E, W, info = check(bank)
    for line in info:
        print(line)
    for w in W:
        print("WARN ", w)
    for e in E:
        print("ERROR", e)
    print("OK" if not E else f"{len(E)} error(s)")
    sys.exit(1 if E else 0)


if __name__ == "__main__":
    main()
