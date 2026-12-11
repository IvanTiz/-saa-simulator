"""Reasoning type (`kind`) and qualifier (`qual`) of a question (docs/specs/024-question-types-gaps.md).

Shared by validate.py (consistency checks) and classify.py (proposals). The final value of each
question is reviewed by hand; these rules only propose it and catch inconsistencies.
"""
import re

KINDS = ("service", "qualifier", "config", "troubleshoot", "migration", "concept")
QUALS = ("cost", "overhead", "secure", "available", "performance", "fastest", "none")

KIND_IT = {"service": "Scelta del servizio", "qualifier": "Architettura con qualificatore",
           "config": "Policy e configurazioni", "troubleshoot": "Troubleshooting",
           "migration": "Migrazione e ibrido", "concept": "Concetto e principio"}

# Wording that justifies each qualifier (searched in the question text, case-insensitive).
QUAL_RE = {
    "cost": r"\b(most|more) cost[- ]effective|least (expensive|costly)|lowest (possible |overall )?cost|cheapest"
            r"|minimi[sz]e (the )?costs?|reduce (the )?costs?|(lower|lowest) (storage |compute )?costs?|most economical|cost[- ]optimi[sz]"
            r"|reduc\w* .{0,30}costs?.{0,25}\bMOST\b|costs? .{0,25}reduc\w* .{0,10}\bMOST\b",
    "overhead": r"least (operational|management|administrative|maintenance) (overhead|effort)|least amount of (operational|management)"
                r"|(minimal|lowest|minimum) operational overhead|without (managing|having to manage)|no (servers|infrastructure) to manage"
                r"|minimi[sz]e (the )?operational|least (amount of )?(ongoing )?maintenance|most manageable|least custom code",
    "secure": r"\bmost secure\b|\bmore secure\b|securely as possible|least privilege|most secured|most protection",
    "available": r"highly available|high(est)? availability|most (resilient|reliable|available)|fault[- ]toleran|resilien",
    "performance": r"(lowest|least|minimal|minimum|reduce|lower) latency|best performance|most performant|highest performance"
                   r"|improve (the )?performance|maximi[sz]e (the )?throughput|highest (possible )?throughput|most improve|most responsive"
                   r"|time .{0,20}reduced .{0,5}\bMOST\b",
    "fastest": r"\bfastest\b|\bquickest\b|least (amount of )?time|least (development )?effort|fewest changes|least (number of )?changes"
               r"|minimal (code |application )?changes|as quickly as possible|least amount of (development|change|effort)|minimum (amount of )?effort"
               r"|least disruption",
}
# MOST/LEAST that ask for a choice under a constraint; "MOST likely (cause/fix)" is not a qualifier.
UPPER_QUAL = re.compile(r"\b(MOST|LEAST)\b(?! likely)")

CONFIG_RE = re.compile(
    r'"Effect"|"Action"|\bCIDR\b|\d+\.\d+\.\d+\.\d+/\d+|route table|bucket policy|IAM policy|key policy|trust policy'
    r"|\bSCPs?\b|service control polic|permissions boundar|security group rule|network ACL|\bNACL\b|listener rule"
    r"|lifecycle (rule|policy|configuration)|parameter group|condition key|aws:[A-Za-z]+|\brule number|ephemeral port"
    r"|resource-based policy|identity-based policy|policy (below|above|that (allows|denies|grants))|following (policy|rule|configuration)"
    r"|\bpriority \d+|\b(base|weight) \d+|capacity provider strategy|evaluation periods|datapoints to alarm|event pattern"
    r"|Cache-Control|max-age|\bTTL\b|Time to Live|appliance mode|health check interval|healthy threshold", re.I)
# Troubleshooting = an observed malfunction to explain or fix (not a requirement such as "if an AZ fails").
TROUBLE_RE = re.compile(
    r"\b(cannot|can't|unable to|not (working|able to|reachable|receiving|loading|accessible)|(is|are) denied|access denied"
    r"|(receives?|returns?|gets?|shows?|throws?) (an |\w+ )?errors?|errors? (when|in the logs)|times? out|timed out"
    r"|(is|are) (very )?slow|fails? to|keeps? failing|stopped working|hung)\b", re.I)
TROUBLE_ASK = re.compile(r"\b(cause|why|fix|reason|what happens|went wrong|root cause)\b", re.I)
MIGRATION_RE = re.compile(
    r"on-premises|on premises|data cent(er|re)|\bmigrat\w*|\bhybrid\b|Direct Connect|Site-to-Site|DataSync|Storage Gateway"
    r"|Transfer Family|Snowball|Data Transfer Terminal|rehost|lift[- ]and[- ]shift", re.I)
CONCEPT_RE = re.compile(
    r"design principle|\bpillar\b|Well-Architected|which (statement|statements)|which .{0,40}(is|are) (true|correct)"
    r"|what (is|are) the (benefit|difference)|how .{0,40}(behaves|works)|shared responsibility", re.I)


def text_of(q):
    return q["question"]


def ask(q):
    """The final sentence of the stem: the actual request, where the qualifier usually is."""
    parts = re.split(r"(?<=[.?!])\s+", q["question"].strip())
    return parts[-1] if parts else q["question"]


def qual_matches(qual, text):
    return qual == "none" or re.search(QUAL_RE[qual], text, re.I) is not None


def propose_qual(q):
    for scope in (ask(q), text_of(q)):
        for k in ("cost", "overhead", "fastest", "secure", "performance", "available"):
            if re.search(QUAL_RE[k], scope, re.I):
                return k
    return "none"


def kind_signals(q):
    t = text_of(q)
    s = {k: bool(r.search(t)) for k, r in (("concept", CONCEPT_RE), ("config", CONFIG_RE), ("migration", MIGRATION_RE))}
    s["troubleshoot"] = bool(TROUBLE_ASK.search(ask(q))) or (bool(TROUBLE_RE.search(t)) and propose_qual(q) == "none")
    return s


def propose_kind(q, qual):
    s = kind_signals(q)
    for k in ("concept", "config", "troubleshoot", "migration"):
        if s[k]:
            return k
    return "qualifier" if qual != "none" else "service"


def uncertain(q):
    """More than one structural signal: needs a human decision."""
    return sum(kind_signals(q).values()) >= 2
