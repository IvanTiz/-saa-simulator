#!/usr/bin/env python3
"""Validate public/bank.json, public/topics.json, public/learn.json and public/guide.json.

Usage: python3 tools/validate.py
Exit code 0 = OK, 1 = errors found.

bank.json is a list of question objects (see docs/specs/001-stable-ids.md):
  id           str "q-NNNN", unique, never reused after a deletion
  domain       int 1-4 (1 Secure, 2 Resilient, 3 High-Performing, 4 Cost-Optimized)
  topic        key of topics.json
  question     str (English, exam style)
  options      list[str], 4 for single answer, 5 for "Choose two"
  answers      list[int], indexes into options (1 item, or 2 for "Choose two")
  explanation  str (English: why the right answer is right AND why the others are wrong)
  refs         list[str], at least one https URL on docs.aws.amazon.com or aws.amazon.com
               confirming the answer (required since docs/specs/003-question-refs.md)
  updated      str ISO date YYYY-MM-DD of the last substantive change
  kind         reasoning type: service, qualifier, config, troubleshoot, migration, concept (spec 024)
  qual         qualifier: cost, overhead, secure, available, performance, fastest, none (spec 024);
               rules in tools/kinds.py
  task         exam guide task statement, e.g. "2.2", from public/guide.json, same domain (spec 026);
               proposals with tools/classify.py --tasks (rules in tools/tasks.py)
  Multi-response: 2 answers need "(Choose two.)" and 5 options, 3 answers "(Choose three.)" and 6 options.

learn.json (optional) holds lessons, comparisons, glossary and FAQ (docs/specs/023-feynman-lessons.md);
its checks are in tools/learn_check.py.
"""
import json
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kinds  # noqa: E402  (spec 024: kind/qual rules)
import guide_check  # noqa: E402  (spec 026: exam guide tasks and coverage)

ROOT = Path(__file__).resolve().parent.parent
bank = json.loads((ROOT / "public" / "bank.json").read_text(encoding="utf-8"))
topics = json.loads((ROOT / "public" / "topics.json").read_text(encoding="utf-8"))

# Services that are retired or closed to new customers: they must never be the correct answer.
RETIRED = ["OpsWorks", "QLDB", "Spot block", "Data Pipeline", "Snowball", "Snow Family", "App Runner", "CodeCommit", "Cloud9",
           # closed to new customers or discontinued (checked on AWS docs, 2026-12-05)
           "S3 Select", "Glacier Select", "Object Lambda", "Kinesis Data Analytics", "Pinpoint", "Glacier Vault Lock",
           "Application Discovery Service", "Migration Hub", "Timestream for LiveAnalytics",
           # end of support on 2026-10-07 (docs.aws.amazon.com/proton/latest/userguide/proton-end-of-support.html), spec 026
           "Proton",
           # checked on AWS docs, 2026-12-22: closed on 2026-05-31 and 2026-04-30; end of support on 2027-03-31
           "CloudTrail Lake", "Audit Manager", "RDS Custom for Oracle"]

REQUIRED = ("id", "domain", "topic", "question", "options", "answers", "explanation", "refs", "updated", "kind", "qual", "task")
OPTIONAL = ("origin", "pat")  # origin: adapted open content (spec 025); pat: exam patterns (spec 027); task is required since spec 026
# Ids of deleted questions (spec 027: out-of-scope answers replaced by new questions). Never reuse them.
DELETED_IDS = {"q-0155", "q-0212", "q-0363", "q-0378", "q-0518", "q-0519",
               # 2026-12-22: the correct answer was a service that the exam guide does not list
               "q-0379", "q-0389", "q-0412", "q-0428", "q-0438", "q-0439",
               "q-0472", "q-0510", "q-0526", "q-0628",
               # 2026-12-23: same reason, second group
               "q-0128", "q-0152", "q-0188", "q-0233", "q-0234", "q-0236",
               "q-0497", "q-0511", "q-0520", "q-0679"}
PAT_WARN = True  # spec 027 T025: warn when fewer than PAT_MIN of the questions have an exam pattern
PAT_MIN = 0.80
ORIGINS = ("mit-saa-c03",)
ID_RE = re.compile(r"^q-\d{4}$")
REF_HOSTS = ("docs.aws.amazon.com", "aws.amazon.com")

# Option length rules (docs/specs/002-option-balance.md). Length = number of characters.
LONG_RATIO = 1.2        # R1/R2: correct option(s) longer than LONG_RATIO x the longest wrong option
LONGEST_SHARE = 0.30    # R3: max share of questions where a correct option is the longest one
LONGEST_MIN = 0.15      # R3: min share, so that "pick the shortest" is not a clue either
SHORT_RATIO = 1 / 3     # R4: wrong option shorter than SHORT_RATIO x the shortest correct option
# Questions allowed to break R1/R2/R4, each with the reason.
LENGTH_OK = {
}


def valid_date(value) -> bool:
    try:
        return isinstance(value, str) and date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


def length_issues(opts, ans):
    """Return (R1/R2/R4 messages, True if a correct option is the longest)."""
    right = [len(opts[a]) for a in ans]
    wrong = [len(o) for k, o in enumerate(opts) if k not in ans]
    issues = []
    if min(right) > LONG_RATIO * max(wrong):
        rule = "R1" if len(ans) == 1 else "R2"
        issues.append(f"{rule} correct option(s) {min(right)} chars vs longest wrong {max(wrong)} (> {LONG_RATIO}x)")
    if min(wrong) < SHORT_RATIO * min(right):
        issues.append(f"R4 wrong option {min(wrong)} chars vs correct {min(right)} (< 1/{round(1 / SHORT_RATIO)})")
    return issues, max(right) >= max(wrong)


def valid_ref(url) -> bool:
    if not isinstance(url, str):
        return False
    parts = urlparse(url)
    host = parts.hostname or ""
    return parts.scheme == "https" and any(host == h or host.endswith("." + h) for h in REF_HOSTS)


errors, warnings = [], []
length_flagged, correct_longest = [], 0
seen_text, seen_id = {}, {}
valid = []
for i, q in enumerate(bank):
    where = f"#{i}"
    if isinstance(q, list):
        errors.append(f"{where}: positional array, old format (run tools/migrate_ids.py)")
        continue
    if not isinstance(q, dict):
        errors.append(f"{where}: must be an object")
        continue
    qid = q.get("id")
    if isinstance(qid, str):
        where = f"#{i} {qid}"
    missing = [f for f in REQUIRED if f not in q]
    if missing:
        errors.append(f"{where}: missing field(s) {', '.join(missing)}")
        continue
    unknown = [f for f in q if f not in REQUIRED + OPTIONAL]
    if unknown:
        errors.append(f"{where}: unknown field(s) {', '.join(unknown)}")

    if not (isinstance(qid, str) and ID_RE.match(qid)):
        errors.append(f"{where}: id {qid!r} must look like 'q-0001'")
    elif qid in seen_id:
        errors.append(f"{where}: duplicate id, already used by #{seen_id[qid]}")
    else:
        seen_id[qid] = i
    if not valid_date(q["updated"]):
        errors.append(f"{where}: updated {q['updated']!r} must be an ISO date YYYY-MM-DD")
    refs = q["refs"]
    if not isinstance(refs, list) or not refs:
        errors.append(f"{where}: refs must be a non-empty list of URLs")
    else:
        for url in refs:
            if not valid_ref(url):
                errors.append(f"{where}: ref {url!r} is not an https URL on {' or '.join(REF_HOSTS)}")

    d, t, text, opts, ans, exp = (q[f] for f in ("domain", "topic", "question", "options", "answers", "explanation"))
    if d not in (1, 2, 3, 4):
        errors.append(f"{where}: domain {d!r} not in 1-4")
    if t not in topics:
        errors.append(f"{where}: unknown topic {t!r}")
    if not isinstance(text, str) or len(text) < 30:
        errors.append(f"{where}: question text missing or too short")
        continue
    if text in seen_text:
        errors.append(f"{where}: duplicate of #{seen_text[text]}")
    seen_text[text] = i
    if not isinstance(opts, list) or not opts or not all(isinstance(o, str) for o in opts) or len(set(opts)) != len(opts):
        errors.append(f"{where}: options missing or duplicated")
        continue
    if not isinstance(ans, list) or not ans or any((not isinstance(a, int)) or a < 0 or a >= len(opts) for a in ans):
        errors.append(f"{where}: answers out of range")
        continue
    if len(ans) == 1 and len(opts) != 4:
        warnings.append(f"{where}: single-answer question with {len(opts)} options (exam style is 4)")
    if len(ans) == 2 and (len(opts) != 5 or "(Choose two.)" not in text):
        errors.append(f"{where}: 2 answers need 5 options and '(Choose two.)'")
    if len(ans) == 3 and (len(opts) != 6 or "(Choose three.)" not in text):
        errors.append(f"{where}: 3 answers need 6 options and '(Choose three.)'")
    if len(ans) > 3 or (len(ans) == 1 and ("(Choose two.)" in text or "(Choose three.)" in text)):
        errors.append(f"{where}: number of answers does not match the (Choose N.) wording")
    if "origin" in q and q["origin"] not in ORIGINS:
        errors.append(f"{where}: origin must be one of {ORIGINS}")
    kd, ql = q["kind"], q["qual"]
    if kd not in kinds.KINDS:
        errors.append(f"{where}: kind {kd!r} not in {kinds.KINDS}")
    if ql not in kinds.QUALS:
        errors.append(f"{where}: qual {ql!r} not in {kinds.QUALS}")
    elif not kinds.qual_matches(ql, text):
        warnings.append(f"{where}: qual {ql!r} without its wording in the question (tools/kinds.py QUAL_RE)")
    elif ql == "none" and kinds.UPPER_QUAL.search(text):
        warnings.append(f"{where}: MOST/LEAST in the question but qual is 'none'")
    if kd == "config" and not kinds.CONFIG_RE.search(text):
        warnings.append(f"{where}: kind 'config' without a configuration element in the question")
    if not isinstance(exp, str) or len(exp) < 60:
        errors.append(f"{where}: explanation missing or too short")
    for name in RETIRED:
        if any(name in opts[a] for a in ans):
            errors.append(f"{where}: correct answer uses retired service {name!r}")
    issues, is_longest = length_issues(opts, ans)
    correct_longest += is_longest
    if issues and qid not in LENGTH_OK:
        length_flagged.append(qid)
        for msg in issues:
            warnings.append(f"{where} [{t}]: {msg}")
    valid.append(q)

for k, v in topics.items():
    for field in ("n", "m", "p", "l"):
        if field not in v:
            errors.append(f"topic {k}: missing field {field!r}")

used = Counter(q["topic"] for q in valid)
for k in topics:
    if used[k] < 3:
        warnings.append(f"topic {k}: only {used[k]} questions")

for qid in LENGTH_OK:
    if qid not in seen_id:
        warnings.append(f"LENGTH_OK: unknown id {qid}")
share = correct_longest / len(valid) if valid else 0
if not LONGEST_MIN <= share <= LONGEST_SHARE:
    warnings.append(f"R3 a correct option is the longest in {share:.0%} of questions "
                    f"(expected {LONGEST_MIN:.0%}-{LONGEST_SHARE:.0%})")


# Feynman lessons, comparisons, glossary and FAQ (docs/specs/023-feynman-lessons.md): optional file, rules in learn_check.py.
LEARN = ROOT / "public" / "learn.json"
learn_info = []
if LEARN.exists():
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import learn_check
    dg_src = (ROOT / "public" / "diagrams.js").read_text(encoding="utf-8")
    dg_block = dg_src.split("const DG={", 1)[1].split("\n};", 1)[0] if "const DG={" in dg_src else ""
    diagram_topics = set(re.findall(r"^\s*([a-z0-9]+):\(\)", dg_block, re.M))
    diagram_topics |= set(re.findall(r"^DG\.([a-z0-9]+)=", dg_src, re.M))  # diagrams added after the literal (spec 017, 025)
    le, lw, learn_info = learn_check.check(
        json.loads(LEARN.read_text(encoding="utf-8")), {q["id"]: q for q in valid}, topics,
        diagram_topics, RETIRED, valid_ref, valid_date)
    errors += le
    warnings += lw
else:
    learn_info = ["learn.json: assente (lezioni e glossario disattivati)"]

# Exam patterns linked to questions (spec 027, data-model.md §2 Question.pat).
pattern_ids = set()
if LEARN.exists():
    pattern_ids = set(json.loads(LEARN.read_text(encoding="utf-8")).get("patterns", {}))
with_pat = 0
for q in valid:
    if q["id"] in DELETED_IDS:
        errors.append(f"{q['id']}: id of a deleted question, never reuse it (spec 027)")
    if "pat" not in q:
        continue
    pat = q["pat"]
    if not (isinstance(pat, list) and 1 <= len(pat) <= 2 and len(set(pat)) == len(pat)):
        errors.append(f"{q['id']}: pat must be a list of 1-2 distinct pattern ids")
        continue
    bad = [p for p in pat if p not in pattern_ids]
    if bad:
        errors.append(f"{q['id']}: unknown pattern(s) {', '.join(map(str, bad))}")
    else:
        with_pat += 1
pat_line = f"pattern: {with_pat}/{len(valid)} questions with an exam pattern"
if PAT_WARN and with_pat < PAT_MIN * len(valid):
    warnings.append(pat_line + f" (< {PAT_MIN:.0%})")

# Study explanations in public/study/ (spec 027, data-model.md §3-4).
import study_check  # noqa: E402
se, sw, study_info = study_check.check({q["id"]: q for q in valid})
errors += se
warnings += sw

GUIDE = ROOT / "public" / "guide.json"
guide_info = []
if GUIDE.exists():
    ge, gw, guide_info, _ = guide_check.check(json.loads(GUIDE.read_text(encoding="utf-8")), valid, valid_ref, valid_date)
    errors += ge
    warnings += gw
else:
    errors.append("guide.json: missing (spec 026)")

numbers = [int(qid[2:]) for qid in seen_id]
next_id = f"q-{max(numbers, default=0) + 1:04d}"
print(f"{len(bank)} questions · by domain {dict(sorted(Counter(q['domain'] for q in valid).items()))} · next id {next_id}")
nq = len(valid) or 1
print("kind: " + " · ".join(f"{k} {100 * sum(q['kind'] == k for q in valid) / nq:.1f}%" for k in kinds.KINDS))
print("qual: " + " · ".join(f"{k} {100 * sum(q['qual'] == k for q in valid) / nq:.1f}%" for k in kinds.QUALS))
fm = Counter(len(q["answers"]) for q in valid)
print(f"format: single {fm[1]} · choose two {fm[2]} · choose three {fm[3]} · multi {100 * (fm[2] + fm[3]) / nq:.1f}%")
dm = Counter(q["domain"] for q in valid)
print(pat_line)
print("domains %: " + " · ".join(f"{d}:{100 * dm[d] / nq:.1f}" for d in (1, 2, 3, 4)))
words = [len(q["question"].split()) for q in valid]
if words:  # scenario length (docs/specs/006-long-scenarios.md): exam stems average ~64 words
    print(f"scenario: {sum(words) / len(words):.0f} words per question on average, "
          f"{sum(w >= 50 for w in words)}/{len(words)} with 50+ words")
print(f"length: {len(length_flagged)} question(s) with R1/R2/R4 issues · correct is longest in "
      f"{correct_longest}/{len(valid)} ({share:.0%}, expected {LONGEST_MIN:.0%}-{LONGEST_SHARE:.0%}) · {len(LENGTH_OK)} exception(s)")
for line in learn_info + guide_info + study_info:
    print(line)
for w in warnings:
    print("WARN ", w)
for e in errors:
    print("ERROR", e)
print("OK" if not errors else f"{len(errors)} error(s)")
sys.exit(1 if errors else 0)
