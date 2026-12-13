#!/usr/bin/env python3
"""Architecture diagrams of the exam patterns (spec 027, T061).

Draws one PNG per pattern of public/learn.json in public/diagrams/<id>.png with the Python
`diagrams` library (MIT) and Graphviz, using the AWS Architecture Icons that the library bundles
(AWS allows them "to create architecture diagrams"). Each diagram is written by hand below from
the pattern's `arch` field: nodes, clusters and edges. Labels are in English, like the questions.

  python tools/pattern_diagrams.py              draw every pattern
  python tools/pattern_diagrams.py p-014 p-037  draw only these
  python tools/pattern_diagrams.py --check      list patterns without a spec or a PNG

Needs: pip install diagrams (in .venv) and Graphviz (winget install Graphviz.Graphviz).
"""
import importlib
import json
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "public" / "diagrams"
GV = r"C:\Program Files\Graphviz\bin"
if not shutil.which("dot") and os.path.isdir(GV):
    os.environ["PATH"] = GV + os.pathsep + os.environ.get("PATH", "")

MODULES = ["compute", "database", "network", "storage", "security", "integration", "analytics",
           "management", "migration", "ml", "cost", "devtools", "general", "mobile", "enduser"]
EXTRA = {"Users": "diagrams.onprem.client", "Client": "diagrams.onprem.client",
         "Server": "diagrams.onprem.compute", "Internet": "diagrams.onprem.network"}


def icon(name):
    """The node class for a short name, searched in the AWS modules (General as fallback)."""
    if name in EXTRA:
        return getattr(importlib.import_module(EXTRA[name]), name)
    for m in MODULES:
        mod = importlib.import_module("diagrams.aws." + m)
        if hasattr(mod, name):
            return getattr(mod, name)
    raise KeyError(f"unknown icon {name}")


# Spec of each diagram:
#   t: title; n: nodes [(id, Icon, label)]; c: clusters [(label, [ids or nested clusters])];
#   e: edges [(from, to, label, style)] where from/to can be an id or a list of ids;
#   d: direction (TB by default, phone friendly).
S = {}


def P(pid, t, n, e, c=(), d="TB"):
    S[pid] = {"t": t, "n": n, "e": e, "c": list(c), "d": d}


# ---------------------------------------------------------------- security
P("p-001", "S3 encryption with a customer managed KMS key",
  [("app", "EC2", "Application"), ("s3", "S3", "Bucket\ndefault SSE-KMS"),
   ("kms", "KMS", "Customer managed key\nkey policy + rotation"), ("ct", "Cloudtrail", "CloudTrail\nevery key use")],
  [("app", "s3", "PUT / GET"), ("s3", "kms", "GenerateDataKey\nDecrypt"), ("kms", "ct", "", "dashed")])
P("p-002", "Database credentials rotated by Secrets Manager",
  [("app", "EC2", "Application"), ("sm", "SecretsManager", "Secret\nrotation every 30 days"),
   ("fn", "Lambda", "Rotation function"), ("db", "RDS", "RDS database")],
  [("app", "sm", "GetSecretValue"), ("app", "db", "connect"), ("sm", "fn", "schedule"), ("fn", "db", "set new password")])
P("p-003", "AWS WAF web ACL in front of the application",
  [("u", "Users", "Clients"), ("waf", "WAF", "Web ACL\nmanaged rule groups"), ("alb", "ALB", "ALB / CloudFront\n/ API Gateway"),
   ("app", "EC2", "Application")],
  [("u", "waf", "HTTP(S)"), ("waf", "alb", "allowed"), ("alb", "app", "")])
P("p-004", "Shield Advanced on internet-facing resources",
  [("atk", "Internet", "DDoS traffic"), ("sh", "ShieldAdvanced", "Shield Advanced\nSRT + cost protection"),
   ("cf", "CloudFront", "CloudFront"), ("r53", "Route53", "Route 53"), ("alb", "ALB", "ALB / Elastic IP")],
  [("atk", "sh", ""), ("sh", ["cf", "r53", "alb"], "protects")])
P("p-005", "GuardDuty threat detection",
  [("ct", "Cloudtrail", "CloudTrail events"), ("fl", "VPCFlowLogs", "VPC Flow Logs"), ("dns", "Route53", "DNS logs"),
   ("gd", "Guardduty", "GuardDuty"), ("eb", "Eventbridge", "EventBridge rule"), ("sns", "SNS", "Alert")],
  [(["ct", "fl", "dns"], "gd", ""), ("gd", "eb", "finding"), ("eb", "sns", "")])
P("p-006", "Macie finds sensitive data in S3",
  [("b1", "S3", "Bucket A"), ("b2", "S3", "Bucket B"), ("b3", "S3", "Bucket C"), ("mc", "Macie", "Macie\nautomated discovery"),
   ("sh", "SecurityHub", "Findings")],
  [(["b1", "b2", "b3"], "mc", "sample objects"), ("mc", "sh", "PII findings")])
P("p-007", "Inspector continuous vulnerability scanning",
  [("ec2", "EC2", "EC2 instances"), ("ecr", "ECR", "ECR images"), ("fn", "Lambda", "Lambda functions"),
   ("ins", "Inspector", "Inspector"), ("sh", "SecurityHub", "CVE findings")],
  [(["ec2", "ecr", "fn"], "ins", "scan"), ("ins", "sh", "")])
P("p-008", "IAM Identity Center with an external IdP",
  [("u", "Users", "Employees"), ("idp", "GenericSamlToken", "External IdP\nSAML + SCIM"),
   ("ic", "SingleSignOn", "IAM Identity Center\npermission sets"), ("a1", "OrganizationsAccount", "Account dev"),
   ("a2", "OrganizationsAccount", "Account prod")],
  [("u", "idp", "sign in"), ("idp", "ic", "SAML / SCIM"), ("ic", ["a1", "a2"], "role per\npermission set")],
  [("AWS Organizations", ["a1", "a2"])])
P("p-009", "Cognito user pool and identity pool",
  [("app", "MobileClient", "Mobile / web app"), ("up", "Cognito", "User pool\nsign-up, sign-in, MFA"),
   ("ip", "Cognito", "Identity pool"), ("sts", "IAMAWSSts", "Temporary credentials"), ("s3", "S3", "AWS service")],
  [("app", "up", "sign in"), ("up", "ip", "JWT"), ("ip", "sts", "assume role"), ("app", "s3", "call with\ntemp credentials")])
P("p-010", "SCP protects CloudTrail in member accounts",
  [("root", "Organizations", "Organization root\nSCP: Deny StopLogging, DeleteTrail"),
   ("a1", "OrganizationsAccount", "Member account"), ("a2", "OrganizationsAccount", "Member account"),
   ("ct", "Cloudtrail", "Trail keeps logging")],
  [("root", ["a1", "a2"], "applies to all,\nroot user included"), (["a1", "a2"], "ct", "", "dashed")])
P("p-011", "IAM role through an instance profile",
  [("ec2", "EC2", "EC2 instance\ninstance profile"), ("imds", "IAMRole", "IAM role\n(IMDS credentials)"),
   ("ddb", "Dynamodb", "DynamoDB"), ("s3", "S3", "S3")],
  [("ec2", "imds", "temporary credentials"), ("ec2", ["ddb", "s3"], "least privilege")])
P("p-050", "CloudHSM cluster, directly or as a KMS key store",
  [("app", "EC2", "Application"), ("kms", "KMS", "KMS key\n(CloudHSM key store)"),
   ("h1", "CloudHSM", "HSM AZ-a"), ("h2", "CloudHSM", "HSM AZ-b")],
  [("app", "kms", "Encrypt"), ("kms", ["h1", "h2"], ""), ("app", "h1", "PKCS#11\n(direct)", "dashed")],
  [("Customer VPC - single-tenant cluster", ["h1", "h2"])])
P("p-051", "Cross-account use of a customer managed key",
  [("role", "IAMRole", "Role\nIAM policy: kms:Decrypt"), ("kms", "KMS", "Customer managed key\nkey policy allows account B"),
   ("snap", "ElasticBlockStoreEBSSnapshot", "Encrypted snapshot / AMI")],
  [("role", "kms", "Decrypt"), ("snap", "role", "shared", "dashed")],
  [("Account B", ["role"]), ("Account A", ["kms", "snap"])])
P("p-052", "Security Hub aggregates findings",
  [("gd", "Guardduty", "GuardDuty"), ("ins", "Inspector", "Inspector"), ("mc", "Macie", "Macie"),
   ("sh", "SecurityHub", "Security Hub\ndelegated admin\nsecurity standards")],
  [(["gd", "ins", "mc"], "sh", "findings")])
P("p-053", "Network Firewall in an inspection VPC",
  [("s1", "VPC", "Spoke VPC"), ("s2", "VPC", "Spoke VPC"), ("tgw", "TransitGateway", "Transit gateway\nappliance mode"),
   ("nfw", "NetworkFirewall", "Network Firewall\nendpoints (2 AZs)"), ("nat", "NATGateway", "NAT / IGW")],
  [(["s1", "s2"], "tgw", ""), ("tgw", "nfw", ""), ("nfw", "nat", "")],
  [("Inspection VPC", ["nfw", "nat"])])
P("p-054", "Firewall Manager policies across the organization",
  [("fms", "FirewallManager", "Firewall Manager\nadmin account"), ("org", "Organizations", "AWS Organizations"),
   ("waf", "WAF", "WAF rules"), ("sg", "GenericFirewall", "Security groups"), ("nfw", "NetworkFirewall", "Network Firewall")],
  [("fms", "org", "policies"), ("org", ["waf", "sg", "nfw"], "every account,\nnew ones too")])
P("p-055", "Public ACM certificate with DNS validation",
  [("u", "Users", "Browser"), ("cf", "CloudFront", "CloudFront / ALB\nHTTPS, HTTP→HTTPS"), ("acm", "ACM", "ACM certificate\nauto renewal"),
   ("r53", "Route53", "Route 53 CNAME\nDNS validation")],
  [("u", "cf", "HTTPS"), ("acm", "cf", "", "dashed"), ("acm", "r53", "validates")])
P("p-056", "Bucket policy with Deny conditions",
  [("p", "IAMRole", "Request"), ("bp", "IAMPermissions", "Bucket policy\nDeny if not SecureTransport,\nSourceVpce, PrincipalOrgID"),
   ("s3", "S3", "Bucket")],
  [("p", "bp", ""), ("bp", "s3", "allowed only\nif conditions match")])
P("p-057", "Block Public Access kept on by an SCP",
  [("scp", "Organizations", "SCP: deny\nPutAccountPublicAccessBlock"), ("bpa", "S3", "S3 Block Public Access\n(account level)"),
   ("b1", "S3", "Bucket"), ("b2", "S3", "New bucket")],
  [("scp", "bpa", "cannot be turned off"), ("bpa", ["b1", "b2"], "never public")])
P("p-058", "Temporary access with presigned or signed URLs",
  [("app", "Lambda", "Application"), ("u", "Users", "User"), ("s3", "S3", "Private bucket"), ("cf", "CloudFront", "CloudFront\nsigned URL / cookie")],
  [("app", "u", "presigned URL\n(short expiry)"), ("u", "s3", "GET"), ("u", "cf", "signed request", "dashed"), ("cf", "s3", "", "dashed")])
P("p-059", "Parameter Store hierarchy with SecureString",
  [("app", "EC2", "Application"), ("ps", "SystemsManagerParameterStore", "/app/prod/*\nSecureString\n(advanced tier > 4 KB)"),
   ("kms", "KMS", "KMS key")],
  [("app", "ps", "GetParametersByPath"), ("ps", "kms", "decrypt")])
P("p-060", "Systems Manager instead of SSH",
  [("adm", "User", "Administrator"), ("ssm", "SystemsManager", "Systems Manager\nSession Manager,\nRun Command, Patch Manager"),
   ("ec2", "EC2", "Private instances\n(SSM Agent)"), ("logs", "S3", "Session logs\nS3 / CloudWatch")],
  [("adm", "ssm", "console / CLI"), ("ec2", "ssm", "agent connects out"), ("ssm", "logs", "")])
P("p-061", "IMDSv2 with a minimal instance role",
  [("ec2", "EC2", "Instance\nIMDSv2 required\nhop limit 1"), ("role", "IAMRole", "Instance role\nleast privilege"), ("s3", "S3", "Only what it needs")],
  [("ec2", "role", "token + credentials"), ("ec2", "s3", "")])
P("p-062", "Origin reachable only through CloudFront",
  [("u", "Users", "Users"), ("cf", "CloudFront", "CloudFront"), ("s3", "S3", "S3 origin\n(origin access control)"),
   ("alb", "ALB", "ALB origin\nSG: CloudFront prefix list"), ("atk", "Internet", "Direct request")],
  [("u", "cf", ""), ("cf", ["s3", "alb"], ""), ("atk", "alb", "blocked", "dashed")])
P("p-063", "Cross-account access with a role",
  [("app", "IAMRole", "Caller role\nsts:AssumeRole allowed"), ("sts", "IAMAWSSts", "AWS STS"),
   ("role", "IAMRole", "Target role\ntrust policy (+ ExternalId)"), ("s3", "S3", "Resource")],
  [("app", "sts", "AssumeRole"), ("sts", "role", "temporary credentials"), ("role", "s3", "")],
  [("Account A", ["app"]), ("Account B", ["role", "s3"])])
P("p-064", "SCPs and RCPs set the maximum",
  [("root", "Organizations", "Root / OU\nSCP: what principals can do\nRCP: who can reach resources"),
   ("acc", "OrganizationsAccount", "Member account"), ("iam", "IAMPermissions", "IAM policies\n(grant within the limit)")],
  [("root", "acc", "maximum"), ("acc", "iam", "")])
P("p-065", "IAM policy evaluation",
  [("req", "User", "Request"), ("deny", "IAMPermissions", "Explicit Deny\nanywhere? → DENY"),
   ("allow", "IAMPermissions", "Allowed by SCP, boundary,\nidentity or resource policy?"), ("res", "General", "ALLOW or\nimplicit deny")],
  [("req", "deny", ""), ("deny", "allow", "no"), ("allow", "res", "")])
P("p-066", "Attribute-based access control",
  [("idp", "SingleSignOn", "IdP / Identity Center\nsession tag project=alpha"), ("role", "IAMRole", "Role\nPrincipalTag=alpha"),
   ("r1", "EC2", "project=alpha"), ("r2", "EC2", "project=beta")],
  [("idp", "role", ""), ("role", "r1", "tags match"), ("role", "r2", "denied", "dashed")])
P("p-067", "IAM Access Analyzer and the credential report",
  [("aa", "IAMAccessAnalyzer", "IAM Access Analyzer"), ("ext", "S3", "External access\nfindings"),
   ("un", "IAMRole", "Unused access"), ("ct", "Cloudtrail", "CloudTrail activity"), ("pol", "IAMPermissions", "Generated policy")],
  [("aa", ["ext", "un"], ""), ("ct", "aa", ""), ("aa", "pol", "")])
P("p-068", "IAM Roles Anywhere for on-premises servers",
  [("srv", "Server", "On-premises server\nX.509 certificate"), ("ra", "IAMRole", "Roles Anywhere\ntrust anchor = company CA"),
   ("s3", "S3", "Amazon S3")],
  [("srv", "ra", "CreateSession"), ("ra", "srv", "temporary credentials", "dashed"), ("srv", "s3", "upload")])
P("p-069", "Directory Service with on-premises AD",
  [("ad", "Server", "On-premises AD"), ("adc", "AdConnector", "AD Connector\n(proxy, no cache)"),
   ("mad", "ManagedMicrosoftAd", "Managed Microsoft AD\n(trust)"), ("ic", "SingleSignOn", "Identity Center / apps")],
  [("adc", "ad", "forwards"), ("mad", "ad", "trust", "dashed"), ("ic", ["adc", "mad"], "identity source")])
P("p-070", "IAM roles for containers",
  [("task", "ElasticContainerServiceTask", "ECS task\ntask role"), ("pod", "EKS", "EKS pod\nPod Identity / IRSA"),
   ("r1", "IAMRole", "Role A"), ("r2", "IAMRole", "Role B"), ("s3", "S3", "Only its own data")],
  [("task", "r1", ""), ("pod", "r2", ""), (["r1", "r2"], "s3", "")])
P("p-146", "Shared responsibility model",
  [("cust", "Users", "Customer: data, IAM,\nSG rules, guest OS on EC2"), ("ec2", "EC2", "EC2"), ("rds", "RDS", "RDS"),
   ("aws", "General", "AWS: hardware, hosts,\nmanaged runtimes")],
  [("cust", ["ec2", "rds"], "configures"), ("aws", ["ec2", "rds"], "runs", "dashed")])

# ---------------------------------------------------------------- resilience
P("p-012", "RDS Multi-AZ",
  [("app", "EC2", "Application"), ("p", "RDS", "Primary (AZ-a)"), ("s", "RDS", "Standby (AZ-b)")],
  [("app", "p", "same endpoint"), ("p", "s", "synchronous\nreplication"), ("app", "s", "after failover", "dashed")])
P("p-013", "Aurora Global Database",
  [("app1", "EC2", "App Region 1"), ("p", "Aurora", "Primary cluster"), ("s", "Aurora", "Secondary cluster\n(promote on disaster)"),
   ("app2", "EC2", "App Region 2")],
  [("app1", "p", "read/write"), ("p", "s", "storage replication\n< 1 s"), ("app2", "s", "local reads")],
  [("Region 1", ["app1", "p"]), ("Region 2", ["s", "app2"])])
P("p-014", "SQS buffer between tiers",
  [("u", "Users", "Users"), ("alb", "ALB", "ALB"), ("web", "EC2", "Web tier"), ("q", "SQS", "Queue"),
   ("w1", "EC2", "Worker"), ("w2", "EC2", "Worker"), ("asg", "EC2AutoScaling", "Auto Scaling group")],
  [("u", "alb", ""), ("alb", "web", ""), ("web", "q", "SendMessage"), ("q", ["w1", "w2"], "poll"),
   ("asg", "q", "backlog per instance", "dashed")],
  [("Worker tier (scales on backlog)", ["w1", "w2", "asg"])])
P("p-015", "SNS fan-out to SQS queues",
  [("pub", "Lambda", "Producer"), ("sns", "SNS", "SNS topic"), ("q1", "SQS", "Queue A"), ("q2", "SQS", "Queue B"),
   ("q3", "SQS", "Queue C"), ("c1", "Lambda", "Consumer A"), ("c2", "Lambda", "Consumer B"), ("c3", "Lambda", "Consumer C")],
  [("pub", "sns", "publish"), ("sns", ["q1", "q2", "q3"], "copy each"), ("q1", "c1", ""), ("q2", "c2", ""), ("q3", "c3", "")])
P("p-016", "Stateless web tier with external sessions",
  [("alb", "ALB", "ALB"), ("w1", "EC2", "Web"), ("w2", "EC2", "Web"), ("ec", "ElastiCache", "ElastiCache\nsessions"),
   ("ddb", "Dynamodb", "or DynamoDB")],
  [("alb", ["w1", "w2"], "any instance"), (["w1", "w2"], "ec", ""), (["w1", "w2"], "ddb", "", "dashed")])
P("p-017", "ALB and Auto Scaling across two AZs",
  [("u", "Users", "Users"), ("alb", "ALB", "ALB\nhealth checks"), ("a", "EC2", "AZ-a"), ("b", "EC2", "AZ-b"),
   ("asg", "EC2AutoScaling", "Auto Scaling group\nmin 2")],
  [("u", "alb", ""), ("alb", ["a", "b"], ""), ("asg", ["a", "b"], "replaces\nunhealthy", "dashed")])
P("p-018", "AWS Backup with cross-Region and cross-account copies",
  [("res", "EBS", "EBS, RDS, EFS,\nDynamoDB"), ("plan", "Backup", "Backup plan"), ("v1", "Backup", "Vault"),
   ("v2", "Backup", "Vault other Region"), ("v3", "Backup", "Vault backup account")],
  [("plan", "res", "schedule"), ("res", "v1", "recovery points"), ("v1", ["v2", "v3"], "copy")])
P("p-019", "Immutable backups with WORM locks",
  [("bk", "Backup", "Backup vault\nVault Lock (compliance)"), ("s3", "S3", "Bucket\nObject Lock (compliance)"),
   ("adm", "User", "Anyone, root included")],
  [("adm", ["bk", "s3"], "cannot delete\nbefore retention", "dashed")])
P("p-020", "Route 53 failover routing",
  [("u", "Users", "Users"), ("r53", "Route53", "Route 53\nfailover policy"), ("hc", "CloudwatchAlarm", "Health check"),
   ("p", "ALB", "Primary"), ("s", "S3", "Secondary\n(static site / DR)")],
  [("u", "r53", ""), ("r53", "p", "healthy"), ("r53", "s", "unhealthy", "dashed"), ("hc", "p", "", "dashed")])
P("p-021", "Step Functions Standard workflow",
  [("sf", "StepFunctions", "Standard workflow\nRetry / Catch"), ("v", "Lambda", "Validate"), ("c", "Lambda", "Credit check"),
   ("h", "User", "Human approval\n(task token)"), ("n", "SNS", "Notify")],
  [("sf", "v", "1"), ("sf", "c", "2"), ("sf", "h", "3 wait days"), ("sf", "n", "4")])
P("p-088", "S3 Versioning to recover objects",
  [("u", "User", "Delete / overwrite"), ("s3", "S3", "Bucket\nVersioning on"), ("v", "SimpleStorageServiceS3Object", "Previous versions\n(delete marker removable)"),
   ("lc", "S3", "Lifecycle: expire\nnoncurrent after N days")],
  [("u", "s3", ""), ("s3", "v", "kept"), ("lc", "v", "", "dashed")])
P("p-089", "S3 Replication and Multi-Region Access Points",
  [("app", "EC2", "Application"), ("mrap", "S3", "Multi-Region\nAccess Point"), ("a", "S3", "Bucket Region A"),
   ("b", "S3", "Bucket Region B")],
  [("app", "mrap", ""), ("mrap", ["a", "b"], "nearest / failover"), ("a", "b", "replication\n(RTC 15 min)")])
P("p-104", "EBS snapshot lifecycle and protection",
  [("ebs", "EBS", "EBS volumes"), ("dlm", "Backup", "Data Lifecycle Manager\n/ AWS Backup"), ("snap", "ElasticBlockStoreEBSSnapshot", "Snapshots"),
   ("arc", "S3Glacier", "Snapshots Archive"), ("rb", "General", "Recycle Bin")],
  [("dlm", "ebs", "schedule"), ("ebs", "snap", ""), ("snap", "arc", "long retention"), ("snap", "rb", "deleted → kept", "dashed")])
P("p-105", "Spread and partition placement groups",
  [("s1", "EC2", "Rack 1"), ("s2", "EC2", "Rack 2"), ("s3", "EC2", "Rack 3"), ("p1", "EC2Instances", "Partition 1"),
   ("p2", "EC2Instances", "Partition 2")],
  [("s2", "p1", "", "invis")],
  [("Spread: max 7 per AZ, separate hardware", ["s1", "s2", "s3"]), ("Partition: big distributed systems", ["p1", "p2"])])
P("p-112", "Health checks and safe deployments",
  [("alb", "ALB", "ALB health checks\nderegistration delay"), ("asg", "EC2AutoScaling", "Auto Scaling group\ngrace period, hooks"),
   ("old", "EC2", "Old instance"), ("new", "EC2", "New instance\nslow start")],
  [("alb", ["old", "new"], ""), ("asg", "new", "instance refresh"), ("asg", "old", "drain", "dashed")])
P("p-113", "SQS FIFO with message groups",
  [("p", "Lambda", "Producer"), ("q", "SQS", "FIFO queue\ndedup ID\nhigh throughput"), ("g1", "Lambda", "Group: account 1"),
   ("g2", "Lambda", "Group: account 2")],
  [("p", "q", "MessageGroupId"), ("q", "g1", "in order"), ("q", "g2", "in parallel")])
P("p-114", "SQS consumer settings",
  [("q", "SQS", "Queue\nvisibility timeout > processing\nlong polling 20 s"), ("fn", "Lambda", "Consumer\npartial batch response"),
   ("dlq", "SQS", "Dead-letter queue\nmaxReceiveCount")],
  [("q", "fn", "receive"), ("q", "dlq", "after N failures"), ("dlq", "q", "redrive", "dashed")])
P("p-115", "Lambda asynchronous failure destination",
  [("src", "Eventbridge", "Event source\n(async)"), ("fn", "Lambda", "Function\nretry attempts, max age"),
   ("ok", "SNS", "On-success"), ("fail", "SQS", "On-failure\ndestination")],
  [("src", "fn", ""), ("fn", "ok", "", "dashed"), ("fn", "fail", "after retries")])
P("p-118", "EventBridge event routing",
  [("src", "Lambda", "Source"), ("bus", "Eventbridge", "Event bus\nrules + archive"), ("t1", "Lambda", "Target"),
   ("t2", "StepFunctions", "Target"), ("bus2", "Eventbridge", "Other account bus"), ("sch", "EventbridgeScheduler", "Scheduler")],
  [("src", "bus", "PutEvents"), ("bus", ["t1", "t2"], "pattern match"), ("bus", "bus2", "cross-account"), ("sch", "t1", "", "dashed")])
P("p-119", "Managed brokers for existing protocols",
  [("jms", "Server", "JMS / AMQP\nclients"), ("mq", "MQ", "Amazon MQ\nactive/standby"), ("kafka", "Server", "Kafka clients"),
   ("msk", "ManagedStreamingForKafka", "Amazon MSK")],
  [("jms", "mq", ""), ("kafka", "msk", "")])
P("p-121", "Disaster recovery strategies",
  [("br", "Backup", "Backup & restore\nhours"), ("pl", "RDS", "Pilot light\ndata replicated"), ("ws", "EC2", "Warm standby\nscaled down"),
   ("ms", "Route53", "Multi-site\nactive/active")],
  [("br", "pl", "lower RTO"), ("pl", "ws", "lower RTO"), ("ws", "ms", "lower RTO")])
P("p-122", "Cross-Region RDS recovery",
  [("p", "RDS", "Primary"), ("rr", "RDS", "Cross-Region read replica\n(promote on disaster)"), ("bk", "Backup", "Replicated automated\nbackups (PITR)")],
  [("p", "rr", "async"), ("p", "bk", "", "dashed")],
  [("Region 1", ["p"]), ("Region 2", ["rr", "bk"])])
P("p-124", "CloudFormation safe changes",
  [("tpl", "CloudformationTemplate", "Template\nparameters"), ("cs", "CloudformationChangeSet", "Change set"),
   ("st", "CloudformationStack", "Stack\nDeletionPolicy, drift"), ("ss", "Cloudformation", "StackSets\nmany accounts")],
  [("tpl", "cs", "preview"), ("cs", "st", "execute"), ("tpl", "ss", "", "dashed")])
P("p-125", "Elastic Beanstalk blue/green",
  [("u", "Users", "Users"), ("blue", "ElasticBeanstalk", "Blue env (v1)"), ("green", "ElasticBeanstalk", "Green env (v2)")],
  [("u", "blue", "URL now"), ("u", "green", "after URL swap", "dashed")])
P("p-130", "Point-in-time recovery options",
  [("rds", "RDS", "RDS automated backups\nup to 35 days"), ("aur", "Aurora", "Aurora Backtrack\n/ clones"),
   ("ddb", "Dynamodb", "DynamoDB PITR"), ("new", "RDS", "Restored copy")],
  [(["rds", "ddb"], "new", "restore to a\npoint in time"), ("aur", "new", "rewind / clone", "dashed")])
P("p-132", "DynamoDB global tables",
  [("a", "Dynamodb", "Replica Region A"), ("b", "Dynamodb", "Replica Region B"), ("c", "Dynamodb", "Replica Region C"),
   ("app", "EC2", "Local apps")],
  [("app", "a", "read/write"), ("a", "b", "replication"), ("b", "c", "replication")])
P("p-141", "CloudWatch monitoring and recovery",
  [("ec2", "EC2", "Instance\nCloudWatch agent"), ("cw", "Cloudwatch", "Metrics + logs\nmetric filters"),
   ("al", "CloudwatchAlarm", "Alarm"), ("act", "SNS", "Notify / EC2 recover")],
  [("ec2", "cw", "memory, disk, logs"), ("cw", "al", ""), ("al", "act", "")])

# ---------------------------------------------------------------- performance
P("p-022", "DAX in front of DynamoDB",
  [("app", "EC2", "App\nDAX client"), ("dax", "DAX", "DAX cluster\nmicroseconds"), ("ddb", "Dynamodb", "DynamoDB table")],
  [("app", "dax", "GetItem / Query"), ("dax", "ddb", "cache miss")])
P("p-023", "ElastiCache lazy loading in front of RDS",
  [("app", "EC2", "Application"), ("ec", "ElastiCache", "ElastiCache"), ("db", "RDS", "RDS primary"), ("rr", "RDS", "Read replica")],
  [("app", "ec", "1 read cache"), ("app", "db", "2 on miss", "dashed"), ("app", "rr", "reads")])
P("p-024", "RDS Proxy for Lambda",
  [("fn", "Lambda", "Many Lambda\ninvocations"), ("px", "RDS", "RDS Proxy\nconnection pool"), ("db", "Aurora", "RDS / Aurora")],
  [("fn", "px", "many connections"), ("px", "db", "few pooled\nconnections")])
P("p-025", "CloudFront with a private S3 origin",
  [("u", "Users", "Users worldwide"), ("cf", "CloudFront", "CloudFront\nedge cache"), ("s3", "S3", "S3 bucket\norigin access control")],
  [("u", "cf", "HTTPS"), ("cf", "s3", "signed origin\nrequests")])
P("p-026", "Global Accelerator",
  [("u", "Users", "Users"), ("ga", "GlobalAccelerator", "Global Accelerator\n2 static anycast IPs"),
   ("e1", "ALB", "Endpoint group\nRegion 1"), ("e2", "NLB", "Endpoint group\nRegion 2")],
  [("u", "ga", "TCP / UDP"), ("ga", ["e1", "e2"], "AWS backbone,\nfast failover")])
P("p-027", "EFS shared across AZs",
  [("a", "EC2", "AZ-a"), ("b", "EC2", "AZ-b"), ("ma", "Endpoint", "Mount target"), ("mb", "Endpoint", "Mount target"),
   ("efs", "EFS", "EFS file system")],
  [("a", "ma", "NFS"), ("b", "mb", "NFS"), (["ma", "mb"], "efs", "")])
P("p-028", "FSx for Lustre linked to S3",
  [("hpc", "EC2Instances", "HPC compute"), ("fsx", "FsxForLustre", "FSx for Lustre"), ("s3", "S3", "S3 data repository")],
  [("hpc", "fsx", "sub-ms access"), ("fsx", "s3", "lazy load /\nexport")])
P("p-029", "Cluster placement group",
  [("i1", "EC2", "Instance"), ("i2", "EC2", "Instance"), ("i3", "EC2", "Instance")],
  [("i1", "i2", "low latency"), ("i2", "i3", "10+ Gbps")],
  [("One AZ - cluster placement group\nenhanced networking", ["i1", "i2", "i3"])])
P("p-030", "S3 Transfer Acceleration",
  [("u", "Users", "Uploads far away"), ("edge", "CloudFrontEdgeLocation", "Edge location"), ("s3", "S3", "Bucket\nmultipart upload")],
  [("u", "edge", "accelerate endpoint"), ("edge", "s3", "AWS backbone")])
P("p-085", "CloudFront cache efficiency",
  [("u", "Users", "Users"), ("cf", "CloudFront", "Edge cache\ncache policy, TTL"), ("os", "CloudFrontEdgeLocation", "Origin Shield"),
   ("o", "ALB", "Origin")],
  [("u", "cf", ""), ("cf", "os", "miss"), ("os", "o", "fewer requests")])
P("p-086", "Code at the edge",
  [("u", "Users", "Viewer"), ("cff", "CloudFront", "CloudFront Functions\nheaders, URL"), ("le", "Lambda", "Lambda@Edge\nbody, network calls"),
   ("o", "S3", "Origin")],
  [("u", "cff", "viewer request"), ("cff", "le", "origin request"), ("le", "o", "")])
P("p-092", "Fast S3 uploads and downloads",
  [("c", "EC2", "Client"), ("p1", "SimpleStorageServiceS3Object", "Part 1"), ("p2", "SimpleStorageServiceS3Object", "Part 2"),
   ("p3", "SimpleStorageServiceS3Object", "Part 3"), ("s3", "S3", "Bucket\nkeys across prefixes")],
  [("c", ["p1", "p2", "p3"], "parallel"), (["p1", "p2", "p3"], "s3", "")])
P("p-095", "Event-driven processing of S3 uploads",
  [("u", "User", "Upload"), ("s3", "S3", "Bucket"), ("eb", "Eventbridge", "Event notification\n/ EventBridge"), ("fn", "Lambda", "Function\nresource policy")],
  [("u", "s3", ""), ("s3", "eb", "ObjectCreated"), ("eb", "fn", "invoke")])
P("p-098", "FSx file systems by protocol",
  [("win", "Client", "Windows clients\nSMB + AD"), ("fw", "FsxForWindowsFileServer", "FSx for Windows\nMulti-AZ"),
   ("mix", "Server", "NFS / SMB / iSCSI"), ("ontap", "Fsx", "FSx for NetApp ONTAP")],
  [("win", "fw", ""), ("mix", "ontap", "")])
P("p-103", "EBS volume types",
  [("ec2", "EC2", "Instance"), ("gp3", "EBS", "gp3\nIOPS set apart"), ("io2", "EBS", "io2 Block Express\nhighest IOPS"),
   ("st1", "EBS", "st1 / sc1\nsequential"), ("is", "Disk", "Instance store\nscratch")],
  [("ec2", ["gp3", "io2", "st1", "is"], "")])
P("p-107", "EC2 instance families",
  [("m", "EC2", "M general"), ("c", "EC2", "C compute"), ("r", "EC2", "R / X memory"), ("i", "EC2", "I storage"),
   ("p", "EC2", "P / G / Inf\naccelerated"), ("t", "EC2", "T burstable")],
  [("c", "r", "", "invis")], [("Everyday", ["m", "c", "t"]), ("Specialized (Graviton: better price-performance)", ["r", "i", "p"])])
P("p-108", "Faster instance launches",
  [("ib", "EC2ImageBuilder", "EC2 Image Builder"), ("ami", "EC2Ami", "Golden AMI"), ("wp", "EC2AutoScaling", "Warm pool\n(stopped, pre-initialized)"),
   ("live", "EC2", "In service")],
  [("ib", "ami", "builds"), ("ami", "wp", ""), ("wp", "live", "scale out fast")])
P("p-110", "Choosing a load balancer",
  [("http", "Users", "HTTP clients"), ("alb", "ALB", "ALB\npath, host, OIDC"), ("tcp", "Client", "TCP / UDP\nstatic IP"),
   ("nlb", "NLB", "NLB"), ("gw", "GenericFirewall", "Appliances"), ("gwlb", "ElasticLoadBalancing", "GWLB")],
  [("http", "alb", "L7"), ("tcp", "nlb", "L4"), ("gwlb", "gw", "L3")])
P("p-111", "Auto Scaling policies",
  [("cw", "Cloudwatch", "Metric\nCPU / RequestCountPerTarget"), ("asg", "EC2AutoScaling", "Auto Scaling group"),
   ("sched", "CloudwatchEventTimeBased", "Scheduled action"), ("pred", "ApplicationAutoScaling", "Predictive scaling")],
  [("cw", "asg", "target tracking"), ("sched", "asg", "known peaks"), ("pred", "asg", "recurring patterns")])
P("p-116", "Lambda performance settings",
  [("ev", "APIGateway", "Requests"), ("pc", "Lambda", "Provisioned concurrency\n/ SnapStart"), ("fn", "Lambda", "Function\nmemory sets CPU"),
   ("rc", "Lambda", "Reserved concurrency\n(cap / guarantee)")],
  [("ev", "pc", "no cold start"), ("ev", "fn", "", "dashed"), ("rc", "fn", "", "dashed")])
P("p-117", "API front doors",
  [("u", "Users", "Clients"), ("rest", "APIGateway", "REST API\nusage plans, cache"), ("http", "APIGateway", "HTTP API\ncheaper, JWT"),
   ("ws", "APIGateway", "WebSocket API"), ("gql", "Appsync", "AppSync GraphQL"), ("fn", "Lambda", "Backend")],
  [("u", ["rest", "http", "ws", "gql"], ""), (["rest", "http", "ws", "gql"], "fn", "")])
P("p-123", "Edge and on-premises infrastructure",
  [("u", "Users", "Users in a metro"), ("lz", "LocalZones", "Local Zone"), ("dev", "MobileClient", "5G devices"),
   ("wl", "Wavelength", "Wavelength Zone"), ("dc", "Server", "Data center"), ("op", "Outposts", "Outposts")],
  [("u", "lz", "single-digit ms"), ("dev", "wl", ""), ("dc", "op", "local")])
P("p-126", "Database capacity that scales by itself",
  [("app", "EC2", "Application"), ("asv2", "Aurora", "Aurora Serverless v2\nACUs up and down"),
   ("rep", "AuroraInstance", "Replicas\nAurora Auto Scaling"), ("rds", "RDS", "RDS storage\nauto scaling")],
  [("app", "asv2", "writes"), ("app", "rep", "reads")])
P("p-133", "DynamoDB data modeling",
  [("app", "EC2", "Application"), ("t", "DynamodbTable", "Table\nhigh-cardinality key"), ("gsi", "DynamodbGSI", "GSI\nnew access pattern"),
   ("tx", "DynamodbItems", "Transactions")],
  [("app", "t", "GetItem / Query"), ("app", "gsi", "Query"), ("app", "tx", "all-or-nothing", "dashed")])
P("p-134", "DynamoDB Streams and TTL",
  [("t", "Dynamodb", "Table\nTTL attribute"), ("st", "DynamodbStreams", "Stream"), ("fn", "Lambda", "Trigger"),
   ("del", "General", "Expired items\ndeleted free")],
  [("t", "st", "changes"), ("st", "fn", ""), ("t", "del", "", "dashed")])
P("p-135", "ElastiCache with failover",
  [("app", "EC2", "Application"), ("p", "ElasticacheForRedis", "Primary (AZ-a)"), ("r", "ElasticacheForRedis", "Replica (AZ-b)"),
   ("g", "ElastiCache", "Global Datastore\nother Region")],
  [("app", "p", "TLS + AUTH"), ("p", "r", "auto failover"), ("p", "g", "", "dashed")])
P("p-142", "X-Ray tracing",
  [("u", "Users", "Request"), ("api", "APIGateway", "API Gateway"), ("fn", "Lambda", "Lambda"), ("ddb", "Dynamodb", "DynamoDB"),
   ("xr", "XRay", "X-Ray trace map")],
  [("u", "api", ""), ("api", "fn", ""), ("fn", "ddb", ""), (["api", "fn"], "xr", "segments", "dashed")])
P("p-147", "Containers on ECS with Fargate",
  [("u", "Users", "Users"), ("alb", "ALB", "ALB"), ("t1", "Fargate", "Task AZ-a"), ("t2", "Fargate", "Task AZ-b"),
   ("svc", "ECS", "ECS service\nauto scaling"), ("eks", "EKS", "EKS if Kubernetes\nis required")],
  [("u", "alb", ""), ("alb", ["t1", "t2"], ""), ("svc", ["t1", "t2"], "", "dashed")])
P("p-148", "Containers on premises",
  [("ecs", "ECS", "ECS control plane"), ("eks", "EKS", "EKS Anywhere\n/ EKS Distro"), ("dc1", "Server", "Own servers\nECS Anywhere"),
   ("dc2", "Server", "Own Kubernetes")],
  [("ecs", "dc1", "tasks"), ("eks", "dc2", "")])

# ---------------------------------------------------------------- cost
P("p-031", "S3 Intelligent-Tiering",
  [("app", "EC2", "Unknown access\npattern"), ("it", "S3", "Intelligent-Tiering"), ("fa", "S3", "Frequent"), ("ia", "S3", "Infrequent\n(30 days)"),
   ("ar", "S3Glacier", "Archive tiers\n(optional)")],
  [("app", "it", ""), ("it", ["fa", "ia", "ar"], "moves objects\nautomatically")])
P("p-032", "Lifecycle to Glacier Deep Archive",
  [("s3", "S3", "S3 Standard"), ("lc", "S3", "Lifecycle rule"), ("da", "S3GlacierArchive", "Glacier Deep Archive\nhours to restore")],
  [("s3", "lc", ""), ("lc", "da", "after N days")])
P("p-033", "Compute Savings Plan",
  [("sp", "SavingsPlans", "Compute Savings Plan\n$/hour commitment"), ("ec2", "EC2", "EC2 any family\n/ Region"),
   ("fg", "Fargate", "Fargate"), ("fn", "Lambda", "Lambda")],
  [("sp", ["ec2", "fg", "fn"], "discount")])
P("p-034", "Spot capacity for interruptible work",
  [("b", "Batch", "AWS Batch / ASG\nmixed instances"), ("sp", "EC2SpotInstance", "Spot (up to 90% off)"),
   ("od", "EC2", "On-Demand base")],
  [("b", "sp", "most capacity"), ("b", "od", "baseline", "dashed")])
P("p-035", "Compute Optimizer right-sizing",
  [("cw", "Cloudwatch", "Utilization metrics"), ("co", "ComputeOptimizer", "Compute Optimizer"), ("ec2", "EC2", "Smaller / newer type")],
  [("cw", "co", ""), ("co", "ec2", "recommendation")])
P("p-036", "AWS Budgets",
  [("b", "Budgets", "Budget\nforecasted alert"), ("sns", "SNS", "Email / SNS"), ("act", "IAMPermissions", "Budget action\napply policy / stop")],
  [("b", "sns", "80% forecast"), ("b", "act", "100%")])
P("p-037", "Gateway endpoints instead of NAT",
  [("ec2", "EC2", "App"), ("ep", "Endpoint", "Gateway endpoints\n(route table, free)"), ("nat", "NATGateway", "NAT gateway\n(other traffic)"),
   ("s3", "S3", "Amazon S3"), ("ddb", "Dynamodb", "DynamoDB")],
  [("ec2", "ep", ""), ("ep", ["s3", "ddb"], ""), ("ec2", "nat", "", "dashed")],
  [("VPC", [("Private subnet", ["ec2"]), "ep", "nat"])])
P("p-038", "S3 Requester Pays",
  [("own", "User", "Bucket owner\npays storage"), ("s3", "S3", "Bucket\nRequester Pays"), ("req", "Users", "Requesters\npay requests + transfer")],
  [("own", "s3", ""), ("req", "s3", "x-amz-request-payer")])
P("p-039", "Redshift Serverless",
  [("bi", "Quicksight", "BI / SQL users"), ("rs", "Redshift", "Redshift Serverless\npay per RPU-hour"), ("s3", "S3", "Data")],
  [("bi", "rs", "sporadic queries"), ("s3", "rs", "COPY / Spectrum", "dashed")])
P("p-090", "S3 storage classes by access",
  [("std", "S3", "Standard\nfrequent"), ("ia", "S3", "Standard-IA / One Zone-IA\nmonthly, ms"), ("gir", "S3Glacier", "Glacier Instant\nquarterly, ms"),
   ("gfr", "S3GlacierArchive", "Flexible / Deep Archive\nminutes-hours")],
  [("std", "ia", "less access"), ("ia", "gir", ""), ("gir", "gfr", "")])
P("p-091", "S3 Lifecycle rules",
  [("s3", "S3", "Bucket"), ("t", "S3", "Transition\nto cheaper class"), ("x", "General", "Expiration\n(+ noncurrent)"), ("mp", "General", "Abort incomplete\nmultipart uploads")],
  [("s3", ["t", "x", "mp"], "lifecycle rule")])
P("p-093", "S3 cost visibility and bulk changes",
  [("sl", "S3", "Storage Lens\nClass Analysis"), ("inv", "S3", "S3 Inventory\nreport"), ("bo", "S3", "Batch Operations"), ("b", "S3", "Millions of objects")],
  [("sl", "inv", "find savings"), ("inv", "bo", "manifest"), ("bo", "b", "change class / tags")])
P("p-097", "EFS storage tiers",
  [("app", "EC2", "Clients"), ("efs", "EFS", "EFS Standard\nElastic throughput"), ("ia", "EFSInfrequentaccessPrimaryBg", "Infrequent Access"),
   ("ar", "S3Glacier", "Archive")],
  [("app", "efs", "NFS"), ("efs", "ia", "lifecycle"), ("ia", "ar", "lifecycle")])
P("p-106", "Commitment discounts",
  [("ri", "ReservedInstanceReporting", "Reserved Instances\nStandard / Convertible"), ("sp", "SavingsPlans", "EC2 Instance / Database\nSavings Plans"),
   ("ec2", "EC2", "Steady EC2"), ("rds", "RDS", "Steady RDS"), ("cr", "General", "Capacity Reservation\n(capacity, no discount)")],
  [("ri", ["ec2", "rds"], ""), ("sp", ["ec2", "rds"], ""), ("cr", "ec2", "", "dashed")])
P("p-109", "Dedicated Hosts for licenses",
  [("lm", "LicenseManager", "License Manager rules"), ("dh", "EC2", "Dedicated Host\nsockets and cores visible"), ("i", "EC2Instance", "BYOL instances")],
  [("lm", "dh", "stops non-compliant\nlaunches"), ("dh", "i", "")])
P("p-120", "Lambda for sporadic work",
  [("ev", "EventbridgeScheduler", "Event or\nschedule"), ("fn", "Lambda", "Lambda\npay per request + ms"), ("s3", "S3", "Result")],
  [("ev", "fn", "invoke"), ("fn", "s3", "")])
P("p-128", "Database cost controls",
  [("dev", "RDS", "Dev DB: stop when idle\n(max 7 days)"), ("snap", "ElasticBlockStoreEBSSnapshot", "Snapshot + delete\nfor long breaks"),
   ("prod", "RDS", "24/7 DB: Reserved"), ("aur", "Aurora", "Heavy I/O:\nI/O-Optimized")],
  [("dev", "snap", "", "dashed")])
P("p-131", "DynamoDB capacity modes",
  [("spiky", "Users", "Unpredictable traffic"), ("od", "Dynamodb", "On-demand"), ("steady", "Users", "Steady traffic"),
   ("prov", "Dynamodb", "Provisioned\n+ auto scaling\n+ reserved")],
  [("spiky", "od", ""), ("steady", "prov", "")])
P("p-143", "Cost visibility",
  [("tags", "CostManagement", "Cost allocation tags"), ("ce", "CostExplorer", "Cost Explorer"), ("cur", "CostAndUsageReport", "Data Exports (CUR)"),
   ("ath", "Athena", "Athena SQL"), ("ad", "CostManagement", "Cost Anomaly Detection")],
  [("tags", ["ce", "cur"], ""), ("cur", "ath", ""), ("ce", "ad", "", "dashed")])
P("p-144", "Cut idle resources",
  [("sch", "EventbridgeScheduler", "Instance Scheduler\nworking hours"), ("ec2", "EC2", "Stop out of hours"), ("ebs", "EBS", "Delete unattached\nvolumes"),
   ("gp3", "EBS", "gp2 → gp3")],
  [("sch", "ec2", ""), ("ebs", "gp3", "", "dashed")])
P("p-145", "Consolidated billing",
  [("mgmt", "Organizations", "Management account\none bill"), ("a1", "OrganizationsAccount", "Account"), ("a2", "OrganizationsAccount", "Account"),
   ("sp", "SavingsPlans", "RIs / Savings Plans\nshared")],
  [("mgmt", ["a1", "a2"], ""), ("sp", ["a1", "a2"], "discounts apply", "dashed")])

# ---------------------------------------------------------------- networking
P("p-040", "Transit Gateway with segmented route tables",
  [("prod", "VPC", "Prod VPCs"), ("dev", "VPC", "Dev VPCs"), ("sh", "VPC", "Shared services"),
   ("tgw", "TransitGateway", "Transit gateway\nroute table per segment"), ("dc", "Server", "On premises")],
  [(["prod", "dev"], "tgw", ""), ("tgw", "sh", "both reach"), ("tgw", "dc", "VPN / DX", "dashed")])
P("p-041", "Direct Connect with VPN backup",
  [("dc", "Server", "Data center"), ("dx", "DirectConnect", "Direct Connect\nconsistent"), ("vpn", "SiteToSiteVpn", "Site-to-Site VPN\nbackup"),
   ("vgw", "VpnGateway", "VGW / TGW"), ("vpc", "VPC", "VPCs")],
  [("dc", "dx", "primary"), ("dc", "vpn", "backup", "dashed"), (["dx", "vpn"], "vgw", ""), ("vgw", "vpc", "")])
P("p-042", "PrivateLink endpoint service",
  [("c", "EC2", "Consumer app"), ("ie", "Endpoint", "Interface endpoint"), ("nlb", "NLB", "NLB"), ("svc", "EC2", "Service")],
  [("c", "ie", ""), ("ie", "nlb", "PrivateLink"), ("nlb", "svc", "")],
  [("Consumer VPC (CIDR may overlap)", ["c", "ie"]), ("Provider VPC", ["nlb", "svc"])])
P("p-043", "VPC sharing with AWS RAM",
  [("own", "OrganizationsAccount", "Network account\nowns the VPC"), ("ram", "RAM", "AWS RAM share"), ("sub", "PrivateSubnet", "Shared subnets"),
   ("a1", "EC2", "Account A resources"), ("a2", "RDS", "Account B resources")],
  [("own", "ram", ""), ("ram", "sub", ""), (["a1", "a2"], "sub", "launch into", "dashed")])
P("p-071", "Block an IP range",
  [("atk", "Internet", "Bad IP range"), ("nacl", "Nacl", "NACL rule 50 DENY\n(before allows)"), ("waf", "WAF", "WAF IP set\nBlock"),
   ("alb", "ALB", "ALB"), ("app", "EC2", "Instances")],
  [("atk", "nacl", "", "dashed"), ("atk", "waf", "", "dashed"), ("waf", "alb", ""), ("alb", "app", "")])
P("p-072", "Security group references between tiers",
  [("u", "Users", "Internet :443"), ("alb", "ALB", "sg-alb"), ("app", "EC2", "sg-app\nfrom sg-alb"), ("db", "RDS", "sg-db\nfrom sg-app :3306")],
  [("u", "alb", ""), ("alb", "app", ""), ("app", "db", "")])
P("p-073", "Stateful SG, stateless NACL",
  [("c", "Client", "Client :51515"), ("nacl", "Nacl", "NACL (stateless)\nin 443, out 1024-65535"), ("sg", "GenericFirewall", "SG (stateful)\nin 443 only"),
   ("srv", "EC2", "Server :443")],
  [("c", "nacl", "request"), ("nacl", "sg", ""), ("sg", "srv", ""), ("srv", "c", "response", "dashed")])
P("p-074", "One NAT gateway per AZ",
  [("pa", "EC2", "Private AZ-a"), ("pb", "EC2", "Private AZ-b"), ("na", "NATGateway", "NAT AZ-a"), ("nb", "NATGateway", "NAT AZ-b"),
   ("igw", "InternetGateway", "Internet gateway")],
  [("pa", "na", ""), ("pb", "nb", ""), (["na", "nb"], "igw", "")])
P("p-075", "Interface endpoints for AWS services",
  [("app", "EC2", "Private instances\n(no NAT)"), ("ie", "Endpoint", "Interface endpoints\nprivate DNS"), ("sns", "SNS", "SNS"), ("sm", "SecretsManager", "Secrets Manager"),
   ("dc", "Server", "On premises\nvia DX / VPN")],
  [("app", "ie", "HTTPS"), ("ie", ["sns", "sm"], "PrivateLink"), ("dc", "ie", "", "dashed")])
P("p-076", "Endpoint policy against exfiltration",
  [("app", "EC2", "Instances"), ("ep", "Endpoint", "VPC endpoint\npolicy: only corp buckets"), ("ok", "S3", "corp-data ✓"), ("no", "S3", "other bucket ✗")],
  [("app", "ep", ""), ("ep", "ok", ""), ("ep", "no", "denied", "dashed")])
P("p-077", "VPC peering is not transitive",
  [("a", "VPC", "VPC A"), ("b", "VPC", "VPC B"), ("c", "VPC", "VPC C")],
  [("a", "b", "peering"), ("b", "c", "peering"), ("a", "c", "no route\n(needs own peering)", "dashed")])
P("p-078", "Hybrid DNS with Route 53 Resolver",
  [("dns", "Server", "On-premises DNS"), ("in", "Route53", "Inbound endpoint"), ("out", "Route53", "Outbound endpoint\n+ forwarding rule"),
   ("res", "Route53HostedZone", "VPC Resolver\nprivate hosted zone")],
  [("dns", "in", "queries for AWS names"), ("in", "res", ""), ("res", "out", "corp domain"), ("out", "dns", "")])
P("p-079", "Remote access for employees",
  [("u1", "User", "Employee laptop"), ("cvpn", "ClientVpn", "Client VPN\nnetwork access"), ("vpc", "VPC", "Private subnets"),
   ("u2", "User", "Employee browser"), ("va", "General", "Verified Access\nper app, no VPN"), ("app", "ALB", "Internal app")],
  [("u1", "cvpn", "OpenVPN"), ("cvpn", "vpc", ""), ("u2", "va", "identity + device"), ("va", "app", "")])
P("p-080", "Gateway Load Balancer for appliances",
  [("vpc", "VPC", "Spoke VPCs"), ("gwe", "Endpoint", "GWLB endpoint"), ("gwlb", "ElasticLoadBalancing", "Gateway Load Balancer"),
   ("a1", "GenericFirewall", "Appliance"), ("a2", "GenericFirewall", "Appliance")],
  [("vpc", "gwe", "routes"), ("gwe", "gwlb", ""), ("gwlb", ["a1", "a2"], "GENEVE")],
  [("Inspection VPC", ["gwlb", "a1", "a2"])])
P("p-081", "Subnet sizing and IPAM",
  [("ipam", "VPC", "VPC IPAM\npools"), ("vpc", "VPC", "VPC\n+ secondary CIDR"), ("s1", "PrivateSubnet", "Subnet /24\n251 usable"),
   ("s2", "PrivateSubnet", "Subnet /24\n5 reserved")],
  [("ipam", "vpc", "allocates"), ("vpc", ["s1", "s2"], "")])
P("p-082", "Public subnet and IPv6 egress",
  [("igw", "InternetGateway", "Internet gateway"), ("pub", "EC2", "Public instance\nroute 0.0.0.0/0 → IGW"), ("eigw", "InternetGateway", "Egress-only IGW"),
   ("v6", "EC2", "IPv6 instance\noutbound only")],
  [("pub", "igw", "both ways"), ("v6", "eigw", "out only")])
P("p-083", "Network analysis tools",
  [("ra", "VPC", "Reachability Analyzer\none path"), ("naa", "VPC", "Network Access Analyzer\nunintended access"),
   ("fl", "VPCFlowLogs", "VPC Flow Logs\nreal traffic")],
  [], [("No traffic needed", ["ra", "naa"]), ("Recorded traffic", ["fl"])])
P("p-084", "VPC Lattice service network",
  [("c", "EC2", "Client service"), ("sn", "General", "Service network\nauth policy"), ("s1", "Lambda", "Service A"), ("s2", "ECS", "Service B")],
  [("c", "sn", ""), ("sn", ["s1", "s2"], "target groups")])
P("p-087", "Route 53 routing policies",
  [("u", "Users", "Users"), ("r53", "Route53", "Route 53\nlatency, geolocation,\nweighted, failover"), ("e1", "ALB", "Region A"), ("e2", "ALB", "Region B")],
  [("u", "r53", "DNS"), ("r53", ["e1", "e2"], "policy decides")])

# ---------------------------------------------------------------- data, storage, migration
P("p-044", "Athena on a partitioned data lake",
  [("s3", "S3", "S3 Parquet\npartitioned"), ("glue", "GlueDataCatalog", "Glue Data Catalog"), ("ath", "Athena", "Athena\npay per TB scanned"),
   ("u", "Users", "Analysts")],
  [("glue", "s3", "crawler", "dashed"), ("u", "ath", "SQL"), ("ath", "glue", "schema"), ("ath", "s3", "reads less data")])
P("p-045", "Kinesis Data Streams with several consumers",
  [("p", "Users", "Clickstream"), ("kds", "KinesisDataStreams", "Data stream\nshards, retention"), ("c1", "Lambda", "Fraud"),
   ("c2", "Lambda", "Recommendations"), ("c3", "Lambda", "Analytics\n(replay)")],
  [("p", "kds", "partition key"), ("kds", ["c1", "c2", "c3"], "enhanced fan-out")])
P("p-046", "Data Firehose delivery",
  [("src", "Users", "Producers"), ("fh", "KinesisDataFirehose", "Data Firehose\nbuffer, Parquet"), ("s3", "S3", "S3"), ("rs", "Redshift", "Redshift / OpenSearch")],
  [("src", "fh", ""), ("fh", "s3", ""), ("fh", "rs", "", "dashed")])
P("p-047", "Database migration with DMS",
  [("src", "Server", "Source DB\non premises"), ("sct", "DMS", "Schema Conversion\n(engine change)"), ("dms", "DMS", "DMS\nfull load + CDC"),
   ("tgt", "Aurora", "Target DB")],
  [("src", "sct", "", "dashed"), ("src", "dms", ""), ("dms", "tgt", "ongoing changes")])
P("p-048", "DataSync online transfer",
  [("nas", "Server", "NFS / SMB share"), ("ag", "DatasyncAgent", "DataSync agent"), ("ds", "Datasync", "DataSync"),
   ("s3", "S3", "S3"), ("efs", "EFS", "EFS / FSx")],
  [("nas", "ag", ""), ("ag", "ds", "encrypted"), ("ds", ["s3", "efs"], "")])
P("p-049", "Lake Formation permissions",
  [("u", "Users", "Analysts"), ("lf", "LakeFormation", "Lake Formation\ntable / column grants"), ("cat", "GlueDataCatalog", "Glue Data Catalog"),
   ("s3", "S3", "Data lake")],
  [("u", "lf", ""), ("lf", "cat", ""), ("cat", "s3", "")])
P("p-099", "Storage Gateway types",
  [("app", "Server", "On-premises apps"), ("fg", "StorageGateway", "S3 File Gateway\nNFS / SMB"), ("vg", "StorageGatewayCachedVolume", "Volume Gateway\niSCSI"),
   ("tg", "StorageGatewayVirtualTapeLibrary", "Tape Gateway"), ("s3", "S3", "S3 / Glacier")],
  [("app", ["fg", "vg", "tg"], ""), (["fg", "vg", "tg"], "s3", "")])
P("p-100", "Transfer Family",
  [("p", "Users", "Partners\nSFTP / FTPS / AS2"), ("tf", "TransferForSftp", "Transfer Family server\nidentity provider"), ("s3", "S3", "S3 / EFS")],
  [("p", "tf", ""), ("tf", "s3", "")])
P("p-101", "Application Migration Service",
  [("src", "Server", "Source servers"), ("mgn", "MigrationAndTransfer", "Application Migration\nService"), ("stg", "EBS", "Staging area\n(continuous replication)"),
   ("ec2", "EC2", "Test / cutover\ninstances")],
  [("src", "mgn", "block-level"), ("mgn", "stg", ""), ("stg", "ec2", "launch")])
P("p-102", "The 7 Rs of migration",
  [("app", "Server", "Application\nportfolio"), ("rh", "EC2", "Rehost"), ("rp", "RDS", "Replatform"), ("rf", "Lambda", "Refactor"),
   ("other", "General", "Retire, retain,\nrelocate, repurchase")],
  [("app", ["rh", "rp", "rf", "other"], "")])
P("p-129", "Purpose-built databases",
  [("ddb", "Dynamodb", "DynamoDB\nkey-value"), ("doc", "DocumentDB", "DocumentDB\nMongoDB"), ("ks", "KeyspacesManagedApacheCassandraService", "Keyspaces\nCassandra"),
   ("nep", "Neptune", "Neptune\ngraph"), ("ts", "Timestream", "Timestream\ntime series")],
  [("doc", "nep", "", "invis")], [("Key-value and documents", ["ddb", "doc", "ks"]), ("Graph and time series", ["nep", "ts"])])
P("p-136", "Big data processing",
  [("s3", "S3", "Data in S3"), ("emr", "EMR", "EMR transient cluster\nSpot task nodes"), ("glue", "Glue", "Glue jobs\nbookmarks"), ("out", "S3", "Results")],
  [("s3", ["emr", "glue"], ""), (["emr", "glue"], "out", "")])
P("p-137", "Managed AI services",
  [("in", "Users", "Images, documents,\ntext, audio"), ("rek", "Rekognition", "Rekognition"), ("tx", "Textract", "Textract"), ("cp", "Comprehend", "Comprehend"),
   ("sm", "Sagemaker", "SageMaker AI\ncustom models")],
  [("in", ["rek", "tx", "cp"], ""), ("in", "sm", "", "dashed")])
P("p-138", "Log search with OpenSearch",
  [("cw", "CloudwatchLogs", "CloudWatch Logs\nsubscription filter"), ("fh", "KinesisDataFirehose", "Data Firehose"), ("os", "AmazonOpensearchService", "OpenSearch Service\nDashboards")],
  [("cw", "fh", ""), ("fh", "os", "")])
P("p-149", "SaaS and third-party data ingestion",
  [("sf", "General", "Salesforce / SaaS"), ("af", "General", "AppFlow\nscheduled flow"), ("dx", "General", "Data Exchange\nsubscription"), ("s3", "S3", "S3")],
  [("sf", "af", ""), ("af", "s3", ""), ("dx", "s3", "revisions")])

# ---------------------------------------------------------------- storage and governance extras
P("p-094", "S3 access points",
  [("t1", "Users", "Team A"), ("t2", "Users", "Team B"), ("ap1", "S3AccessPoints", "Access point A\nown policy"),
   ("ap2", "S3AccessPoints", "Access point B\nVPC origin"), ("s3", "S3", "Shared bucket")],
  [("t1", "ap1", ""), ("t2", "ap2", ""), (["ap1", "ap2"], "s3", "")])
P("p-096", "S3 server-side encryption options",
  [("s3", "S3", "Bucket"), ("sse", "S3", "SSE-S3\n(default)"), ("kms", "KMS", "SSE-KMS / DSSE-KMS\nkey control + audit"), ("c", "Client", "SSE-C\nkey sent each request")],
  [("s3", ["sse", "kms", "c"], "")])
P("p-127", "Securing RDS",
  [("app", "EC2", "Application\nIAM auth token"), ("db", "RDS", "RDS encrypted\nrds.force_ssl"), ("kms", "KMS", "KMS key"), ("sm", "SecretsManager", "Managed master\npassword")],
  [("app", "db", "TLS"), ("db", "kms", "", "dashed"), ("db", "sm", "", "dashed")])
P("p-139", "Organization CloudTrail",
  [("org", "Organizations", "All accounts"), ("ct", "Cloudtrail", "Organization trail\nlog file validation"), ("s3", "S3", "Log archive bucket"),
   ("lake", "Cloudtrail", "CloudTrail Lake\nSQL"), ("ins", "CloudwatchAlarm", "Insights")],
  [("org", "ct", ""), ("ct", "s3", ""), ("ct", ["lake", "ins"], "", "dashed")])
P("p-140", "AWS Config with auto remediation",
  [("res", "EC2", "Resources"), ("cfg", "Config", "Config rules\nconformance packs"), ("auto", "SystemsManagerAutomation", "SSM Automation\nremediation"),
   ("agg", "Config", "Aggregator\nmany accounts")],
  [("cfg", "res", "evaluates"), ("cfg", "auto", "noncompliant"), ("auto", "res", "fix", "dashed"), ("cfg", "agg", "", "dashed")])

G = {"dpi": "100", "pad": "0.3", "nodesep": "0.45", "ranksep": "0.55", "fontsize": "15", "bgcolor": "white",
     "fontname": "Sans-Serif"}
NA = {"fontsize": "12", "fontname": "Sans-Serif"}
EA = {"fontsize": "11", "fontname": "Sans-Serif"}


def draw(pid, spec):
    from diagrams import Cluster, Diagram, Edge
    OUT.mkdir(parents=True, exist_ok=True)
    nodes, made = {r[0]: r for r in spec["n"]}, {}

    def node(i):
        if i not in made:
            _, cls, label = nodes[i]
            made[i] = icon(cls)(label)
        return made[i]

    def cluster(label, members):
        with Cluster(label):
            for m in members:
                if isinstance(m, tuple):
                    cluster(*m)
                else:
                    node(m)

    title = f"{pid}  ·  {spec['t']}"
    with Diagram(title, filename=str(OUT / pid), outformat="png", show=False, direction=spec["d"],
                 graph_attr=G, node_attr=NA, edge_attr=EA):
        for c in spec["c"]:
            cluster(*c)
        for i in nodes:
            node(i)
        for e in spec["e"]:
            a, b, label = e[0], e[1], e[2] if len(e) > 2 else ""
            style = e[3] if len(e) > 3 else "solid"
            src = [node(x) for x in a] if isinstance(a, list) else node(a)
            dst = [node(x) for x in b] if isinstance(b, list) else node(b)
            if isinstance(src, list):
                for s in src:
                    s >> Edge(label=label, style=style) >> dst
            else:
                src >> Edge(label=label, style=style) >> dst


def main(argv):
    patterns = json.loads((ROOT / "public" / "learn.json").read_text(encoding="utf-8"))["patterns"]
    if "--check" in argv:
        miss = [p for p in patterns if p not in S]
        nopng = [p for p in patterns if not (OUT / f"{p}.png").exists()]
        print(f"specs: {len(patterns) - len(miss)}/{len(patterns)} missing: {' '.join(miss) or '-'}")
        print(f"png:   {len(patterns) - len(nopng)}/{len(patterns)} missing: {' '.join(nopng) or '-'}")
        return 1 if miss or nopng else 0
    ids = [a for a in argv if a.startswith("p-")] or list(patterns)
    bad = [p for p in ids if p not in S]
    if bad:
        print("no diagram spec for:", " ".join(bad))
        return 1
    for p in ids:
        draw(p, S[p])
        print("drew", p)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
