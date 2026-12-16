// Final-week exam (specs/028-final-week-exam): pure composition of a 65-question exam from four sources.
// No DOM and no localStorage: app.js passes the bank and the saved progress.
export const SRC = {r: "Ripasso", w: "Punti deboli", u: "Mai viste", o: "Altre"};
export const CAP = {r: 0.4, w: 0.3};
// Same threshold as the statistics of the app: at least 10 answers and under 70% right (research R3).
const WEAK_N = 10, WEAK_P = 0.7;

const shuffle = (a, rnd) => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
// Random order, then stable sort by key: ties stay random.
const byKey = (ids, key, rnd) => shuffle(ids, rnd).map(id => [id, key(id)]).sort((a, b) => a[1] - b[1]).map(x => x[0]);
const weakSet = stats => new Set(Object.entries(stats).filter(([, v]) => v && v.n >= WEAK_N && v.c / v.n < WEAK_P).map(([k]) => k));

// bank: [{id, domain, topic, task}]; qs: saa_q; wrong: saa_wrong ids; topics: saa_topic; mix: {domain: count}.
// Returns [{id, src}] with src in SRC, mixed so the source does not show from the position (FR-006).
export function composeFinal({bank, qs = {}, wrong = [], topics = {}, mix, rnd = Math.random}) {
  const seen = id => qs[id]?.n || 0, inRev = new Set(wrong);
  const tasks = {};
  for (const q of bank) { const e = qs[q.id]; if (!e?.n || !q.task) continue; const t = tasks[q.task] ||= {c: 0, n: 0}; t.n += e.n; t.c += e.c; }
  const wTop = weakSet(topics), wTask = weakSet(tasks);
  const out = [];
  for (const d of Object.keys(mix).map(Number)) {
    const m = mix[d], pool = bank.filter(q => q.domain === d), taken = new Set();
    const take = (ids, n, src) => { let k = 0; for (const id of ids) { if (k >= n) break; if (taken.has(id)) continue; taken.add(id); out.push({id, src}); k++; } return k; };
    const share = id => { const e = qs[id]; return e?.n ? e.c / e.n : 0; };
    const rev = byKey(pool.filter(q => inRev.has(q.id)).map(q => q.id), share, rnd);
    const nr = take(rev, Math.round(CAP.r * m), "r");
    const weak = byKey(pool.filter(q => wTop.has(q.topic) || wTask.has(q.task)).map(q => q.id), seen, rnd);
    const nw = take(weak, Math.round(CAP.w * m) + Math.round(CAP.r * m) - nr, "w");
    const un = shuffle(pool.filter(q => !seen(q.id) && !inRev.has(q.id)).map(q => q.id), rnd);
    const nu = take(un, m - nr - nw, "u");
    take(byKey(pool.map(q => q.id), seen, rnd), m - nr - nw - nu, "o");
  }
  return shuffle(out, rnd);
}
