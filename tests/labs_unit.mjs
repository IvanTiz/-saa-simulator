// Unit test of the interactive labs (specs/025-mit-repo-import, research R8): every case of
// tests/lab_cases.json must give the expected result; every lab has >= 3 cases and the fields of
// data-model.md "Lab"; every source URL of a lab appears in a case (so check_refs.py verifies it).
// Run: node tests/labs_unit.mjs
import { readFileSync } from "node:fs";
import { LABS, labHTML } from "../public/labs.js";

const cases = JSON.parse(readFileSync(new URL("./lab_cases.json", import.meta.url), "utf8"));
const fails = [];
const ids = ["iam", "sgnacl", "cidr", "dr", "alarm", "buy", "transfer", "athena", "kinesis"];
if (JSON.stringify(Object.keys(LABS)) !== JSON.stringify(ids)) fails.push(`labs ${Object.keys(LABS)} != ${ids}`);
const refs = new Set(cases.map(c => c.ref));
for (const id of ids) {
  const l = LABS[id];
  if (!l) continue;
  for (const f of ["id", "topic", "title", "rule", "refs", "run", "origin", "inputs"]) if (!(f in l)) fails.push(`${id}: missing ${f}`);
  if (l.id !== id || l.origin !== "mit-saa-c03" || !l.refs.length) fails.push(`${id}: bad id, origin or refs`);
  if (cases.filter(c => c.lab === id).length < 3) fails.push(`${id}: fewer than 3 cases`);
  for (const u of l.refs) if (!refs.has(u)) fails.push(`${id}: ref ${u} not covered by a case`);
  const html = labHTML(id);
  if (!html.includes(`data-labrun="${id}"`) || !html.includes("credits.txt") || !html.includes(`data-top="${l.topic}"`)) fails.push(`${id}: incomplete HTML`);
}
for (const c of cases) {
  const l = LABS[c.lab];
  if (!l) { fails.push(`case ${c.name}: unknown lab ${c.lab}`); continue; }
  if (!/^https:\/\/(docs\.)?aws\.amazon\.com\//.test(c.ref)) fails.push(`case ${c.name}: ref not on AWS`);
  const r = l.run(c.input);
  if (!r || !Array.isArray(r.steps) || !r.steps.length) fails.push(`case ${c.name}: no steps`);
  if (r.result !== c.expect.result) fails.push(`case ${c.lab}/${c.name}: got ${JSON.stringify(r.result)}, expected ${JSON.stringify(c.expect.result)}`);
}
for (const f of fails) console.log("FAIL", f);
console.log(fails.length ? `${fails.length} failure(s)` : `OK (${cases.length} cases)`);
process.exit(fails.length ? 1 : 0);
