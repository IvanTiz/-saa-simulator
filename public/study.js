/* Study explanation renderer (spec 027, contracts/ui.md §3). Loaded on demand by app.js.
   studyHTML(q, it, S, L, ctx): q = question, it = session item ({o, sel}) or null, S = study JSON,
   L = option letters, ctx = {dn, task, topic} labels for the header. Options are cited in S only as {i}
   (original index), rendered here with the letter shown in the session. */
import {esc, md, dgImg} from "./learn.js";

export function studyHTML(q, it, S, L, ctx = {}) {
  const order = it && Array.isArray(it.o) ? it.o : q.options.map((_, i) => i);  // session order of the options
  const sel = it && Array.isArray(it.sel) ? it.sel : [];
  const lt = k => L[order.indexOf(k)] ?? L[k];
  const ph = s => s.replace(/\{(\d+)\}/g, (m, i) => `<b>${lt(+i)}</b>`);
  const t = s => ph(md(s));                                   // text: markdown plus placeholders
  const pre = s => `<pre>${ph(esc(s))}</pre>`;
  const list = (xs, tag = "ul") => `<${tag}>${xs.map(x => `<li>${t(x)}</li>`).join("")}</${tag}>`;
  const table = (cols, rows) => `<div class="tw"><table><thead><tr>${cols.map(c => `<th>${esc(c)}</th>`).join("")}</tr></thead>`
    + `<tbody>${rows.map(r => `<tr>${r.map(c => `<td>${t(c)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
  const sec = (id, title, body, open) => `<details class="sts" data-s="${id}"${open ? " open" : ""}><summary>${title}</summary><div class="stb">${body}</div></details>`;
  const letters = ks => ks.map(lt).sort().join(", ");
  const right = q.answers, wrongPick = sel.filter(k => !right.includes(k)), goodPick = sel.filter(k => right.includes(k));
  const allRight = sel.length === right.length && wrongPick.length === 0;
  const short = k => { const o = q.options[k]; return o.length > 50 ? o.slice(0, 47).trimEnd() + "…" : o; };

  // 1. header and 2. verdict (always visible)
  const head = `<div class="sth"><div class="note">AWS Certified Solutions Architect – Associate (SAA-C03)</div>`
    + `<div>Dominio ${q.domain}${ctx.dn ? " · " + esc(ctx.dn) : ""}</div>`
    + (q.task ? `<div>Task ${esc(q.task)}${ctx.task ? " · " + esc(ctx.task) : ""}</div>` : "")
    + (ctx.topic ? `<div>Argomento: ${esc(ctx.topic)}</div>` : "")
    + `<div>Servizio principale: ${esc(S.main)}</div>`
    + `<div>Risposta corretta: <b>${letters(right)}</b> · Difficoltà: ${esc(S.diff)}</div></div>`;
  let verdict;
  if (!sel.length) verdict = `<div class="sv bad">Non hai risposto. La risposta giusta è <b>${letters(right)}</b>.</div>`;
  else if (allRight) verdict = `<div class="sv ok">Hai scelto <b>${letters(sel)}</b>: risposta corretta.</div>`;
  else if (right.length === 1) verdict = `<div class="sv bad">Hai scelto <b>${letters(sel)}</b> (${esc(short(sel[0]))}), la risposta giusta è <b>${letters(right)}</b>. Il motivo è nella sezione 3.8.</div>`;
  else verdict = `<div class="sv bad">Risposta incompleta o sbagliata. La risposta giusta è <b>${letters(right)}</b>.`
    + `<ul class="svl"><li>Scelte giuste: ${goodPick.length ? `<b>${letters(goodPick)}</b>` : "nessuna"}</li>`
    + `<li>Scelte sbagliate: ${wrongPick.length ? `<b>${letters(wrongPick)}</b>` : "nessuna"}${wrongPick.length ? " (motivo nella sezione 3.8)" : ""}</li></ul></div>`;

  // 1 translation, options in the session order
  const s1 = `<p>${esc(S.tr.q)}</p><ul class="sto">${order.map(k => `<li><b>${lt(k)}</b> · ${esc(S.tr.o[k])}</li>`).join("")}</ul>`;
  // 2 correct answer
  const ok = S.ok;
  // T063: diagram of the question's exam pattern (public/diagrams/<id>.png); the ASCII schema stays below, closed
  const dgm = ctx.pat ? dgImg(ctx.pat, ctx.patReq) : "";
  const s2 = `<p>${t(ok.why)}</p>${table(["Requisito", "Come lo soddisfa"], ok.req)}`
    + (dgm ? `<h4>Schema</h4>${dgm}<details class="sts sub"><summary>Schema testuale di questa domanda</summary><div class="stb">${pre(ok.schema)}</div></details>`
           : `<h4>Schema</h4>${pre(ok.schema)}`)
    + `<h4>Esempio pratico</h4><p>${t(ok.example)}</p>`
    + (ok.note ? `<p class="stn"><b>Nota:</b> ${t(ok.note)}</p>` : "");
  // 3 guided analysis
  const an = S.an, wrongK = order.filter(k => !right.includes(k));
  const sub = (id, title, body, open) => `<details class="sts sub" data-s="${id}"${open ? " open" : ""}><summary>${id} ${title}</summary><div class="stb">${body}</div></details>`;
  const deep = k => `<div class="std"><b>${lt(k)}</b> · ${t(an.deep[k])}</div>`;
  const others = wrongK.filter(k => !wrongPick.includes(k));
  const s38 = wrongPick.length
    ? `<div class="hl">${wrongPick.filter(k => an.deep[k] !== undefined).map(deep).join("")}</div>`
      + (others.length ? `<details class="sts sub"><summary>Perché non le altre</summary><div class="stb">${others.map(deep).join("")}</div></details>` : "")
    : `<details class="sts sub"><summary>Perché non le altre opzioni</summary><div class="stb">${wrongK.map(deep).join("")}</div></details>`;
  const s3 = sub("3.1", "Parole chiave", table(["Nel testo", "Traduzione", "Cosa indica"], an.kw))
    + sub("3.2", "Attributi", list(an.attr))
    + sub("3.3", "Verbi e requisiti", `<p>${t(an.verbs)}</p>`)
    + sub("3.4", "Concetti impliciti", table(["Concetto", "Spiegazione"], an.impl))
    + sub("3.5", "Sequenza logica", list(an.steps, "ol"))
    + sub("3.6", "Qualificatori e vincoli", table(["Opzione"].concat(an.matrix.cols), order.map(k => [`{${k}}`].concat(an.matrix.rows[k]))))
    + sub("3.7", "Analisi dei distrattori", `<ul class="sto">${order.map(k => `<li><b>${lt(k)}</b> · ${right.includes(k) ? "Corretta." : t(an.no[k])}</li>`).join("")}</ul>`)
    + sub("3.8", "Approfondimento", s38, wrongPick.length > 0)
    + sub("3.9", "Tabella comparativa", table(an.cmp.cols, an.cmp.rows));
  const s5 = list(S.rules) + `<h4>Albero decisionale</h4>${pre(S.tree)}`;
  const s7 = `<div class="str">${S.refs.map(([u, a]) => `<a href="${esc(u)}" target="_blank" rel="noopener">${esc(a)} ↗</a>`).join("")}</div>`;
  return `<div class="st">${head}${verdict}`
    + sec("1", "1 📘 Traduzione tecnica in italiano", s1)
    + sec("2", "2 ✅ Identificazione della risposta corretta", s2, true)
    + sec("3", "3 🔍 Analisi guidata", s3, wrongPick.length > 0)
    + sec("5", "5 🧭 Rule of thumb", s5)
    + sec("6", "6 ⚠️ Trappole d'esame collegate", list(S.traps))
    + sec("7", "7 📖 Riferimenti ufficiali AWS", s7)
    + sec("sum", "🎯 Sintesi da memorizzare", pre(S.sum))
    + `</div>`;
}
