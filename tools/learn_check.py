"""Checks of public/learn.json (docs/specs/023-feynman-lessons.md), used by tools/validate.py.

learn.json holds the Feynman lessons, kept apart from bank.json:
  format     1
  topics     {topic: TopicLesson}       one per topic of topics.json
  compare    {"k-NNN": Comparison}      tables of easily confused services
  questions  {"q-NNNN": MiniLesson}     mini-lesson shown after the answer
  glossary   {slug: GlossaryEntry}      one card per service, same schema for all
  faq        {"f-NNN": FaqItem}         reasoning FAQ
Field rules: specs/023-feynman-lessons/data-model.md. Language: Italian explanations, English keywords,
rules, summaries and glossary facts. Markup: only **bold** and `code`, no HTML.
"""
import hashlib
import re
from functools import lru_cache
from collections import Counter
from pathlib import Path

DIAGRAMS = Path(__file__).resolve().parent.parent / "public" / "diagrams"  # spec 027 T062: one PNG per pattern
DIAGRAM_MAX_BYTES = 200_000

LESSON_FROM = 627          # questions from q-0627 on must be born with their mini-lesson (research R8)
CMP_ID = re.compile(r"^k-\d{3}$")
FAQ_ID = re.compile(r"^f-\d{3}$")
GL_KEY = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
QUALIFIER = re.compile(r"\b(MOST|LEAST|BEST|FASTEST|LOWEST|HIGHEST)\b")
CATS = ["compute", "storage", "database", "networking", "security", "monitoring", "integration",
        "analytics", "migration", "management", "cost"]
MODELS = ("serverless", "managed", "self-managed")
SCOPES = ("global", "regional", "az")
RELS = ("alt", "with", "confused", "partof")
CLOSED_WORDS = ("retired", "closed", "not for new", "dismess", "chius")
HTML = re.compile(r"<[a-zA-Z/!]")

# Service names looked for in the correct options to suggest the next glossary cards (research R15).
GLOSSARY_CANDIDATES = [
    "Amazon S3", "S3 Glacier", "S3 Intelligent-Tiering", "S3 Transfer Acceleration", "Amazon EC2", "EC2 Auto Scaling",
    "Auto Scaling", "Amazon EBS", "Amazon EFS", "FSx for Windows File Server", "FSx for Lustre", "FSx for NetApp ONTAP",
    "Amazon FSx", "AWS Storage Gateway", "File Gateway", "Volume Gateway", "Tape Gateway", "AWS Backup", "AWS DataSync",
    "AWS Transfer Family", "AWS Snowball", "Amazon RDS", "Amazon Aurora", "Aurora Serverless", "Aurora Global Database",
    "RDS Proxy", "Amazon DynamoDB", "DynamoDB Accelerator", "DAX", "Global Tables", "Amazon ElastiCache", "Amazon Redshift",
    "Amazon Neptune", "Amazon DocumentDB", "Amazon Keyspaces", "Amazon MemoryDB", "Amazon Timestream", "Amazon VPC",
    "VPC Flow Logs", "VPC endpoint", "gateway endpoint", "interface endpoint", "AWS PrivateLink", "NAT gateway",
    "Internet gateway", "Transit Gateway", "VPC peering", "AWS Direct Connect", "Site-to-Site VPN", "AWS Client VPN",
    "Virtual private gateway", "Amazon Route 53", "Amazon CloudFront", "AWS Global Accelerator", "Elastic Load Balancing",
    "Application Load Balancer", "Network Load Balancer", "Gateway Load Balancer", "AWS Network Firewall", "AWS WAF",
    "AWS Shield", "Amazon GuardDuty", "Amazon Inspector", "Amazon Macie", "AWS Security Hub", "Amazon Detective",
    "AWS KMS", "AWS CloudHSM", "AWS Certificate Manager", "AWS Secrets Manager", "Parameter Store", "AWS IAM",
    "IAM Identity Center", "AWS Organizations", "Service control policies", "AWS Control Tower", "AWS RAM",
    "Amazon Cognito", "AWS Directory Service", "AWS Managed Microsoft AD", "AWS STS", "AWS CloudTrail",
    "Amazon CloudWatch", "CloudWatch Logs", "AWS Config", "AWS Systems Manager", "Session Manager", "AWS Health",
    "AWS Trusted Advisor", "AWS X-Ray", "Amazon EventBridge", "Amazon SQS", "Amazon SNS", "AWS Step Functions",
    "Amazon MQ", "Amazon Kinesis Data Streams", "Amazon Data Firehose", "Kinesis Data Firehose", "Amazon MSK",
    "AWS Lambda", "AWS Fargate", "Amazon ECS", "Amazon EKS", "Amazon ECR", "AWS Elastic Beanstalk",
    "Amazon API Gateway", "AWS AppSync", "AWS CloudFormation", "AWS CDK", "Amazon Athena", "AWS Glue",
    "AWS Lake Formation", "Amazon EMR", "Amazon QuickSight", "Amazon OpenSearch Service", "AWS Batch",
    "AWS Outposts", "AWS Local Zones", "AWS Wavelength", "AWS Cost Explorer", "AWS Budgets", "Savings Plans",
    "Reserved Instances", "Spot Instances", "Compute Optimizer", "AWS DMS", "AWS Database Migration Service",
    "AWS Application Migration Service", "Amazon WorkSpaces", "Amazon Rekognition", "Amazon Comprehend",
    "Amazon Textract", "Amazon Transcribe", "Amazon SageMaker",
]


PAT_ID = re.compile(r"^p-\d{3}$")


@lru_cache(maxsize=None)  # re keeps only 512 patterns: the glossary has more terms, so it recompiled them
def term_re(term):
    return re.compile(r"(?<![A-Za-z0-9])" + re.escape(term) + r"(?![A-Za-z0-9])", re.I)

PAT_GROUPS = ("security", "resilience", "performance", "cost", "networking", "data")


def fingerprint(q) -> str:
    """Stamp of the question a mini-lesson was written for (data-model.md MiniLesson.h)."""
    raw = q["question"] + "\n" + "\n".join(q["options"]) + "\n" + ",".join(str(a) for a in q["answers"])
    return hashlib.sha1(raw.encode("utf-8")).hexdigest()[:8]


def strs(v, lo=0, hi=99, maxlen=None):
    """True if v is a list of lo..hi non-empty strings (each at most maxlen chars, when given)."""
    return (isinstance(v, list) and lo <= len(v) <= hi and all(isinstance(x, str) and x.strip() for x in v)
            and (maxlen is None or all(len(x) <= maxlen for x in v)))


def check(learn, bank_by_id, topics, diagram_topics, retired, valid_ref, valid_date):
    """Return (errors, warnings, info lines)."""
    E, W, info = [], [], []
    if not isinstance(learn, dict) or learn.get("format") != 1:
        return ["learn.json: must be an object with \"format\": 1"], [], []
    sections = ("topics", "compare", "questions", "glossary", "faq")
    extra = set(learn) - set(sections) - {"format", "patterns"}
    if extra:
        E.append(f"learn.json: unknown section(s) {sorted(extra)}")
    for s in sections:
        if not isinstance(learn.get(s, {}), dict):
            E.append(f"learn.json: {s} must be an object")
            return E, W, info
    TL, CM, QL, GL, FQ = (learn.get(s, {}) for s in sections)

    def fields(where, obj, required, optional=()):
        if not isinstance(obj, dict):
            E.append(f"{where}: must be an object")
            return False
        miss = [f for f in required if f not in obj]
        unk = [f for f in obj if f not in required + tuple(optional)]
        if miss:
            E.append(f"{where}: missing field(s) {', '.join(miss)}")
        if unk:
            E.append(f"{where}: unknown field(s) {', '.join(unk)}")
        return not miss

    def text(where, name, v, maxlen, required=True):
        if not isinstance(v, str) or (required and not v.strip()):
            E.append(f"{where}: {name} must be a non-empty string")
            return
        if HTML.search(v):
            E.append(f"{where}: {name} contains HTML (only **bold** and `code` are allowed)")
        if len(v) > maxlen:
            W.append(f"{where}: {name} is {len(v)} chars (max {maxlen})")

    def refs_ok(where, v, required):
        if v is None and not required:
            return
        if not isinstance(v, list) or (required and not v) or not all(valid_ref(u) for u in v):
            E.append(f"{where}: refs must be a {'non-empty ' if required else ''}list of official AWS https URLs")

    def ids_in(where, name, v, pool, what):
        if v is None:
            return
        if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
            E.append(f"{where}: {name} must be a list of ids")
            return
        for x in v:
            if x not in pool:
                E.append(f"{where}: {name} → unknown {what} {x!r}")

    def retired_in(where, name, s):
        low = s.lower()
        for r in retired:
            if r.lower() in low and not any(w in low for w in CLOSED_WORDS):
                W.append(f"{where}: {name} mentions retired service {r!r} without saying it is retired/closed")

    # ---------- Comparison (data-model.md Comparison) ----------
    for k, c in CM.items():
        where = f"compare {k}"
        if not CMP_ID.match(k):
            E.append(f"{where}: id must look like 'k-001'")
        if not fields(where, c, ("t", "rows", "rule", "topics", "refs")):
            continue
        text(where, "t", c["t"], 90)
        rows = c["rows"]
        if not (isinstance(rows, list) and len(rows) >= 2 and all(strs(r, 4, 4) for r in rows)):
            E.append(f"{where}: rows must be ≥ 2 rows of 4 non-empty cells")
        else:
            for r in rows:
                retired_in(where, "row", r[0])
                if HTML.search(" ".join(r)):
                    E.append(f"{where}: row contains HTML")
        text(where, "rule", c["rule"], 200)
        if isinstance(c["rule"], str):
            retired_in(where, "rule", c["rule"])
        if not strs(c["topics"], 1) or any(t not in topics for t in c["topics"]):
            E.append(f"{where}: topics must be ≥ 1 existing topic")
        refs_ok(where, c["refs"], True)

    # ---------- Glossary keys first: other sections link to them ----------
    gl_keys = set(GL)

    # ---------- TopicLesson (data-model.md TopicLesson) ----------
    for k, t in TL.items():
        where = f"topic lesson {k}"
        if k not in topics:
            E.append(f"{where}: unknown topic")
        req = ("idea", "analogy", "cmp", "rules", "traps", "sum") + (("how",) if k in diagram_topics else ())
        opt = ("nocmp", "refs", "gl") + (() if k in diagram_topics else ("how",))
        if not fields(where, t, req, opt):
            continue
        text(where, "idea", t["idea"], 280)
        text(where, "analogy", t["analogy"], 320)
        if "how" in t:
            text(where, "how", t["how"], 500)
        ids_in(where, "cmp", t["cmp"], CM, "comparison")
        if not t["cmp"]:
            if "nocmp" not in t:
                E.append(f"{where}: empty cmp needs nocmp (why no comparison is useful)")
            else:
                text(where, "nocmp", t["nocmp"], 240)
        elif "nocmp" in t:
            E.append(f"{where}: nocmp only with an empty cmp")
        if not strs(t["rules"], 3, 8, 160):
            W.append(f"{where}: rules must be 3-8 strings of at most 160 chars")
        if not strs(t["traps"], 2, 99, 240):
            W.append(f"{where}: traps must be ≥ 2 strings of at most 240 chars")
        if not strs(t["sum"], 2, 8, 90):
            W.append(f"{where}: sum must be 2-8 lines of at most 90 chars")
        for name in ("rules", "traps", "sum"):
            for s in t[name] if isinstance(t[name], list) else []:
                if isinstance(s, str) and HTML.search(s):
                    E.append(f"{where}: {name} contains HTML")
        for s in t["rules"] if isinstance(t["rules"], list) else []:
            if isinstance(s, str):
                retired_in(where, "rules", s)
        refs_ok(where, t.get("refs"), False)
        ids_in(where, "gl", t.get("gl"), gl_keys, "glossary entry")

    # ---------- MiniLesson (data-model.md MiniLesson) ----------
    for qid, m in QL.items():
        where = f"mini-lesson {qid}"
        q = bank_by_id.get(qid)
        if q is None:
            E.append(f"{where}: unknown question id")
            continue
        if not fields(where, m, ("simple", "kw", "req", "why", "no", "rule", "h", "updated"), ("cmp", "gl")):
            continue
        total = 0
        for name, hi in (("simple", 420), ("req", 260), ("why", 320), ("rule", 160)):
            text(where, name, m[name], hi)
            total += len(m[name]) if isinstance(m[name], str) else 0
        kw = m["kw"]
        if not (isinstance(kw, list) and 2 <= len(kw) <= 5 and all(isinstance(x, dict) and set(x) == {"t", "m"} for x in kw)):
            E.append(f"{where}: kw must be 2-5 objects {{t, m}}")
        else:
            low = q["question"].lower()
            for x in kw:
                if not isinstance(x["t"], str) or x["t"].lower() not in low:
                    E.append(f"{where}: keyword {x['t']!r} is not in the question text")
                text(where, "kw.m", x["m"], 120)
                total += len(x["m"]) if isinstance(x["m"], str) else 0
        quals = set(QUALIFIER.findall(q["question"]))
        if quals and isinstance(m["req"], str) and not any(w in m["req"] for w in quals):
            W.append(f"{where}: req does not cite the qualifier {'/'.join(sorted(quals))} of the question")
        wrong = {str(i) for i in range(len(q["options"])) if i not in q["answers"]}
        no = m["no"]
        if not isinstance(no, dict) or set(no) != wrong:
            E.append(f"{where}: no must have exactly the wrong options {sorted(wrong)} as keys")
        else:
            for k, v in no.items():
                text(where, f"no[{k}]", v, 220)
                total += len(v) if isinstance(v, str) else 0
        if total > 1600:
            W.append(f"{where}: {total} chars in total (max 1600, about one minute of reading)")
        if isinstance(m["rule"], str):
            retired_in(where, "rule", m["rule"])
        ids_in(where, "cmp", m.get("cmp"), CM, "comparison")
        ids_in(where, "gl", m.get("gl"), gl_keys, "glossary entry")
        if m["h"] != fingerprint(q):
            E.append(f"{where}: mini-lezione da rileggere: la domanda è cambiata (then: python3 tools/lesson_stamp.py {qid})")
        if not valid_date(m["updated"]):
            E.append(f"{where}: updated must be an ISO date")
    for qid in bank_by_id:
        if int(qid[2:]) >= LESSON_FROM and qid not in QL:
            E.append(f"{qid}: questions from q-{LESSON_FROM:04d} on need a mini-lesson in learn.json")

    # ---------- GlossaryEntry (data-model.md GlossaryEntry) ----------
    names = Counter()
    closed = []
    for k, g in GL.items():
        where = f"glossary {k}"
        if not GL_KEY.match(k):
            E.append(f"{where}: key must be a lowercase slug")
        if not fields(where, g, ("name", "cat", "model", "scope", "one", "has", "hasnt", "rel", "tips", "map", "topics", "refs"),
                      ("short", "feat", "notes", "cmp", "st")):
            continue
        text(where, "name", g["name"], 60)
        names[g["name"]] += 1
        if "short" in g:
            text(where, "short", g["short"], 30)
        if g["cat"] not in CATS:
            E.append(f"{where}: cat must be one of {CATS}")
        if g["model"] not in MODELS:
            E.append(f"{where}: model must be one of {MODELS}")
        if g["scope"] not in SCOPES:
            E.append(f"{where}: scope must be one of {SCOPES}")
        text(where, "one", g["one"], 60)
        if not strs(g["has"], 2, 8, 120):
            W.append(f"{where}: has must be 2-8 strings of at most 120 chars")
        if not strs(g["hasnt"], 1, 6, 120):
            W.append(f"{where}: hasnt must be 1-6 strings of at most 120 chars")
        feat = g.get("feat", [])
        if not isinstance(feat, list) or len(feat) > 10:
            E.append(f"{where}: feat must be a list of at most 10 features")
        else:
            for f in feat:
                if not (isinstance(f, dict) and {"n", "one"} <= set(f) <= {"n", "one", "alias"}
                        and isinstance(f["n"], str) and f["n"].strip() and isinstance(f["one"], str)):
                    E.append(f"{where}: feature must be {{n, one, alias?}}")
                    continue
                text(where, f"feat {f['n']}", f["one"], 60)
                if "alias" in f and not strs(f["alias"]):
                    E.append(f"{where}: feat {f['n']} alias must be a list of strings")
        rel = g["rel"]
        if not isinstance(rel, list) or not all(isinstance(r, dict) and set(r) == {"r", "to"} for r in rel):
            E.append(f"{where}: rel must be a list of {{r, to}}")
        else:
            for r in rel:
                if r["r"] not in RELS:
                    E.append(f"{where}: relation type {r['r']!r} not in {RELS}")
                to = r["to"]
                if not isinstance(to, str) or not (to in gl_keys or (to.startswith("text:") and len(to) > 5)):
                    E.append(f"{where}: relation → {to!r} is neither a glossary key nor 'text:<name>'")
                elif to == k:
                    E.append(f"{where}: relation to itself")
        if not strs(g["tips"], 1, 6, 200):
            W.append(f"{where}: tips must be 1-6 strings of at most 200 chars")
        mp = g["map"]
        if not (isinstance(mp, list) and mp and all(isinstance(x, dict) and set(x) == {"req", "path"}
                                                     and isinstance(x["req"], str) and x["req"].strip()
                                                     and strs(x["path"], 2, 5) for x in mp)):
            E.append(f"{where}: map must be ≥ 1 {{req, path}} with a path of 2-5 steps")
        if "notes" in g and not strs(g["notes"], 0, 4, 240):
            W.append(f"{where}: notes must be 0-4 strings of at most 240 chars")
        if not strs(g["topics"], 1) or any(t not in topics for t in g["topics"]):
            E.append(f"{where}: topics must be ≥ 1 existing topic")
        ids_in(where, "cmp", g.get("cmp"), CM, "comparison")
        refs_ok(where, g["refs"], True)
        if g.get("st", "active") not in ("active", "closed"):
            E.append(f"{where}: st must be 'active' or 'closed'")
        if g.get("st") == "closed":
            closed.append(g["name"])
        for name in ("has", "hasnt", "tips", "notes"):
            for s in g.get(name, []) if isinstance(g.get(name), list) else []:
                if isinstance(s, str) and HTML.search(s):
                    E.append(f"{where}: {name} contains HTML")
    for n, c in names.items():
        if c > 1:
            E.append(f"glossary: name {n!r} used by {c} entries")
    for k, g in GL.items():  # a closed service must never be suggested as the choice
        for s in g.get("tips", []) if isinstance(g, dict) and isinstance(g.get("tips"), list) else []:
            for n in closed:
                if isinstance(s, str) and n in s and not any(w in s.lower() for w in CLOSED_WORDS):
                    W.append(f"glossary {k}: tips cite {n!r} (st: closed) without saying it is retired/closed")

    # ---------- Pattern (specs/025-mit-repo-import/data-model.md "Pattern") ----------
    PT = learn.get("patterns", {})
    if not isinstance(PT, dict):
        E.append("learn.json: patterns must be an object")
        PT = {}
    reqs = Counter()
    for k, pt in PT.items():
        where = f"pattern {k}"
        if not PAT_ID.match(k):
            E.append(f"{where}: id must look like 'p-001'")
        if not fields(where, pt, ("group", "req", "arch", "svc", "trap", "refs"), ("cmp", "origin")):
            continue
        if pt["group"] not in PAT_GROUPS:
            E.append(f"{where}: group must be one of {PAT_GROUPS}")
        text(where, "req", pt["req"], 120)
        text(where, "arch", pt["arch"], 200)
        text(where, "trap", pt["trap"], 200)
        reqs[pt["req"]] += 1
        svc = pt["svc"]
        if not strs(svc, 1) or any(not (x in gl_keys or (x.startswith("text:") and len(x) > 5)) for x in svc):
            E.append(f"{where}: svc must be >= 1 glossary key or 'text:<name>'")
        elif not any(x in gl_keys for x in svc):
            W.append(f"{where}: no svc links to a glossary card")
        ids_in(where, "cmp", pt.get("cmp"), CM, "comparison")
        refs_ok(where, pt["refs"], True)
        if "origin" in pt and pt["origin"] != "mit-saa-c03":  # spec 027: original patterns have no origin
            E.append(f"{where}: origin must be 'mit-saa-c03'")
        for name in ("req", "arch", "trap"):
            if isinstance(pt.get(name), str) and HTML.search(pt[name]):
                E.append(f"{where}: {name} contains HTML")
    for r, c in reqs.items():
        if c > 1:
            E.append(f"patterns: requirement {r!r} used by {c} patterns")
    pn = [int(k[2:]) for k in PT if PAT_ID.match(k)]
    info.append(f"patterns: {len(PT)} · next id p-{max(pn, default=0) + 1:03d}")
    # ---------- Pattern diagrams (spec 027, T062): drawn by tools/pattern_diagrams.py ----------
    pngs = {p.stem: p for p in DIAGRAMS.glob("p-*.png")} if DIAGRAMS.exists() else {}
    for k in PT:
        if k not in pngs:
            E.append(f"pattern {k}: missing diagram public/diagrams/{k}.png (python tools/pattern_diagrams.py {k})")
        elif pngs[k].stat().st_size > DIAGRAM_MAX_BYTES:
            W.append(f"pattern {k}: diagram larger than {DIAGRAM_MAX_BYTES // 1000} KB")
    for k in sorted(set(pngs) - set(PT)):
        W.append(f"public/diagrams/{k}.png: no pattern with this id")
    info.append(f"diagrams: {sum(k in pngs for k in PT)}/{len(PT)}")

    # ---------- FaqItem (data-model.md FaqItem) ----------
    for k, f in FQ.items():
        where = f"faq {k}"
        if not FAQ_ID.match(k):
            E.append(f"{where}: id must look like 'f-001'")
        if not fields(where, f, ("q", "a", "see", "topics")):
            continue
        text(where, "q", f["q"], 140)
        text(where, "a", f["a"], 600)
        if not strs(f["see"], 1) or any(x not in gl_keys and x not in CM for x in f["see"]):
            E.append(f"{where}: see must be ≥ 1 existing glossary key or comparison id")
        if not strs(f["topics"], 1) or any(t not in topics for t in f["topics"]):
            E.append(f"{where}: topics must be ≥ 1 existing topic")

    # ---------- Coverage (FR-014, research R15) ----------
    by_topic = Counter(q["topic"] for q in bank_by_id.values())
    done = Counter(bank_by_id[q]["topic"] for q in QL if q in bank_by_id)
    info.append(f"lessons: {sum(done.values())}/{len(bank_by_id)} questions · topic lessons {len([k for k in TL if k in topics])}/{len(topics)}")
    info.append("lessons by topic: " + " ".join(f"{t} {done[t]}/{by_topic[t]}" for t in topics))
    terms = []
    for g in GL.values():
        if not isinstance(g, dict) or not isinstance(g.get("name"), str):
            continue
        ts = {g["name"], re.sub(r"^(Amazon|AWS) ", "", g["name"])}
        if isinstance(g.get("short"), str):
            ts.add(g["short"])
        for f in g.get("feat", []) if isinstance(g.get("feat"), list) else []:
            if isinstance(f, dict) and isinstance(f.get("n"), str):
                ts.add(f["n"])
                ts.update(a for a in f.get("alias", []) if isinstance(a, str))
        terms.extend(t.lower() for t in ts if len(t) >= 2)

    def mentions(text_, term):
        return term_re(term).search(text_) is not None

    # SC-011: share of the questions whose correct answer cites a service (a card term or a known candidate name)
    # that is covered by a card; answers that name no service (pillars, settings, numbers) are not counted.
    covered = cited = 0
    missing = Counter()
    for q in bank_by_id.values():
        right = " ".join(q["options"][a] for a in q["answers"])
        hit = any(mentions(right, t) for t in terms)
        cands = [c for c in GLOSSARY_CANDIDATES if mentions(right, c)]
        covered += hit
        cited += hit or bool(cands)
        for c in cands:
            if not any(c.lower() == t or c.lower() in t or t in c.lower() for t in terms if len(t) >= 3):
                missing[c] += 1
    pct = covered / cited if cited else 0
    allpct = covered / len(bank_by_id) if bank_by_id else 0
    info.append(f"glossary: {len(GL)} schede · copertura risposte {pct:.0%} ({covered}/{cited} answers that cite a service; "
                f"{allpct:.0%} of all questions) · faq: {len(FQ)} · comparisons: {len(CM)}")
    if missing:
        info.append("glossary: most cited without a card: " + ", ".join(f"{c} ({n})" for c, n in missing.most_common(10)))
    nk = max((int(x[2:]) for x in CM if CMP_ID.match(x)), default=0) + 1
    nf = max((int(x[2:]) for x in FQ if FAQ_ID.match(x)), default=0) + 1
    info.append(f"next ids: k-{nk:03d} · f-{nf:03d}")
    return E, W, info
