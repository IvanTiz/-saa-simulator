"""Checks of public/guide.json and coverage of the official SAA-C03 exam guide (spec 026).

guide.json lists the 14 task statements, the guide concepts with a recognition regex and a minimum
number of questions, and the English in-scope services with their status. Used by validate.py.

TASK_REQUIRED: every question must have a task (spec 026 T014).
COVERAGE_WARN: coverage gaps are warnings instead of information lines (spec 026 T014).
OUTSCOPE_STRICT: out-of-scope services in a correct answer are errors, in a distractor or in the question
text warnings; when False they are information lines (spec 027, research R1).
"""
import re

TASK_REQUIRED = True
COVERAGE_WARN = True
OUTSCOPE_STRICT = False
TASK_MIN = 15
TASK_RE = re.compile(r"^[1-4]\.[1-5]$")
SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def _rx(pattern, flags=0):
    try:
        return re.compile(pattern, flags)
    except (re.error, TypeError):
        return None


def check(guide, questions, valid_ref, valid_date):
    """Return (errors, warnings, info, task_by_id). `questions` are the valid bank questions."""
    E, W, info = [], [], []
    for k in ("source", "inscope", "read", "tasks", "concepts", "services"):
        if k not in guide:
            E.append(f"guide.json: missing {k!r}")
    if E:
        return E, W, info, {}
    for k in ("source", "inscope"):
        if not valid_ref(guide[k]) or "/it_it/" in guide[k]:
            E.append(f"guide.json: {k} must be the English docs.aws.amazon.com URL")
    if not valid_date(guide["read"]):
        E.append("guide.json: read must be YYYY-MM-DD")

    tasks = {}
    for t in guide["tasks"]:
        tid = t.get("id")
        if not (isinstance(tid, str) and TASK_RE.match(tid)) or tid in tasks:
            E.append(f"guide.json: bad or duplicate task id {tid!r}")
            continue
        if t.get("domain") != int(tid[0]):
            E.append(f"guide.json: task {tid} domain must be {tid[0]}")
        if not (isinstance(t.get("title"), str) and t["title"].strip()):
            E.append(f"guide.json: task {tid} needs a title")
        tasks[tid] = t
    if len(tasks) != 14:
        E.append(f"guide.json: {len(tasks)} tasks, expected 14")

    concepts = []
    seen = set()
    for c in guide["concepts"]:
        cid = c.get("id")
        if not (isinstance(cid, str) and SLUG.match(cid)) or cid in seen:
            E.append(f"guide.json: bad or duplicate concept id {cid!r}")
            continue
        seen.add(cid)
        rx = _rx(c.get("re"), re.I)
        if c.get("task") not in tasks:
            E.append(f"guide.json: concept {cid} has unknown task {c.get('task')!r}")
        if rx is None:
            E.append(f"guide.json: concept {cid} regex does not compile")
        if not (isinstance(c.get("min"), int) and c["min"] >= 1):
            E.append(f"guide.json: concept {cid} min must be an integer >= 1")
        if rx is not None:
            concepts.append((c, rx))

    services = []
    names = set()
    for s in guide["services"]:
        n = s.get("name")
        if not (isinstance(n, str) and n.strip()) or n in names:
            E.append(f"guide.json: bad or duplicate service {n!r}")
            continue
        names.add(n)
        rx = _rx(s.get("re"))
        if rx is None:
            E.append(f"guide.json: service {n} regex does not compile")
        if s.get("status") not in ("active", "exception"):
            E.append(f"guide.json: service {n} status must be active or exception")
        if s.get("status") == "exception" and not (isinstance(s.get("why"), str) and s["why"].strip()):
            E.append(f"guide.json: service {n} is an exception without 'why'")
        if rx is not None and s.get("status") == "active":
            services.append((s, rx))

    # Question.task (data-model.md): optional until TASK_REQUIRED, always consistent with the domain.
    task_by_id = {}
    for q in questions:
        t = q.get("task")
        if t is None:
            if TASK_REQUIRED:
                E.append(f"{q['id']}: missing task")
            continue
        if t not in tasks:
            E.append(f"{q['id']}: task {t!r} not in guide.json")
        elif int(t[0]) != q["domain"]:
            E.append(f"{q['id']}: task {t} does not belong to domain {q['domain']}")
        else:
            task_by_id[q["id"]] = t

    # Coverage report (research R3).
    gap = W if COVERAGE_WARN else info
    per = {t: 0 for t in tasks}
    for t in task_by_id.values():
        per[t] += 1
    with_task = len(task_by_id)
    info.append(f"tasks: {with_task}/{len(questions)} questions with a task · "
                + " · ".join(f"{t} {n}" for t, n in per.items()))
    if with_task == len(questions):
        for t, n in per.items():
            if n < TASK_MIN:
                gap.append(f"coverage: task {t} has {n} questions (< {TASK_MIN})")
    stem_ans = [q["question"] + " " + " ".join(q["options"][a] for a in q["answers"]) for q in questions]
    correct = [" ".join(q["options"][a] for a in q["answers"]) for q in questions]
    low = []
    for c, rx in concepts:
        n = sum(1 for s in stem_ans if rx.search(s))
        if n < c["min"]:
            low.append(f"{c['id']} {n}/{c['min']}")
    missing = [s["name"] for s, rx in services if not any(rx.search(a) for a in correct)]
    info.append(f"coverage: {len(concepts) - len(low)}/{len(concepts)} concepts at their minimum · "
                f"{len(services) - len(missing)}/{len(services)} active in-scope services used by a correct answer")
    if low:
        gap.append("coverage: concepts below minimum: " + ", ".join(low))
    if missing:
        gap.append("coverage: active services never a correct answer: " + ", ".join(missing))
    # Out-of-scope services (spec 027, data-model.md §1): never in a question, above all never as the answer.
    out = guide.get("outscope")
    if out is None:
        E.append("guide.json: missing 'outscope'")
        return E, W, info, task_by_id
    if not valid_ref(out.get("url", "")) or "/it_it/" in out.get("url", ""):
        E.append("guide.json: outscope.url must be the English docs.aws.amazon.com URL")
    if not valid_date(out.get("read", "")):
        E.append("guide.json: outscope.read must be YYYY-MM-DD")
    orx, onames = [], set()
    for o in out.get("items", []):
        n = o.get("name")
        if not (isinstance(n, str) and n.strip()) or n in onames:
            E.append(f"guide.json: bad or duplicate out-of-scope item {n!r}")
            continue
        onames.add(n)
        if n in names:
            E.append(f"guide.json: {n} is both in scope and out of scope")
        if not (isinstance(o.get("cat"), str) and o["cat"].strip()):
            E.append(f"guide.json: out-of-scope item {n} needs a cat")
        rx = _rx(o.get("re"))
        if rx is None:
            E.append(f"guide.json: out-of-scope item {n} regex does not compile")
        else:
            orx.append((n, rx))
    hits = 0
    for q in questions:
        for n, rx in orx:
            where = []
            if any(rx.search(q["options"][a]) for a in q["answers"]):
                where.append("correct answer")
            if any(rx.search(o) for i, o in enumerate(q["options"]) if i not in q["answers"]):
                where.append("distractor")
            if rx.search(q["question"]):
                where.append("question text")
            for w in where:
                hits += 1
                msg = f"{q['id']}: out-of-scope service {n} in the {w}"
                if not OUTSCOPE_STRICT:
                    info.append(msg)
                elif w == "correct answer":
                    E.append(msg)
                else:
                    W.append(msg)
    info.append(f"outscope: {len(orx)} services · {hits} mentions in the bank")
    return E, W, info, task_by_id
