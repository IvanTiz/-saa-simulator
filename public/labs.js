// Interactive labs (specs/025-mit-repo-import, research R8, data-model.md "Lab").
// Each lab is a pure function run(input) → {result, steps[]}, testable in Node (tests/labs_unit.mjs),
// plus a small form rendered in the links sheet. Rules verified on the AWS documentation (refs);
// prices and discounts are editable parameters, never hard-coded truths.
// Inspired by the playbooks of the open SAA-C03 repository (MIT, see credits.txt).

const D = "https://docs.aws.amazon.com/";
const ORIGIN = "mit-saa-c03";
const num = (v, d = 0) => { const n = Number(v); return Number.isFinite(n) ? n : d; };
const yes = v => v === true || v === "yes";
const r2 = n => Math.round(n * 100) / 100;

/* ---------- 1. IAM: evaluation of a request ---------- */
function runIam(i) {
  const steps = [];
  const cross = i.account === "cross";
  if (yes(i.deny)) {
    steps.push("An explicit Deny in any policy → the request is denied (an explicit deny overrides any allow).");
    return { result: "Deny", steps };
  }
  steps.push("No explicit Deny in any policy.");
  if (i.scp === "deny") {
    steps.push("An SCP of the organization does not allow the action → denied (SCPs set the maximum for the account).");
    return { result: "Deny", steps };
  }
  steps.push(i.scp === "allow" ? "The SCPs allow the action." : "The account is not in an organization with SCPs.");
  const rb = yes(i.resource), ib = yes(i.identity);
  if (cross) {
    steps.push("Cross-account request: the identity-based policy in the requester's account AND the resource-based policy in the resource's account must both allow.");
    if (!ib || !rb) {
      steps.push(`${!ib ? "The identity-based policy does not allow" : "The resource-based policy does not allow"} → implicit deny.`);
      return { result: "Deny", steps };
    }
  } else if (rb) {
    steps.push("Same account: the resource-based policy allows the principal → allowed (for a principal named by ARN, boundaries and session policies do not limit it).");
    return { result: "Allow", steps };
  } else if (!ib) {
    steps.push("No identity-based or resource-based policy allows the action → implicit deny (the default).");
    return { result: "Deny", steps };
  } else {
    steps.push("The identity-based policy allows the action.");
  }
  if (i.boundary === "deny") {
    steps.push("The permissions boundary does not include the action → denied (a boundary never grants, it only limits).");
    return { result: "Deny", steps };
  }
  if (i.boundary === "allow") steps.push("The permissions boundary includes the action.");
  if (i.session === "deny") {
    steps.push("The session policy does not include the action → denied.");
    return { result: "Deny", steps };
  }
  if (i.session === "allow") steps.push("The session policy includes the action.");
  steps.push("Every applicable policy type allows the action → allowed.");
  return { result: "Allow", steps };
}

/* ---------- 2. Security group and network ACL: path of a TCP request ---------- */
function runSgNacl(i) {
  const steps = [], port = num(i.port, 443);
  if (i.naclIn !== "allow") {
    steps.push(`NACL inbound: the lowest-numbered rule that matches port ${port} is a Deny → the request is dropped before the instance.`);
    return { result: "Blocked at the network ACL (inbound)", steps };
  }
  steps.push(`NACL inbound: the first matching rule (lowest number) allows port ${port}.`);
  if (!yes(i.sgIn)) {
    steps.push(`Security group: no inbound rule allows port ${port} (security groups only have allow rules) → dropped.`);
    return { result: "Blocked at the security group", steps };
  }
  steps.push("Security group: an inbound rule allows the port. Security groups are stateful: the response is allowed automatically.");
  if (i.naclOut !== "allow") {
    steps.push("NACL outbound: NACLs are stateless, and no rule allows the client's ephemeral ports (for example 1024-65535) → the response is dropped.");
    return { result: "Response blocked at the network ACL (outbound)", steps };
  }
  steps.push("NACL outbound: a rule allows the ephemeral ports 1024-65535, so the response leaves the subnet.");
  return { result: "Connection works in both directions", steps };
}

/* ---------- 3. CIDR: subnet size and overlap ---------- */
const ipNum = s => { const p = String(s).trim().split("."); if (p.length !== 4) return null;
  const n = p.map(Number); if (n.some(x => !Number.isInteger(x) || x < 0 || x > 255)) return null;
  return ((n[0] << 24) >>> 0) + (n[1] << 16) + (n[2] << 8) + n[3]; };
export function parseCidr(s) {
  const m = /^\s*([\d.]+)\/(\d{1,2})\s*$/.exec(String(s || ""));
  if (!m) return null;
  const ip = ipNum(m[1]), p = Number(m[2]);
  if (ip === null || p < 0 || p > 32) return null;
  const size = 2 ** (32 - p), start = ip - (ip % size);
  return { start, end: start + size - 1, prefix: p, size };
}
function runCidr(i) {
  const steps = [], vpc = parseCidr(i.vpc), sp = num(i.subnet, 24);
  if (!vpc) return { result: "Invalid VPC CIDR", steps: ["Write the block as a.b.c.d/nn, for example 10.0.0.0/16."] };
  if (vpc.prefix < 16 || vpc.prefix > 28) {
    steps.push(`A VPC block must be between /16 and /28; /${vpc.prefix} is not allowed.`);
    return { result: "Invalid VPC size", steps };
  }
  steps.push(`VPC /${vpc.prefix} = ${vpc.size.toLocaleString("en-US")} addresses.`);
  if (sp < vpc.prefix || sp > 28) {
    steps.push(`A subnet must be between /${vpc.prefix} (the VPC size) and /28; /${sp} is not possible here.`);
    return { result: "Invalid subnet size", steps };
  }
  const total = 2 ** (32 - sp), usable = total - 5, count = 2 ** (sp - vpc.prefix);
  steps.push(`Subnet /${sp} = 2^(32-${sp}) = ${total} addresses.`);
  steps.push(`AWS reserves 5 addresses in every subnet (the first four and the last) → ${usable} usable.`);
  steps.push(`The VPC holds at most ${count} subnets of this size.`);
  let result = `${usable} usable addresses per subnet · up to ${count} subnets`;
  if (String(i.peer || "").trim()) {
    const peer = parseCidr(i.peer);
    if (!peer) steps.push("The second CIDR is not valid.");
    else {
      const overlap = peer.start <= vpc.end && vpc.start <= peer.end;
      steps.push(overlap ? `${i.peer} overlaps ${i.vpc}: VPC peering cannot be created and routing between them is ambiguous.`
        : `${i.peer} does not overlap ${i.vpc}: peering or Transit Gateway routing is possible.`);
      result += overlap ? " · overlap with the second CIDR" : " · no overlap";
    }
  }
  return { result, steps };
}

/* ---------- 4. Disaster recovery strategy ---------- */
const DR = [
  ["Backup and restore", "data is restored from backups and the infrastructure is created at failover; lowest cost."],
  ["Pilot light", "data is replicated continuously and core services run; the application tier is switched off and must be started and scaled before it can serve requests."],
  ["Warm standby", "a scaled-down but fully functional copy runs and can serve traffic at once, then scales out."],
  ["Multi-site active/active", "the workload runs in several Regions at the same time; recovery time and data loss near zero for most disasters; highest cost."],
];
function runDr(i) {
  const steps = [], rto = i.rto || "hours", rpo = i.rpo || "hours";
  let k;
  if (yes(i.both) || rto === "zero") {
    k = 3;
    steps.push(yes(i.both) ? "Both Regions must serve users in normal operation → only active/active does this."
      : "Recovery time near zero → the workload must already run in both Regions.");
  } else if (rto === "minutes") {
    k = 2; steps.push("Recovery in minutes → a copy must already be able to serve traffic (scaled down).");
  } else if (rto === "tens" || rpo !== "hours") {
    k = 1; steps.push(rto === "tens" ? "Recovery in tens of minutes or a few hours → start and scale the application tier at failover."
      : "Data loss must be small, so backups taken every few hours are not enough → data replicated continuously.");
  } else {
    k = 0; steps.push("Recovery in hours with data loss of hours accepted → restoring from backups is enough.");
  }
  steps.push(`${DR[k][0]}: ${DR[k][1]}`);
  steps.push("Choose the cheapest strategy that meets both targets: each step up costs more because more runs all the time.");
  return { result: DR[k][0], steps };
}

/* ---------- 5. CloudWatch alarm, M out of N ---------- */
function runAlarm(i) {
  const steps = [], thr = num(i.threshold, 80), n = Math.max(1, Math.floor(num(i.n, 5))), m = Math.min(n, Math.max(1, Math.floor(num(i.m, 3))));
  const pts = String(i.points || "").split(",").map(s => s.trim()).slice(-n);
  while (pts.length < n) pts.unshift("");
  const vals = pts.map(s => (s === "" || s === "-" ? null : num(s, null)));
  const miss = i.missing || "missing";
  steps.push(`Window: the last ${n} periods (oldest first): ${vals.map(v => (v === null ? "missing" : v)).join(", ")}. Breaching = greater than ${thr}.`);
  const present = vals.filter(v => v !== null);
  if (!present.length && miss === "missing") {
    steps.push("All data points in the evaluation range are missing and missing data is treated as missing → INSUFFICIENT_DATA.");
    return { result: "INSUFFICIENT_DATA", steps };
  }
  if (vals.some(v => v === null)) {
    if (miss === "ignore") {
      steps.push("Missing data is treated as ignore → the alarm keeps its current state.");
      return { result: "Current state kept", steps };
    }
    steps.push(miss === "breaching" ? "Missing data points count as breaching." : miss === "notBreaching" ? "Missing data points count as not breaching (good)."
      : "Missing data points are left out; the present ones are evaluated.");
  }
  const breach = vals.reduce((a, v) => a + (v === null ? (miss === "breaching" ? 1 : 0) : v > thr ? 1 : 0), 0);
  steps.push(`${breach} of ${n} data points are breaching; ${m} are needed (datapoints to alarm = ${m} out of ${n}).`);
  return { result: breach >= m ? "ALARM" : "OK", steps };
}

/* ---------- 6. EC2 purchase mix ---------- */
function runBuy(i) {
  const steps = [], price = num(i.price, 0.2), base = num(i.base, 10), peak = num(i.peak, 0), hours = num(i.peakHours, 0);
  const sp = Math.min(72, Math.max(0, num(i.spDiscount, 40))), spot = Math.min(90, Math.max(0, num(i.spotDiscount, 70)));
  const H = 730, od = (base * H + peak * hours * 30) * price;
  steps.push(`All On-Demand: (${base} × 730 h + ${peak} × ${hours} h × 30 days) × ${price} $/h = ${r2(od)} $/month.`);
  const baseCost = base * H * price * (1 - sp / 100);
  steps.push(`Baseline that runs 24/7 → Savings Plan at ${sp}% off (AWS: "up to 72%"): ${r2(baseCost)} $/month.`);
  const peakCost = peak * hours * 30 * price * (yes(i.interruptible) ? 1 - spot / 100 : 1);
  steps.push(yes(i.interruptible) ? `Interruptible peak → Spot at ${spot}% off (AWS: "up to 90%"): ${r2(peakCost)} $/month.`
    : `Peak that cannot be interrupted → On-Demand (no commitment for a few hours a day): ${r2(peakCost)} $/month.`);
  const mix = baseCost + peakCost;
  steps.push(`Mix: ${r2(mix)} $/month, ${od ? Math.round((1 - mix / od) * 100) : 0}% less than all On-Demand.`);
  return { result: `${r2(mix)} $/month (On-Demand ${r2(od)})`, steps };
}

/* ---------- 7. Network or physical transfer ---------- */
function runTransfer(i) {
  const steps = [], tb = num(i.tb, 100), mbps = num(i.mbps, 1000), use = Math.min(100, Math.max(1, num(i.util, 80))), limit = num(i.days, 7);
  const days = (tb * 8e6) / (mbps * (use / 100) * 86400);
  steps.push(`Days = TB × 8 × 10^6 Mb ÷ (Mbps × utilization × 86,400 s) = ${tb} × 8,000,000 ÷ (${mbps} × ${use / 100} × 86,400) = ${r2(days)} days.`);
  if (days <= limit) {
    steps.push(`${r2(days)} days fit the ${limit}-day window → transfer over the network, for example with AWS DataSync (integrity checks, scheduling, bandwidth limits).`);
    return { result: `Network: ${r2(days)} days`, steps };
  }
  steps.push(`${r2(days)} days exceed the ${limit}-day window. Options: more bandwidth (for example a faster Direct Connect link), or a physical transfer.`);
  steps.push("AWS Snowball is closed to new customers: do not choose it. AWS Data Transfer Terminal (physical locations where you bring your own storage devices) is available only to Enterprise Support customers.");
  return { result: `Too slow over the network: ${r2(days)} days`, steps };
}

/* ---------- 8. Athena cost ---------- */
function runAthena(i) {
  const steps = [], price = num(i.price, 5), gb = num(i.gb, 500), q = num(i.queries, 100);
  const comp = Math.min(1, Math.max(0.01, num(i.compression, 1))), cols = Math.min(1, Math.max(0.01, num(i.columns, 1))), part = Math.min(1, Math.max(0.01, num(i.partitions, 1)));
  const min = 10 / 1024; // 10 MB minimum per query, in GB
  const per = g => Math.max(g, min);
  const before = per(gb) / 1024 * price * q * 30, scanned = gb * comp * cols * part, after = per(scanned) / 1024 * price * q * 30;
  steps.push(`Athena bills the data scanned (price parameter: ${price} $ per TB), with a minimum of 10 MB per query.`);
  steps.push(`Today: ${gb} GB per query × ${q} queries × 30 days = ${r2(before)} $/month.`);
  steps.push(`Compression (×${comp}), columnar format read only for the needed columns (×${cols}) and partitions that skip unneeded data (×${part}) → ${r2(scanned)} GB per query.`);
  steps.push(`After: ${r2(after)} $/month (${before ? Math.round((1 - after / before) * 100) : 0}% less).`);
  return { result: `${r2(after)} $/month instead of ${r2(before)}`, steps };
}

/* ---------- 9. Kinesis Data Streams shards (provisioned mode) ---------- */
function runKinesis(i) {
  const steps = [], rps = num(i.records, 1000), kb = num(i.kb, 1), cons = Math.max(1, Math.floor(num(i.consumers, 1)));
  const mbIn = (rps * kb) / 1024;
  const wMb = Math.ceil(mbIn / 1), wRec = Math.ceil(rps / 1000);
  steps.push(`Write: ${rps} records/s × ${kb} KB = ${r2(mbIn)} MB/s → ${wMb} shard(s) for 1 MB/s each, ${wRec} for 1,000 records/s each.`);
  let rd = 0;
  if (yes(i.efo)) steps.push(`Enhanced fan-out: each consumer gets its own 2 MB/s per shard, so ${cons} consumers do not add shards.`);
  else {
    rd = Math.ceil((mbIn * cons) / 2);
    steps.push(`Shared read: ${cons} consumer(s) × ${r2(mbIn)} MB/s = ${r2(mbIn * cons)} MB/s, and each shard gives 2 MB/s shared by all → ${rd} shard(s).`);
  }
  const shards = Math.max(1, wMb, wRec, rd);
  steps.push(`Shards needed = the largest of these numbers = ${shards}.`);
  return { result: `${shards} shard(s)`, steps };
}

/* ---------- catalogue ---------- */
const S = (k, label, opts, def) => ({ k, label, type: "select", opts, def });
const N = (k, label, def, step = "any") => ({ k, label, type: "number", def, step });
const X = (k, label, def) => ({ k, label, type: "text", def });
const YN = [["no", "No"], ["yes", "Yes"]];

export const LABS = {
  iam: { id: "iam", topic: "iam", title: "Valutazione di una richiesta IAM", origin: ORIGIN, run: runIam,
    rule: "Explicit deny → SCPs → resource-based policy → identity-based policy → permissions boundary → session policy; default is deny.",
    refs: [D + "IAM/latest/UserGuide/reference_policies_evaluation-logic_policy-eval-denyallow.html", D + "IAM/latest/UserGuide/reference_policies_evaluation-logic-cross-account.html"],
    inputs: [S("account", "Account", [["same", "Same account"], ["cross", "Cross-account"]], "same"), S("deny", "Explicit Deny in any policy", YN, "no"),
      S("scp", "SCP", [["none", "No organization"], ["allow", "Allows"], ["deny", "Does not allow"]], "none"),
      S("identity", "Identity-based policy allows", YN, "yes"), S("resource", "Resource-based policy allows", YN, "no"),
      S("boundary", "Permissions boundary", [["none", "None"], ["allow", "Includes the action"], ["deny", "Does not include it"]], "none"),
      S("session", "Session policy", [["none", "None"], ["allow", "Includes the action"], ["deny", "Does not include it"]], "none")] },
  sgnacl: { id: "sgnacl", topic: "sgnacl", title: "Percorso di un pacchetto: SG e NACL", origin: ORIGIN, run: runSgNacl,
    rule: "Security groups are stateful with allow rules only; network ACLs are stateless, evaluated from the lowest rule number, and need outbound ephemeral ports.",
    refs: [D + "vpc/latest/userguide/vpc-network-acls.html", D + "vpc/latest/userguide/custom-network-acl.html"],
    inputs: [N("port", "Destination port", 443, "1"), S("naclIn", "NACL inbound, first matching rule", [["allow", "Allow"], ["deny", "Deny"]], "allow"),
      S("sgIn", "Security group allows the port inbound", YN, "yes"),
      S("naclOut", "NACL outbound for ports 1024-65535", [["allow", "Allow"], ["deny", "Deny / no rule"]], "allow")] },
  cidr: { id: "cidr", topic: "vpc", title: "CIDR, subnet e sovrapposizioni", origin: ORIGIN, run: runCidr,
    rule: "VPC and subnet blocks /16 to /28; 5 reserved addresses per subnet; overlapping CIDRs cannot be peered.",
    refs: [D + "vpc/latest/userguide/subnet-sizing.html", D + "vpc/latest/userguide/vpc-cidr-blocks.html"],
    inputs: [X("vpc", "VPC CIDR", "10.0.0.0/16"), N("subnet", "Subnet prefix (/nn)", 24, "1"), X("peer", "Second VPC CIDR (optional)", "")] },
  dr: { id: "dr", topic: "dr", title: "Strategia di disaster recovery", origin: ORIGIN, run: runDr,
    rule: "Pick the cheapest strategy that meets RTO and RPO: backup and restore → pilot light → warm standby → multi-site active/active.",
    refs: [D + "whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html"],
    inputs: [S("rto", "Recovery time (RTO)", [["hours", "Hours"], ["tens", "Tens of minutes"], ["minutes", "Minutes"], ["zero", "Near zero"]], "hours"),
      S("rpo", "Data loss (RPO)", [["hours", "Hours"], ["minutes", "Seconds to minutes"], ["zero", "Near zero"]], "hours"),
      S("both", "Both Regions serve users normally", YN, "no")] },
  alarm: { id: "alarm", topic: "mon", title: "Allarme CloudWatch M su N", origin: ORIGIN, run: runAlarm,
    rule: "ALARM when M of the last N data points breach; missing data: missing (default), notBreaching, breaching or ignore.",
    refs: [D + "AmazonCloudWatch/latest/monitoring/alarm-evaluation.html", D + "AmazonCloudWatch/latest/monitoring/alarms-and-missing-data.html"],
    inputs: [N("threshold", "Threshold (greater than)", 80), N("n", "Evaluation periods (N)", 5, "1"), N("m", "Datapoints to alarm (M)", 3, "1"),
      X("points", "Data points, oldest first (- = missing)", "85, 70, 90, 60, 88"),
      S("missing", "Treat missing data as", [["missing", "missing"], ["notBreaching", "notBreaching"], ["breaching", "breaching"], ["ignore", "ignore"]], "missing")] },
  buy: { id: "buy", topic: "cost", title: "Mix d'acquisto EC2", origin: ORIGIN, run: runBuy,
    rule: "Steady 24/7 baseline → Savings Plans or Reserved Instances; interruptible extra capacity → Spot; short unpredictable peaks → On-Demand.",
    refs: ["https://aws.amazon.com/savingsplans/", "https://aws.amazon.com/ec2/spot/"],
    inputs: [N("price", "On-Demand price $/h (your Region)", 0.2), N("base", "Instances 24/7", 10, "1"), N("peak", "Extra instances at peak", 6, "1"),
      N("peakHours", "Peak hours per day", 8), S("interruptible", "Peak work can be interrupted", YN, "yes"),
      N("spDiscount", "Savings Plan discount % (max 72)", 40), N("spotDiscount", "Spot discount % (max 90)", 70)] },
  transfer: { id: "transfer", topic: "files", title: "Rete o trasferimento fisico", origin: ORIGIN, run: runTransfer,
    rule: "Days = TB × 8 × 10^6 ÷ (Mbps × utilization × 86,400); if it fits the window use the network (DataSync), else more bandwidth or a physical transfer.",
    refs: [D + "datasync/latest/userguide/what-is-datasync.html", D + "datatransferterminal/latest/userguide/what-is-dtt.html"],
    inputs: [N("tb", "Data (TB)", 100), N("mbps", "Link (Mbps)", 1000), N("util", "Usable share of the link %", 80), N("days", "Window (days)", 7)] },
  athena: { id: "athena", topic: "data", title: "Costo di Amazon Athena", origin: ORIGIN, run: runAthena,
    rule: "Athena bills per data scanned (10 MB minimum per query): compress, use a columnar format such as Parquet and partition the data.",
    refs: ["https://aws.amazon.com/athena/pricing/", D + "athena/latest/ug/performance-tuning.html"],
    inputs: [N("price", "$ per TB scanned (pricing page example: 5)", 5), N("gb", "GB scanned per query today", 500), N("queries", "Queries per day", 100),
      N("compression", "Compression factor (e.g. 0.3)", 1), N("columns", "Share of columns read (columnar)", 1), N("partitions", "Share of partitions read", 1)] },
  kinesis: { id: "kinesis", topic: "msg", title: "Shard di Kinesis Data Streams", origin: ORIGIN, run: runKinesis,
    rule: "Per shard: write 1 MB/s or 1,000 records/s; read 2 MB/s shared by all consumers, or 2 MB/s per consumer with enhanced fan-out.",
    refs: [D + "streams/latest/dev/service-sizes-and-limits.html", D + "streams/latest/dev/enhanced-consumers.html"],
    inputs: [N("records", "Records per second", 3000), N("kb", "Average record size (KB)", 1), N("consumers", "Consumers", 3, "1"), S("efo", "Enhanced fan-out", YN, "no")] },
};

/* ---------- rendering (links sheet) ---------- */
const esc = s => String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const host = u => { try { return new URL(u).pathname.split("/").filter(Boolean).slice(-1)[0].replace(/\.html$/, "").replace(/[-_]/g, " ") || new URL(u).hostname; } catch { return u; } };
function field(l, f) {
  const id = `lab-${l.id}-${f.k}`;
  const ctl = f.type === "select"
    ? `<select id="${id}" data-k="${f.k}">${f.opts.map(([v, t]) => `<option value="${v}"${v === f.def ? " selected" : ""}>${esc(t)}</option>`).join("")}</select>`
    : `<input id="${id}" data-k="${f.k}" type="${f.type === "number" ? "number" : "text"}"${f.type === "number" ? ` inputmode="decimal" step="${f.step}"` : ""} value="${esc(f.def)}">`;
  return `<label class="labf" for="${id}"><span>${esc(f.label)}</span>${ctl}</label>`;
}
export function labHTML(id) {
  const l = LABS[id]; if (!l) return "";
  return `<div class="lab" data-labid="${id}"><p class="labr"><b>Rule:</b> ${esc(l.rule)}</p>`
    + `<div class="labin">${l.inputs.map(f => field(l, f)).join("")}</div>`
    + `<button class="btn pri" data-labrun="${id}">Calcola</button>`
    + `<div class="labout" aria-live="polite"></div>`
    + `<div class="src labsrc">${l.refs.map(u => `<a href="${esc(u)}" target="_blank" rel="noopener">${esc(host(u))} ↗</a>`).join("")}`
    + `<a href="credits.txt" target="_blank" rel="noopener">Ispirato a: repository open SAA-C03 (MIT) ↗</a></div>`
    + `<button class="btn" data-top="${l.topic}">Pratica su questo argomento</button></div>`;
}
export function labInput(root) {
  const o = {};
  for (const el of root.querySelectorAll("[data-k]")) o[el.dataset.k] = el.value;
  return o;
}
export function labResultHTML(res) {
  return `<p class="labres"><b>Risultato:</b> ${esc(res.result)}</p><ol class="labsteps">${res.steps.map(s => `<li>${esc(s)}</li>`).join("")}</ol>`;
}
// Wires the "Calcola" button of a lab rendered inside root (the sheet body).
export function labBind(root) {
  const box = root.querySelector(".lab"); if (!box) return;
  const run = () => { const l = LABS[box.dataset.labid]; box.querySelector(".labout").innerHTML = labResultHTML(l.run(labInput(box))); };
  box.querySelector("[data-labrun]").addEventListener("click", run);
}
