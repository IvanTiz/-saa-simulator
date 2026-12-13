// Feynman lessons, comparisons, glossary and FAQ (docs/specs/023-feynman-lessons.md).
// Data: learn.json (optional). Rendering only: app.js owns state, navigation and events.
// Texts: Italian explanations, English keywords, rules and glossary facts; markup only **bold** and `code`.
import {diag} from "./diagrams.js";

export const LN={topics:{},compare:{},questions:{},glossary:{},faq:{},patterns:{}};
let GLN={};  // glossary name → key, to link service names in comparison tables
const isObj=x=>!!x&&typeof x==="object"&&!Array.isArray(x);
const isStr=x=>typeof x==="string";
const strs=x=>Array.isArray(x)&&x.every(isStr);
export const esc=s=>String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
// Escape first, then the only two markup signs allowed in the data.
export const md=s=>esc(s).replace(/\*\*(.+?)\*\*/g,"<b>$1</b>").replace(/`([^`]+)`/g,"<code>$1</code>");
const plain=s=>String(s).replace(/\*\*|`/g,"");
const src=refs=>{const r=(refs||[]).filter(isStr);if(!r.length)return"";
  return `<div class="src"><span>${r.length>1?"Fonti":"Fonte"}:</span>${r.map(u=>`<a href="${esc(u)}" target="_blank" rel="noopener">${esc(srcLabel(u))} ↗</a>`).join("")}</div>`};
export const srcLabel=u=>{try{const x=new URL(u),p=x.pathname.split("/").filter(Boolean);
  if(x.hostname==="docs.aws.amazon.com"&&p.length>1)return `${p[0]} › ${p[p.length-1].replace(/\.html$/,"")}`;
  return p.length?`${x.hostname} › ${p.join("/")}`:x.hostname}catch(e){return u}};

// Shape checks at runtime: an entry with the wrong types is dropped (the app then shows the old explanation).
const OK={
  topics:t=>isStr(t.idea)&&isStr(t.analogy)&&strs(t.rules)&&strs(t.traps)&&strs(t.sum)&&strs(t.cmp||[]),
  compare:c=>isStr(c.t)&&Array.isArray(c.rows)&&c.rows.every(r=>strs(r)&&r.length===4)&&isStr(c.rule),
  questions:m=>isStr(m.simple)&&Array.isArray(m.kw)&&m.kw.every(k=>isObj(k)&&isStr(k.t)&&isStr(k.m))&&isStr(m.req)&&isStr(m.why)&&isObj(m.no)&&isStr(m.rule),
  glossary:g=>isStr(g.name)&&isStr(g.cat)&&isStr(g.one)&&strs(g.has)&&strs(g.hasnt)&&Array.isArray(g.rel)&&strs(g.tips)&&Array.isArray(g.map)&&g.map.every(x=>isObj(x)&&isStr(x.req)&&strs(x.path)),
  faq:f=>isStr(f.q)&&isStr(f.a)&&strs(f.see),
  patterns:p=>isStr(p.group)&&isStr(p.req)&&isStr(p.arch)&&strs(p.svc)&&isStr(p.trap)&&strs(p.refs),
};
export function setLearn(x){
  if(!isObj(x)||x.format!==1)return false;
  for(const s in OK){LN[s]={};if(isObj(x[s]))for(const[k,v]of Object.entries(x[s]))if(isObj(v)&&OK[s](v))LN[s][k]=v}
  GLN=Object.fromEntries(Object.entries(LN.glossary).map(([k,g])=>[g.name,k]));return true}
export const hasGlossary=()=>Object.keys(LN.glossary).length>0;

const btn=(sh,label)=>`<button class="btn lnk" data-sh="${esc(sh)}">${label}</button>`;
const cmpBtns=ids=>(ids||[]).filter(c=>LN.compare[c]).map(c=>btn("cmp:"+c,"Confronta: "+esc(LN.compare[c].t)));
const glBtns=ids=>(ids||[]).filter(g=>LN.glossary[g]).map(g=>btn("gl:"+g,"Glossario: "+esc(LN.glossary[g].name)));

/* ---------- mini-lesson after the answer (contracts/ui.md §1) ---------- */
// it.o = shown order of the option indexes; the distractor rows use the letter shown in this session.
export function lessonHTML(q,it,T,L){
  const m=LN.questions[q.id];if(!m)return"";
  const lt=k=>L[it.o.indexOf(k)],ls=q.answers.map(lt).sort(),right=ls.length>1?ls.slice(0,-1).join(", ")+" e "+ls[ls.length-1]:ls[0];
  const wrong=it.o.filter(k=>!q.answers.includes(k)).map(k=>{const o=q.options[k],s=o.length>56?o.slice(0,52).trimEnd()+"…":o;
    return `<li class="${it.sel.includes(k)?"mine":""}"><b>${lt(k)}</b> · <i>${esc(s)}</i>${it.sel.includes(k)?' <span class="you">la tua risposta</span>':""}<br>${md(m.no[k]||"")}</li>`}).join("");
  const links=[btn("top:"+q.topic,"Argomento: "+esc(T[q.topic]?.n||q.topic))].concat(cmpBtns(m.cmp),glBtns(m.gl));
  return `<div class="ln">`
    +`<section class="ln-simple"><h3>In parole semplici</h3><p>${md(m.simple)}</p></section>`
    +`<section class="ln-kw"><h3>Keyword</h3><ul>${m.kw.map(k=>`<li><span class="kwc">${esc(k.t)}</span> ${md(k.m)}</li>`).join("")}</ul></section>`
    +`<section class="ln-req"><h3>Cosa chiede davvero</h3><p>${md(m.req)}</p></section>`
    +`<section class="ln-why"><h3>Perché ${right}</h3><p>${md(m.why)}</p></section>`
    +`<section class="ln-no"><h3>Perché non le altre</h3><ul>${wrong}</ul></section>`
    +`<section class="ln-rule"><h3>Regola d'esame</h3><p>${md(m.rule)}</p></section>`
    +`<section class="ln-links"><h3>Collegamenti</h3><div class="row">${links.join("")}</div></section></div>`}

/* ---------- topic lesson (contracts/ui.md §3): [part above the diagram, part below] ---------- */
export function topicLessonParts(k){
  const t=LN.topics[k];if(!t)return["",""];
  const top=`<section class="ln-topic"><h3>Lezione</h3><h4>L'idea</h4><p>${md(t.idea)}</p><h4>Un paragone</h4><p>${md(t.analogy)}</p>${t.how?`<h4>Come leggere lo schema</h4><p>${md(t.how)}</p>`:""}</section>`;
  const cb=cmpBtns(t.cmp),gb=glBtns(t.gl);
  const bottom=`<section class="ln-topic"><h4>Regole d'esame</h4><ul>${t.rules.map(r=>`<li>${md(r)}</li>`).join("")}</ul>`
    +`<h4>Trappole</h4><ul>${t.traps.map(r=>`<li>${md(r)}</li>`).join("")}</ul>`
    +`<h4>Da memorizzare</h4><pre class="tree">${esc(t.sum.map(plain).join("\n"))}</pre>`
    +(t.nocmp?`<p class="note">${md(t.nocmp)}</p>`:"")+(cb.length||gb.length?`<div class="row">${cb.concat(gb).join("")}</div>`:"")+src(t.refs)+`</section>`;
  return[top,bottom]}
// Topic card for the links sheet: lesson around the diagram, then the atlas key points.
export function topicSheetHTML(k,T){const x=T[k];if(!x)return"";const[a,b]=topicLessonParts(k);
  return `<div class="src">Architecting on AWS course guide: ${esc(x.m)}</div>${a}${diag(k)}${b}<h4>Punti chiave</h4><ul>${x.p.map(p=>`<li>${esc(p)}</li>`).join("")}</ul><div class="links">${x.l.map(([n,u])=>`<a href="${esc(u)}" target="_blank" rel="noopener">${esc(n)} ↗</a>`).join("")}</div>`}

/* ---------- comparison table ---------- */
export function cmpHTML(id){const c=LN.compare[id];if(!c)return"";
  const cell0=s=>GLN[s]?`<button class="lnkt" data-sh="gl:${esc(GLN[s])}">${esc(s)}</button>`:esc(s);
  return `<div class="tblw"><table class="cmp"><thead><tr><th scope="col">Service</th><th scope="col">What it does</th><th scope="col">Question it answers</th><th scope="col">Keywords</th></tr></thead><tbody>`
    +c.rows.map(r=>`<tr><th scope="row">${cell0(r[0])}</th><td>${md(r[1])}</td><td>${md(r[2])}</td><td>${md(r[3])}</td></tr>`).join("")
    +`</tbody></table></div><div class="ln-rule"><h3>Regola d'esame</h3><p>${md(c.rule)}</p></div>${src(c.refs)}`}
export const cmpList=()=>Object.keys(LN.compare).sort();


/* ---------- glossary (contracts/ui.md §4, data-model.md GlossaryEntry) ---------- */
export const CATS=["compute","storage","database","networking","security","monitoring","integration","analytics","migration","management","cost"];
export const CATL={compute:"Compute",storage:"Storage",database:"Database",networking:"Networking",security:"Security",monitoring:"Monitoring",integration:"Integration",analytics:"Analytics",migration:"Migration",management:"Management",cost:"Cost"};
const RELL={alt:"Alternative",with:"Si usa con",confused:"Spesso confuso con",partof:"Fa parte di"};
// Requirement → service → feature, as in the user's example: first level indented 4, then +5 per level.
export const tree=m=>[plain(m.req)].concat(m.path.map((p,i)=>" ".repeat(4+5*i)+"└── "+plain(p))).join("\n");
const relName=to=>to.startsWith("text:")?to.slice(5):LN.glossary[to]?.name||to;
export function glBody(k,hl){const g=LN.glossary[k];if(!g)return"";
  const feat=g.feat||[],rel=g.rel||[];
  const rels=Object.keys(RELL).map(r=>{const xs=rel.filter(x=>x.r===r);if(!xs.length)return"";
    return `<div class="rel"><span>${RELL[r]}:</span> ${xs.map(x=>!x.to.startsWith("text:")&&LN.glossary[x.to]?`<button class="lnkt" data-sh="gl:${esc(x.to)}">${esc(relName(x.to))}</button>`:`<span class="plain">${esc(relName(x.to))}</span>`).join(" · ")}</div>`}).join("");
  return `<div class="glb">`
    +`<h4>In una riga</h4><pre class="tree">${esc(g.name)} → ${esc(g.one)}</pre>`
    +`<h4>Cosa ha</h4><ul class="has">${g.has.map(s=>`<li>${md(s)}</li>`).join("")}</ul>`
    +`<h4>Cosa non ha / non fa</h4><ul class="hasnt">${g.hasnt.map(s=>`<li>${md(s)}</li>`).join("")}</ul>`
    +(feat.length?`<h4>Funzionalità chiave</h4><ul class="feat">${feat.map(f=>`<li class="${hl&&hl===f.n?"hl":""}"><b>${esc(f.n)}</b> → ${esc(f.one)}</li>`).join("")}</ul>`:"")
    +(rels?`<h4>Correlazioni</h4>${rels}`:"")
    +`<h4>Trucchi per l'esame</h4><ul>${g.tips.map(s=>`<li>${md(s)}</li>`).join("")}</ul>`
    +`<h4>Requisito → Servizio → Funzionalità</h4>${g.map.map(m=>`<pre class="tree">${esc(tree(m))}</pre>`).join("")}`
    +((g.notes||[]).length?`<h4>Note</h4><ul>${g.notes.map(s=>`<li>${md(s)}</li>`).join("")}</ul>`:"")
    +((g.cmp||[]).filter(c=>LN.compare[c]).length?`<h4>Confronti</h4><div class="row">${cmpBtns(g.cmp).join("")}</div>`:"")
    +src(g.refs)+`</div>`}
const chips=g=>`<span class="tag">${esc(CATL[g.cat]||g.cat)}</span><span class="tag">${esc(g.model||"")}</span><span class="tag">${esc(g.scope||"")}</span>${g.st==="closed"?'<span class="tag bad">Not for new customers</span>':""}`;
export function glCardHTML(k,hl,open){const g=LN.glossary[k];
  return `<details class="glc" id="g-${esc(k)}"${open?" open":""}><summary><span class="gn">${esc(g.name)}</span>${chips(g)}<span class="go">→ ${esc(g.one)}</span></summary>${glBody(k,hl)}</details>`}
export const glSheetHTML=k=>{const g=LN.glossary[k];return g?`<div class="meta">${chips(g)}</div>${glBody(k)}`:""};

// Search: name, short name, one-line summary, feature names and aliases. Returns [{k, hl}] sorted by name.
export function glFilter(f){const q=(f.q||"").trim().toLowerCase();
  return Object.entries(LN.glossary).filter(([,g])=>(!f.cat||g.cat===f.cat)&&(!f.top||(g.topics||[]).includes(f.top))).map(([k,g])=>{
    if(!q)return{k,hl:null};
    if([g.name,g.short||"",g.one].some(s=>s.toLowerCase().includes(q)))return{k,hl:null};
    const ft=(g.feat||[]).find(x=>[x.n].concat(x.alias||[]).some(s=>s.toLowerCase().includes(q)));
    return ft?{k,hl:ft.n}:null}).filter(Boolean).sort((a,b)=>LN.glossary[a.k].name.localeCompare(LN.glossary[b.k].name))}
export function faqFilter(f){const q=(f.q||"").trim().toLowerCase();
  return Object.keys(LN.faq).sort().filter(k=>{const x=LN.faq[k];return(!f.top||(x.topics||[]).includes(f.top))&&(!q||(x.q+" "+x.a).toLowerCase().includes(q))})}
// "Sintesi da memorizzare": one aligned block per category, features indented under their service.
export function summaryBlocks(list){const out=[];
  for(const c of CATS){const ks=list.filter(x=>LN.glossary[x.k].cat===c).map(x=>x.k);if(!ks.length)continue;
    const lines=[];for(const k of ks){const g=LN.glossary[k];lines.push([g.name,g.one]);for(const f of g.feat||[])lines.push(["  "+f.n,f.one])}
    const w=Math.max(...lines.map(l=>l[0].length));out.push([c,lines.map(([a,b])=>a.padEnd(w)+" → "+b).join("\n")])}
  return out}
/* ---------- exam patterns (spec 025, research R6) ---------- */
export const PATG={security:"Security",resilience:"Resilience",performance:"Performance",cost:"Cost",networking:"Networking",data:"Data"};
const patText=p=>(p.req+" "+p.arch+" "+p.trap+" "+p.svc.map(relName).join(" ")).toLowerCase();
// Search on requirement, architecture, trap and service names; the topic filter follows the linked glossary cards.
export function patFilter(f){const q=(f.q||"").trim().toLowerCase();
  return Object.keys(LN.patterns).sort().filter(k=>{const p=LN.patterns[k];
    return(!q||patText(p).includes(q))&&(!f.top||p.svc.some(x=>(LN.glossary[x]?.topics||[]).includes(f.top)))})}
/* Pattern diagram drawn by tools/pattern_diagrams.py with the AWS Architecture Icons (spec 027, T063) */
export function dgImg(k,req){return `<figure class="dgimg"><img src="diagrams/${esc(k)}.png" alt="${esc("Diagramma: "+(req||k))}" loading="lazy" decoding="async" onerror="this.closest('figure').remove()"><figcaption>Pattern d'esame ${esc(k)} · icone AWS Architecture Icons</figcaption></figure>`}
export function patHTML(k,open){const p=LN.patterns[k];
  const svc=p.svc.map(x=>!x.startsWith("text:")&&LN.glossary[x]?`<button class="lnkt" data-sh="gl:${esc(x)}">${esc(relName(x))}</button>`:`<span>${esc(relName(x))}</span>`).join(" · ");
  return `<details class="glc pat" id="${esc(k)}"${open?" open":""}><summary><span class="gn">${esc(p.req)}</span><span class="go">→ ${esc(p.arch)}</span></summary><div class="glb">`
    +dgImg(k,p.req)+`<div class="rel"><span>Servizi:</span> ${svc}</div><p><b>Trappola:</b> ${md(p.trap)}</p><div class="row">${cmpBtns(p.cmp)}</div>${src(p.refs)}`
    +(p.origin==="mit-saa-c03"?`<div class="src"><a href="credits.txt" target="_blank" rel="noopener">Adattato da: repository open SAA-C03 (MIT) ↗</a></div>`:"")+`</div></details>`}
export function patListHTML(keys,open){const out=[];for(const g of Object.keys(PATG)){const ks=keys.filter(k=>LN.patterns[k].group===g);
  if(ks.length)out.push(`<h3 class="glsh">${PATG[g]}</h3>`+ks.map(k=>patHTML(k,open)).join(""))}return out.join("")}
export function faqHTML(k){const f=LN.faq[k];
  const see=f.see.map(x=>LN.glossary[x]?btn("gl:"+x,"Glossario: "+esc(LN.glossary[x].name)):LN.compare[x]?btn("cmp:"+x,"Confronta: "+esc(LN.compare[x].t)):"").join("");
  return `<details class="glc faq" id="f-${esc(k)}"><summary><span class="gn">${esc(f.q)}</span></summary><div class="glb"><p>${md(f.a)}</p><div class="row">${see}</div></div></details>`}

/* ---------- Markdown export (contracts/export-md.md) ---------- */
const mdCell=s=>String(s).replace(/\|/g,"\\|").replace(/\n/g," ");
export function exportMd(list,faqs,filterLabel,day,pats=[]){
  const L=[],cited=new Set();
  L.push("# Glossario SAA-C03","",`Esportato il ${day} · ${list.length} schede · filtro: ${filterLabel}`,"","## 🎯 Sintesi da memorizzare","");
  for(const[c,txt]of summaryBlocks(list))L.push(`### ${CATL[c]}`,"","```text",txt,"```","");
  L.push("## Schede","");
  for(const{k}of list){const g=LN.glossary[k];
    L.push(`### ${g.name}`,"");
    if(g.st==="closed")L.push("> ⚠️ Not for new customers / retired: never the correct answer.","");
    L.push(`**Tipo:** ${CATL[g.cat]||g.cat} · ${g.model} · ${g.scope}`,"","```text",`${g.name} → ${g.one}`,"```","");
    L.push("**Cosa ha**",...g.has.map(s=>"- "+s),"","**Cosa non ha / non fa**",...g.hasnt.map(s=>"- ✕ "+s),"");
    if((g.feat||[]).length)L.push("**Funzionalità chiave**",...g.feat.map(f=>`- **${f.n}** → ${f.one}`),"");
    const rel=g.rel||[];if(rel.length){L.push("**Correlazioni**");for(const r of Object.keys(RELL)){const xs=rel.filter(x=>x.r===r);if(xs.length)L.push(`- ${RELL[r]}: ${xs.map(x=>relName(x.to)).join(", ")}`)}L.push("")}
    L.push("**Trucchi per l'esame**",...g.tips.map(s=>"- "+s),"");
    L.push("**Mapping Requisito → Servizio → Funzionalità**","");for(const m of g.map)L.push("```text",tree(m),"```","");
    if((g.notes||[]).length)L.push("**Note**",...g.notes.map(s=>"- "+s),"");
    const cs=(g.cmp||[]).filter(c=>LN.compare[c]);if(cs.length){cs.forEach(c=>cited.add(c));L.push(`**Confronti:** ${cs.map(c=>LN.compare[c].t).join(" · ")}`,"")}
    if((g.refs||[]).length)L.push(`**Fonti:** ${g.refs.map(u=>`[${srcLabel(u)}](${u})`).join(" · ")}`,"");
    L.push("---","")}
  if(pats.length){L.push("## Pattern d'esame","");for(const g of Object.keys(PATG)){const ks=pats.filter(k=>LN.patterns[k].group===g);if(!ks.length)continue;
    L.push(`### ${PATG[g]}`,"");for(const k of ks){const p=LN.patterns[k];
      L.push(`- **${p.req}** → ${p.arch}`,`  - Servizi: ${p.svc.map(relName).join(", ")}`,`  - Trappola: ${p.trap}`);
      const cs=(p.cmp||[]).filter(c=>LN.compare[c]);cs.forEach(c=>cited.add(c))}L.push("")}}
  if(faqs.length){L.push("## FAQ","");for(const k of faqs){const f=LN.faq[k];
    L.push(`### ${f.q}`,"",f.a,"",`Vedi: ${f.see.map(x=>LN.glossary[x]?.name||LN.compare[x]?.t||x).join(" · ")}`,"")}}
  if(cited.size){L.push("## Confronti","");for(const c of[...cited].sort()){const x=LN.compare[c];
    L.push(`### ${x.t}`,"","| Service | What it does | Question it answers | Keywords |","|---|---|---|---|",...x.rows.map(r=>`| ${r.map(mdCell).join(" | ")} |`),"",`> ${x.rule}`,"")}}
  return L.join("\n")}
