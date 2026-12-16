// Unit test of the final-week exam composition (specs/028-final-week-exam, research R2-R3, SC-001, SC-002).
// 100 compositions on random progress plus targeted cases. Run: node tests/final_unit.mjs
import { readFileSync } from "node:fs";
import { SRC, CAP, composeFinal } from "../public/final.js";

const bank = JSON.parse(readFileSync(new URL("../public/bank.json", import.meta.url), "utf8"));
const BY = Object.fromEntries(bank.map(q => [q.id, q]));
const MIX = {1: 20, 2: 17, 3: 15, 4: 13}, RCAP = {1: 8, 2: 7, 3: 6, 4: 5};
const fails = [];
const fail = (name, msg) => fails.push(`${name}: ${msg}`);

// mulberry32: seeded random numbers in [0, 1)
const seeded = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s);
  t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };

const compose = (p, seed) => composeFinal({bank, qs: p.qs || {}, wrong: p.wrong || [], topics: p.topics || {}, mix: MIX, rnd: seeded(seed)});

// data-model.md "Validazioni"
function valid(name, out, p) {
  if (!Array.isArray(out) || out.length !== 65) return fail(name, `length ${out?.length}`);
  const ids = out.map(x => x.id);
  if (new Set(ids).size !== 65) fail(name, "duplicate ids");
  if (!ids.every(id => BY[id])) fail(name, "unknown id");
  if (!out.every(x => x.src in SRC)) fail(name, "missing or bad source");
  for (const d of [1, 2, 3, 4]) {
    const its = out.filter(x => BY[x.id]?.domain === d);
    if (its.length !== MIX[d]) fail(name, `domain ${d}: ${its.length} != ${MIX[d]}`);
    if (its.filter(x => x.src === "r").length > RCAP[d]) fail(name, `domain ${d}: review over cap`);
  }
  const w = new Set(p.wrong || []);
  for (const x of out) if (x.src === "r" && !w.has(x.id)) fail(name, `${x.id} marked r but not in review`);
  for (const x of out) if (x.src === "u" && (w.has(x.id) || p.qs?.[x.id]?.n)) fail(name, `${x.id} marked u but seen`);
}

if (CAP.r !== 0.4 || CAP.w !== 0.3) fail("CAP", JSON.stringify(CAP));

// 100 random progress states
for (let k = 0; k < 100; k++) {
  const r = seeded(1000 + k), qs = {}, topics = {};
  for (const q of bank) if (r() < 0.6) { const n = 1 + Math.floor(r() * 5); qs[q.id] = {n, c: Math.floor(r() * (n + 1)), f: 0, r: 0, d: ""}; }
  const wrong = bank.filter(() => r() < 0.12).map(q => q.id).slice(0, Math.floor(r() * 121));
  if (r() < 0.5) wrong.push("q-9999", "nope");
  for (const q of bank) { const t = topics[q.topic] ||= {c: 0, n: 0}; const e = qs[q.id]; if (e) { t.n += e.n; t.c += e.c; } }
  const p = {qs, wrong, topics};
  valid(`random#${k}`, compose(p, k), p);
}

// Empty progress: all unseen
{ const out = compose({}, 1); valid("empty", out, {}); if (!out.every(x => x.src === "u")) fail("empty", "not all u"); }

// SC-001: >= 26 review ids well spread -> >= 23 items from review
{ const wrong = [1, 2, 3, 4].flatMap(d => bank.filter(q => q.domain === d).slice(0, 10).map(q => q.id));
  const qs = Object.fromEntries(wrong.map(id => [id, {n: 2, c: 1, f: 0, r: 0, d: ""}]));
  const p = {qs, wrong}, out = compose(p, 7); valid("sc001", out, p);
  const nr = out.filter(x => x.src === "r").length; if (nr < 23) fail("sc001", `only ${nr} from review`); }

// FR-005: review ordered by lowest share of right answers
{ const d1 = bank.filter(q => q.domain === 1), wrong = d1.slice(0, 20).map(q => q.id), qs = {};
  wrong.forEach((id, i) => { qs[id] = i < 8 ? {n: 4, c: 0, f: 0, r: 0, d: ""} : {n: 4, c: 3, f: 0, r: 0, d: ""}; });
  const p = {qs, wrong}, out = compose(p, 3); valid("fr005", out, p);
  const got = new Set(out.filter(x => x.src === "r").map(x => x.id));
  if (!wrong.slice(0, 8).every(id => got.has(id))) fail("fr005", "lowest c/n not first"); }

// Weak topic and weak task supply "w" items; a question in review and weak counts once as "r"
{ const q0 = bank[0], tq = bank.filter(q => q.topic === q0.topic);
  const topics = {[q0.topic]: {n: 20, c: 10}}, wrong = [q0.id];
  const p = {topics, wrong, qs: {[q0.id]: {n: 1, c: 0, f: 0, r: 0, d: ""}}}, out = compose(p, 5); valid("weakTopic", out, p);
  const w = out.filter(x => x.src === "w");
  if (!w.length || !w.every(x => BY[x.id].topic === q0.topic)) fail("weakTopic", `w items ${w.length}`);
  if (out.filter(x => x.id === q0.id).length !== 1 || out.find(x => x.id === q0.id)?.src !== "r") fail("weakTopic", "review item not counted once as r");
  if (tq.length < 2) fail("weakTopic", "topic too small for the test"); }
{ const task = bank.find(q => q.domain === 2).task, tq = bank.filter(q => q.task === task);
  const qs = Object.fromEntries(tq.slice(0, 5).map(q => [q.id, {n: 3, c: 1, f: 0, r: 0, d: ""}]));
  const p = {qs}, out = compose(p, 9); valid("weakTask", out, p);
  const w = out.filter(x => x.src === "w");
  if (!w.length || !w.every(x => BY[x.id].task === task)) fail("weakTask", `w items ${w.length}`); }

// Deterministic for the same seed
{ const a = JSON.stringify(compose({}, 42)), b = JSON.stringify(compose({}, 42)); if (a !== b) fail("seed", "not deterministic"); }

if (fails.length) { console.log(`FAIL ${fails.length}\n` + fails.slice(0, 20).join("\n")); process.exit(1); }
console.log("OK final_unit: 100 random compositions + 6 cases");
