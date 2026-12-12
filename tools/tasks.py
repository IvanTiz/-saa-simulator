"""Exam guide task statement (`task`) of a question (specs/026-exam-guide-coverage, research R2).

Shared by classify.py (--tasks proposals). validate.py only checks that the task exists in
public/guide.json and belongs to the question's domain; the value of each question is reviewed by
hand, these rules only propose it.

Method: a default task per (domain, topic) plus keyword signals per task, searched in the stem and in
the correct answer(s). The default scores DEFAULT_BONUS; each matching signal scores 1. A proposal is
"uncertain" when the signals pick a task different from the default, or when there is no default and
the two best tasks tie.
"""
import re

DEFAULT_BONUS = 2

# Default task for (domain, topic); topics not listed have no default in that domain.
DEFAULT = {
    1: {"iam": "1.1",
        "sec": "1.2", "vpc": "1.2", "sgnacl": "1.2", "conn": "1.2", "edge": "1.2", "elb": "1.2", "cont": "1.2",
        "ec2": "1.2", "msg": "1.2", "iac": "1.2",
        "s3": "1.3", "mon": "1.3", "db": "1.3", "ddb": "1.3", "files": "1.3", "ebs": "1.3", "data": "1.3",
        "dr": "1.3", "cost": "1.3"},
    2: {"msg": "2.1", "cont": "2.1", "ec2": "2.1",
        "dr": "2.2", "mon": "2.2", "elb": "2.2", "db": "2.2", "ddb": "2.2", "s3": "2.2", "files": "2.2", "ebs": "2.2",
        "edge": "2.2", "iac": "2.2", "infra": "2.2", "conn": "2.2", "vpc": "2.2"},
    3: {"s3": "3.1", "ebs": "3.1", "files": "3.1", "ec2": "3.2", "cont": "3.2", "msg": "3.2",
        "db": "3.3", "ddb": "3.3", "vpc": "3.4", "conn": "3.4", "edge": "3.4", "elb": "3.4", "infra": "3.4",
        "data": "3.5"},
    4: {"s3": "4.1", "files": "4.1", "ebs": "4.1", "ec2": "4.2", "cont": "4.2", "elb": "4.2", "msg": "4.2",
        "db": "4.3", "ddb": "4.3", "vpc": "4.4", "conn": "4.4", "edge": "4.4"},
}

_S = {
    "1.1": r"\bSCPs?\b|service control polic|Organizations|Control Tower|Identity Center|federat|SAML|AssumeRole|cross-account"
           r"|permissions boundar|root user|\bMFA\b|multi-factor|IAM (user|role|group|polic)|least privilege|shared responsibility"
           r"|\bABAC\b|trust policy|Directory Service|Active Directory|switch role",
    "1.2": r"\bWAF\b|Shield|DDoS|security group|network ACL|\bNACL|private subnet|public subnet|NAT gateway|VPN|Direct Connect"
           r"|VPC endpoint|interface endpoint|gateway endpoint|PrivateLink|GuardDuty|Cognito|Inspector|Secrets Manager|Parameter Store"
           r"|SQL injection|Network Firewall|Firewall Manager|credentials|Session Manager|bastion",
    "1.3": r"encrypt|\bKMS\b|key polic|certificate|\bACM\b|Macie|backup|retention|retain|Object Lock|WORM|classif|CloudHSM"
           r"|rotat|lifecycle|complian|audit|CloudTrail|AWS Config|Lake Formation|data access|sensitive|\bPII\b",
    "2.1": r"decoupl|loosely|\bSQS\b|\bSNS\b|EventBridge|microservice|serverless|\bLambda\b|container|API Gateway|Step Functions"
           r"|cach|event-driven|stateless|session|horizontal|scal(e|es|ing|able) (out|up|independently)|spik|burst|queue|Transfer Family|read replica",
    "2.2": r"highly available|high availability|fault[- ]toleran|failover|fail over|disaster|\bRPO\b|\bRTO\b|Multi-AZ|backup"
           r"|durab|replicat|resilien|outage|single point|recover|health check|standby|X-Ray|AWS Health|Availability Zones? (fails?|goes down)"
           r"|Region (fails?|goes down|outage)|without (any )?(downtime|interruption)|legacy|cannot be (changed|modified)",
    "3.1": r"\bS3\b|\bEBS\b|\bEFS\b|FSx|\bIOPS\b|gp3|io2|Storage Gateway|File Gateway|object storage|file system|block storage|instance store",
    "3.2": r"\bEC2\b|instance type|instance family|Auto Scaling|\bLambda\b|Fargate|AWS Batch|\bECS\b|\bEKS\b|container|placement group|compute",
    "3.3": r"database|\bRDS\b|Aurora|DynamoDB|ElastiCache|\bDAX\b|read replica|RDS Proxy|Neptune|DocumentDB|Keyspaces|Timestream|MemoryDB",
    "3.4": r"CloudFront|Global Accelerator|Route 53|load balancer|\bALB\b|\bNLB\b|subnet|Direct Connect|VPN|PrivateLink|Transit Gateway"
           r"|peering|latency for (users|customers)|edge location|Local Zone|Wavelength|Outposts",
    "3.5": r"Kinesis|Firehose|\bGlue\b|Athena|Lake Formation|QuickSight|Amazon Quick|\bEMR\b|ingest|stream|data lake|Parquet|DataSync"
           r"|\bMSK\b|Kafka|OpenSearch|Redshift|AppFlow|Data Exchange|ETL|clickstream|analytics",
    "4.1": r"\bS3\b|\bEBS\b|\bEFS\b|FSx|Glacier|storage class|Intelligent-Tiering|lifecycle|Requester Pays|archiv|snapshot|Storage Gateway"
           r"|DataSync|Transfer Family|\bst1\b|\bsc1\b|gp3|storage",
    "4.2": r"\bEC2\b|Spot|Reserved Instance|Savings Plan|\bLambda\b|Fargate|instance type|instance family|Auto Scaling|hibernat"
           r"|Compute Optimizer|load balancer|right-?siz|compute|container",
    "4.3": r"database|\bRDS\b|Aurora|DynamoDB|ElastiCache|\bDAX\b|read replica|Redshift|capacity unit|on-demand capacity|provisioned capacity"
           r"|Timestream|Keyspaces|DocumentDB",
    "4.4": r"NAT|data transfer|Direct Connect|VPN|CloudFront|VPC endpoint|gateway endpoint|interface endpoint|peering|Transit Gateway"
           r"|Global Accelerator|inter-AZ|cross-AZ|between (Availability Zones|Regions)|egress|bandwidth|Route 53|DNS",
}
SIGNALS = {t: re.compile(rx, re.I) for t, rx in _S.items()}


def text_of(q):
    return q["question"] + " " + " ".join(q["options"][a] for a in q["answers"])


def scores(q):
    d = str(q["domain"])
    t = text_of(q)
    s = {task: len(rx.findall(t)) for task, rx in SIGNALS.items() if task.startswith(d + ".")}
    default = DEFAULT.get(q["domain"], {}).get(q["topic"])
    if default:
        s[default] += DEFAULT_BONUS
    return s, default


def propose_task(q):
    s, default = scores(q)
    return max(s, key=lambda k: (s[k], k == default))


def uncertain(q):
    s, default = scores(q)
    best = propose_task(q)
    ranked = sorted(s.values(), reverse=True)
    tie = len(ranked) > 1 and ranked[0] == ranked[1]
    return (default is not None and best != default) or (default is None and tie)
