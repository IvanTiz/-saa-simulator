// SAA-C03 simulator app logic, loaded by index.html as an ES module (docs/specs/015-split-code.md).
import {diag} from "./diagrams.js";
import {LABS,labHTML,labBind} from "./labs.js";
import {LN,setLearn,md,lessonHTML,topicLessonParts,topicSheetHTML,cmpHTML,cmpList,glCardHTML,glSheetHTML,glFilter,faqFilter,summaryBlocks,faqHTML,exportMd,hasGlossary,CATS,CATL,patFilter,patListHTML} from "./learn.js";

const DN=["","Design Secure Architectures","Design Resilient Architectures","Design High-Performing Architectures","Design Cost-Optimized Architectures"];
const DS=["","Secure","Resilient","High-Performing","Cost-Optimized"];
const MIX={1:20,2:17,3:15,4:13};
// Reasoning type and qualifier of each question (docs/specs/024-question-types-gaps.md).
const KINDS={service:"Scelta del servizio",qualifier:"Architettura con qualificatore",config:"Policy e configurazioni",troubleshoot:"Troubleshooting",migration:"Migrazione e ibrido",concept:"Concetto e principio"};
const QUALS={cost:"MOST cost-effective",overhead:"LEAST operational overhead",secure:"MOST secure",available:"Highly available",performance:"Best performance",fastest:"Fastest / least effort"};
// Answers (n), right answers (c), seen questions and bank questions per qualifier ("none" is left out).
const QMIN=5;
const qualStats=qs=>{const o={};for(const q of B){if(!QUALS[q.qual])continue;const x=o[q.qual]=o[q.qual]||{c:0,n:0,seen:0,tot:0},e=qs[q.id];x.tot++;if(e?.n){x.n+=e.n;x.c+=e.c;x.seen++}}return o};
// Exam-length questions (specs/037-exam-length-texts): options with at least LONG_W words on average.
const LONG_W=20,isLong=q=>q.options.reduce((n,o)=>n+o.split(/\s+/).length,0)/q.options.length>=LONG_W;
// Question text with the closing question in its own paragraph, as in the exam; textContent stays the original text.
const askHTML=t=>{const m=/^([\s\S]*[.?!]\s+)([^.?!][\s\S]*\?(?:\s*\(Choose \w+\.\))?)$/.exec(t);return m?`${esc(m[1])}<span class="ask">${esc(m[2])}</span>`:esc(t)};
const kindTag=q=>KINDS[q.kind]?`${KINDS[q.kind]}${QUALS[q.qual]?" · "+QUALS[q.qual]:""}`:"";
const chooseN=q=>q.answers.length===3?"Choose three":"Choose two";
let B=[],T={},BY_ID={};
// final.js is loaded on demand: right after an update an old service worker may not have it, and the app must start anyway.
let SRC=null,composeFinal=null;
// schema.js and its data ("La mia mappa", docs/specs/040-concept-map.md) are optional for the same reason.
let SM=null,SCH={};
const schemaReq=import("./schema.js").then(m=>{SM=m;m.restore()}).catch(()=>{});
const finalReq=import("./final.js").then(m=>{SRC=m.SRC;composeFinal=m.composeFinal}).catch(()=>{});
// Questions are identified by their stable id (docs/specs/001-stable-ids.md), never by index.
const Q=it=>BY_ID[it.id];
const LS={get(k,d){try{const v=localStorage.getItem(k);return v?JSON.parse(v):d}catch(e){return d}},set(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}}};
const wrongIds=()=>{const w=LS.get("saa_wrong",[]);return Array.isArray(w)?w.filter(id=>typeof id==="string"&&BY_ID[id]):[]};
// v1 stored saa_wrong as bank indexes; the question at index i got id q-{i+1} in the migration.
function migrateLS(){if(LS.get("saa_ver",0)>=2)return;const w=LS.get("saa_wrong",[]),out=[];
  for(const x of Array.isArray(w)?w:[]){const id=Number.isInteger(x)?"q-"+String(x+1).padStart(4,"0"):x;if(typeof id==="string"&&BY_ID[id]&&!out.includes(id))out.push(id)}
  LS.set("saa_wrong",out);LS.set("saa_ver",2)}
// Progress export/import (docs/specs/009-progress-export.md). Import replaces the data, it never merges.
const PAPP="saa-c03-simulator",PMAX=1048576,PDEF={saa_ver:2,saa_wrong:[],saa_topic:{},saa_hist:[],saa_q:{},saa_date:"",saa_check:{},saa_path:{end:"",start:"",done:{},v:{}},saa_note:{}};
const isCount=x=>Number.isInteger(x)&&x>=0;
const isObj=x=>!!x&&typeof x==="object"&&!Array.isArray(x);
const isDate=s=>typeof s==="string"&&/^\d{4}-\d{2}-\d{2}$/.test(s)&&!isNaN(Date.parse(s));
const ymd=(d=new Date())=>`${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,"0")}-${String(d.getDate()).padStart(2,"0")}`;
/* ---------- per-question study state (docs/specs/018-study-tracking.md) ---------- */
// saa_q = {id: {n, c, f, r, d}}: n answers given, c of them right, f = 1 if the first answer was right,
// r = right and sure answers on different days since the question entered the review list, d = day of the last one.
const isQS=v=>isObj(v)&&[v.n,v.c,v.r].every(isCount)&&v.c<=v.n&&(v.f===0||v.f===1)&&typeof v.d==="string";
const qState=()=>{const o=LS.get("saa_q",{});return isObj(o)?Object.fromEntries(Object.entries(o).filter(([,v])=>isQS(v))):{}};
const OUT=2;  // right and sure answers, on different days, needed to leave the review list
// Least-seen questions first, in random order among the same count.
const fresh=ids=>{const qs=qState();return shuf(ids).sort((a,b)=>(qs[a]?.n||0)-(qs[b]?.n||0))};
/* ---------- "La mia mappa" (docs/specs/040-concept-map.md) ---------- */
// saa_note = {id: {t, d, s, b?, p?}}: t = the user's sentence, d = day of the last mistake, s = 1 in the map or
// 0 waiting for the user's yes or no, b = branch chosen by the user, p = topic (only entries "u-…", written by hand),
// i = 1 if imported from the user's own file: the text map only names it, because the notes are already there.
const NMAX=1500,BMAX=60;
const okNote=(k,v)=>isObj(v)&&typeof v.t==="string"&&(v.d===""||isDate(v.d))&&[undefined,0,1].includes(v.s)&&["undefined","string"].includes(typeof v.b)
  &&(/^q-\d{4}$/.test(k)||/^u-[a-z0-9]{1,16}$/.test(k)&&typeof v.p==="string"&&v.t.trim()!=="");
// Entries of spec 039 have no s: the ones the user wrote are in the map, the automatic ones must be asked.
const cleanNotes=o=>isObj(o)&&Object.entries(o).every(([k,v])=>okNote(k,v))
  ?Object.fromEntries(Object.entries(o).map(([k,v])=>[k,{t:v.t.slice(0,NMAX),d:v.d,s:v.s??(v.t?1:0),...(v.b?{b:v.b.slice(0,BMAX)}:{}),...(k[0]==="u"?{p:v.p.slice(0,20),...(v.i===1?{i:1}:{})}:{})}])):null;
const notes=()=>cleanNotes(LS.get("saa_note",{}))||{};
const mapIds=(n=notes())=>Object.keys(n).filter(id=>n[id].s&&(BY_ID[id]||T[n[id].p]));
const pendIds=(n=notes())=>Object.keys(n).filter(id=>!n[id].s&&BY_ID[id]);
const seedNotes=ids=>Object.fromEntries(ids.filter(id=>/^q-\d{4}$/.test(id)).map(id=>[id,{t:"",d:"",s:0}]));
const plainT=x=>String(x||"").replace(/\*\*|`/g,"").trim();
const gName=k=>LN.glossary[k]?LN.glossary[k].name.replace(/^(Amazon|AWS) /,""):"";
const topOf=(id,v)=>BY_ID[id]?.topic||v?.p;
const branchOf=(id,v)=>v?.b||gName(LN.questions[id]?.gl?.[0])||"Altri concetti";
// Short form of a concept: the exam rule of the mini-lesson, or the first line of an entry written by hand.
const cueOf=(id,v)=>BY_ID[id]?plainT(LN.questions[id]?.rule)||plainT(SCH[id]?.[0])||BY_ID[id].question.split(/(?<=[.?!])\s+/).pop():v.t.trim().split("\n")[0];
const phraseOf=(id,v)=>BY_ID[id]?v?.t||"":v.t.trim().split("\n").slice(1).join("\n");
function progMsg(t,k){const m=$("progMsg");m.textContent=t;m.className="pmsg"+(k?" "+k:"")}
// The progress file content: the same JSON is downloaded by Export and stored in the GitHub gist.
const progText=(d=new Date())=>{const data={};for(const k in PDEF)data[k]=LS.get(k,PDEF[k]);
  return JSON.stringify({app:PAPP,format:1,exported:d.toISOString(),data},null,1)};
function exportProg(){
  const d=new Date(),day=ymd(d);
  const url=URL.createObjectURL(new Blob([progText(d)],{type:"application/json"}));
  const a=document.createElement("a");a.href=url;a.download=`saa-progressi-${day}.json`;document.body.appendChild(a);a.click();a.remove();
  setTimeout(()=>URL.revokeObjectURL(url),60000);progMsg(`File scaricato: ${a.download}`,"ok")}
// Returns the sanitized data to store, or throws an Error with the reason (in Italian).
function parseProg(txt){
  let o;try{o=JSON.parse(txt)}catch(e){throw new Error("il file non è un JSON valido")}
  if(!isObj(o)||o.app!==PAPP)throw new Error("non è un file di progressi di questo simulatore");
  if(o.format!==1)throw new Error("formato del file non supportato");
  const d=o.data;if(!isObj(d)||d.saa_ver!==2)throw new Error("versione dei dati non supportata");
  const w=d.saa_wrong,t=d.saa_topic,h=d.saa_hist;
  if(!Array.isArray(w)||!w.every(x=>typeof x==="string"))throw new Error("elenco degli errori non valido");
  if(!isObj(t)||!Object.values(t).every(v=>isObj(v)&&isCount(v.c)&&isCount(v.n)&&v.c<=v.n))throw new Error("statistiche per argomento non valide");
  if(!Array.isArray(h)||!h.every(r=>isObj(r)&&typeof r.t==="string"&&typeof r.m==="string"&&[r.c,r.n,r.s].every(Number.isFinite)))throw new Error("storico non valido");
  // saa_q arrived with spec 018: files exported before it have no saa_q and are still valid.
  const q=d.saa_q===undefined?{}:d.saa_q;
  if(!isObj(q)||!Object.values(q).every(isQS))throw new Error("stato delle domande non valido");
  // saa_date (spec 020): exam date, "" if not set; missing in older files.
  const dt=d.saa_date===undefined?"":d.saa_date;
  if(dt!==""&&!isDate(dt))throw new Error("data dell'esame non valida");
  // saa_cards (flashcards, spec 021) was removed: files that still contain it are valid and the field is ignored.
  // saa_check (spec 025): pre-exam checklist {"w2.book": true}; missing in older files.
  const ck=d.saa_check===undefined?{}:d.saa_check;
  if(!isObj(ck)||!Object.entries(ck).every(([k,v])=>/^(w2|w1|d1|d0)\.[a-z]+$/.test(k)&&typeof v==="boolean"))throw new Error("checklist pre-esame non valida");
  // saa_path (specs/032-domain-path): domain path end date, ticks and last domain checks; missing in older files.
  const pa=d.saa_path===undefined?{end:"",start:"",done:{},v:{}}:cleanPath(d.saa_path);
  if(!pa)throw new Error("percorso per domini non valido");
  // saa_note (spec 040): the map; older files have none, so their mistakes wait for a yes or no.
  const nt=d.saa_note===undefined?seedNotes(w):cleanNotes(d.saa_note);
  if(!nt)throw new Error("mappa di ripasso non valida");
  const isU=u=>Array.isArray(u)&&u.length===2&&u.every(isCount)&&u[0]<=u[1];
  return {saa_ver:2,saa_wrong:[...new Set(w)],saa_topic:Object.fromEntries(Object.entries(t).map(([k,v])=>[k,{c:v.c,n:v.n}])),
    saa_hist:h.slice(0,30).map(({t,m,c,n,s,u})=>isU(u)?{t,m,c,n,s,u:[u[0],u[1]]}:{t,m,c,n,s}),
    saa_q:Object.fromEntries(Object.entries(q).map(([k,{n,c,f,r,d}])=>[k,{n,c,f,r,d}])),saa_date:dt,saa_check:Object.fromEntries(Object.entries(ck).filter(([,v])=>v)),saa_path:pa,saa_note:nt,exported:o.exported}}
function importProg(file){
  const c=$("impConf");c.classList.add("hide");progMsg("");if(!file)return;
  const fail=why=>progMsg(`Importazione non riuscita: ${why}. I tuoi progressi non sono cambiati.`,"bad");
  if(file.size>PMAX){fail("il file supera 1 MB");return}
  file.text().then(txt=>askReplace(parseProg(txt),"File esportato","Contenuto del file"))
    .catch(e=>fail(e&&e.message||"file illeggibile")).finally(()=>{$("impFile").value=""})}
// Asks before replacing this browser's progress with p (from a file or from GitHub); done() runs after saving.
function askReplace(p,src,srcNoDate,done){
  const c=$("impConf"),e=new Date(p.exported),when=isNaN(e)?"":e.toLocaleString("it-IT",{dateStyle:"short",timeStyle:"short"});
  const nw=p.saa_wrong.filter(id=>BY_ID[id]).length,nh=p.saa_hist.length;
  c.innerHTML=`${when?`${src} il ${esc(when)}: `:`${srcNoDate}: `}<b>${nw}</b> ${nw===1?"errore":"errori"} da ripassare, <b>${nh}</b> ${nh===1?"tentativo":"tentativi"} nello storico. I progressi di questo browser verranno <b>sostituiti</b>.<div class="row" style="margin-top:10px"><button class="btn" id="iNo">Annulla</button><button class="btn pri" id="iYes">Sostituisci</button></div>`;
  c.classList.remove("hide");c.scrollIntoView({block:"nearest"});
  $("iNo").onclick=()=>{c.classList.add("hide");progMsg("Importazione annullata.")};
  $("iYes").onclick=()=>{for(const k in PDEF)LS.set(k,p[k]);
    const saved=Object.keys(PDEF).every(k=>JSON.stringify(LS.get(k,null))===JSON.stringify(p[k]));
    if(saved&&done)done();
    home();$("prog").scrollIntoView({block:"nearest"});
    saved?progMsg("Progressi importati.","ok"):progMsg("Importazione non riuscita: il browser non consente di salvare i dati.","bad")}}

/* ---------- sync with a secret GitHub gist (docs/specs/016-gist-sync.md) ---------- */
// No server: the browser calls the GitHub REST API with the user's token (Gists permission only).
// saa_sync = {token, gist, at}: at = updated_at of the gist after this browser's last upload or download.
// It is never exported (not in PDEF), so the token never ends up in a progress file.
const GH="https://api.github.com",GFILE="saa-progress.json",GDESC="SAA-C03 simulator progress (saa-c03-simulator)",SK="saa_sync";
const syncCfg=()=>{const c=LS.get(SK,null);return isObj(c)&&typeof c.token==="string"&&c.token?c:null};
async function gh(path,token,method="GET",body){
  let r;try{r=await fetch(GH+path,{method,cache:"no-store",headers:{Accept:"application/vnd.github+json",Authorization:`Bearer ${token}`,...(body?{"Content-Type":"application/json"}:{})},body:body?JSON.stringify(body):undefined})}
  catch(e){throw new Error("GitHub non raggiungibile: controlla la connessione")}
  if(!r.ok){const e=new Error(r.status===401?"token non valido o scaduto":r.status===403?"il token non ha il permesso Gists (scrittura) o hai superato il limite di richieste":r.status===404?"salvataggio non trovato su GitHub":`errore ${r.status} da GitHub`);e.status=r.status;throw e}
  return r.json()}
const gistFile=g=>g&&g.files&&g.files[GFILE];
async function gistText(g,token){const f=gistFile(g);if(!f)throw new Error("il gist non contiene "+GFILE);
  if(!f.truncated)return f.content;
  const r=await fetch(f.raw_url,{cache:"no-store"});if(!r.ok)throw new Error(`errore ${r.status} da GitHub`);return r.text()}
const saveCfg=c=>{LS.set(SK,c);return JSON.stringify(LS.get(SK,null))===JSON.stringify(c)};
const fmtWhen=s=>{const d=new Date(s);return isNaN(d)?"":d.toLocaleString("it-IT",{dateStyle:"short",timeStyle:"short"})};
function syncUI(){
  const box=$("sync"),c=syncCfg();if(!box)return;
  box.innerHTML=c?`<p class="note" style="margin:0 0 10px">Collegato a un gist segreto del tuo account GitHub${c.at?` · ultima sincronizzazione: ${esc(fmtWhen(c.at))}`:""}.</p>
    <div class="row"><button class="btn" id="ghUp">Carica su GitHub</button><button class="btn" id="ghDown">Scarica da GitHub</button><button class="btn ghost" id="ghOff">Scollega</button></div>`
   :`<p class="note" style="margin:0 0 10px">Per avere gli stessi progressi su telefono e PC senza passare file: crea su GitHub un <a href="https://github.com/settings/personal-access-tokens/new" target="_blank" rel="noopener">token fine-grained ↗</a> con il solo permesso <b>Gists: Read and write</b>, poi incollalo qui su ogni dispositivo. Il token resta salvato solo in questo browser.</p>
    <div class="row"><input class="inp" type="password" id="ghTok" autocomplete="off" spellcheck="false" placeholder="github_pat_…" aria-label="Token GitHub"><button class="btn pri" id="ghOn">Collega</button></div>`;
  if(c){$("ghUp").onclick=()=>syncRun(syncUp);$("ghDown").onclick=()=>syncRun(syncDown);
    $("ghOff").onclick=()=>{try{localStorage.removeItem(SK)}catch(e){}syncUI();progMsg("GitHub scollegato: il token è stato tolto da questo browser. Il gist resta nel tuo account.")}}
  else $("ghOn").onclick=()=>syncRun(syncConnect)}
// Runs one sync action with the buttons disabled; errors become a red message, data unchanged.
async function syncRun(fn){
  const bs=[...$("sync").querySelectorAll("button")];bs.forEach(b=>b.disabled=true);$("impConf").classList.add("hide");progMsg("Collegamento a GitHub…");
  try{await fn()}catch(e){progMsg(`Sincronizzazione non riuscita: ${e&&e.message||"errore sconosciuto"}. I tuoi progressi non sono cambiati.`,"bad")}
  finally{bs.forEach(b=>b.disabled=false)}}
async function syncConnect(){
  const token=$("ghTok").value.trim();if(!token)throw new Error("incolla prima il token");
  const list=await gh("/gists?per_page=100",token);
  const found=Array.isArray(list)&&list.find(g=>gistFile(g)&&g.description===GDESC);
  if(found){if(!saveCfg({token,gist:found.id,at:""}))throw new Error("il browser non consente di salvare i dati");syncUI();
    progMsg("Collegato. Su GitHub c'è già un salvataggio: tocca «Scarica da GitHub» per usarlo qui, oppure «Carica su GitHub» per sostituirlo con i progressi di questo browser.","ok");return}
  const g=await gh("/gists",token,"POST",{description:GDESC,public:false,files:{[GFILE]:{content:progText()}}});
  if(!saveCfg({token,gist:g.id,at:g.updated_at||""}))throw new Error("il browser non consente di salvare i dati");
  syncUI();progMsg("Collegato: i progressi di questo browser sono stati caricati in un gist segreto.","ok")}
async function syncUp(force){
  const c=syncCfg();let g;
  try{g=await gh(`/gists/${encodeURIComponent(c.gist)}`,c.token)}catch(e){if(e.status!==404)throw e}
  // Someone uploaded from another device after this browser's last sync: ask before overwriting.
  if(g&&!force&&g.updated_at&&g.updated_at!==c.at){const box=$("impConf");
    box.innerHTML=`Il salvataggio su GitHub è stato aggiornato da un altro dispositivo il ${esc(fmtWhen(g.updated_at))}. Se carichi, lo <b>sostituisci</b> con i progressi di questo browser.<div class="row" style="margin-top:10px"><button class="btn" id="uNo">Annulla</button><button class="btn pri" id="uYes">Carica comunque</button></div>`;
    box.classList.remove("hide");progMsg("");$("uNo").onclick=()=>{box.classList.add("hide");progMsg("Caricamento annullato.")};
    $("uYes").onclick=()=>{box.classList.add("hide");syncRun(()=>syncUp(true))};return}
  const body={files:{[GFILE]:{content:progText()}}};
  const r=g?await gh(`/gists/${encodeURIComponent(c.gist)}`,c.token,"PATCH",body):await gh("/gists",c.token,"POST",{description:GDESC,public:false,...body});
  saveCfg({...c,gist:r.id,at:r.updated_at||""});syncUI();progMsg("Progressi caricati su GitHub.","ok")}
async function syncDown(){
  const c=syncCfg(),g=await gh(`/gists/${encodeURIComponent(c.gist)}`,c.token);
  const p=parseProg(await gistText(g,c.token));progMsg("");
  askReplace(p,"Salvataggio su GitHub, esportato","Salvataggio su GitHub",()=>saveCfg({...c,at:g.updated_at||""}))}
const $=id=>document.getElementById(id);
const esc=s=>String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const shuf=a=>{a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a};
const L="ABCDEF";  // six options in the "Choose three" questions (spec 024)

const refHTML=t=>{const x=T[t];if(!x)return"";return `<div class="ref">Topic: <b>${esc(x.n)}</b> · Course guide: ${esc(x.m)}</div><details><summary>Diagram and review notes</summary>${diag(t)}<ul>${x.p.map(p=>`<li>${esc(p)}</li>`).join("")}</ul><div class="links">${x.l.map(([n,u])=>`<a href="${esc(u)}" target="_blank" rel="noopener">${esc(n)} ↗</a>`).join("")}</div></details>`};

let S=null,tick=null,view="home";
function show(v){view=v;for(const x of["home","exam","res","atlas","gl"])$(x).classList.toggle("hide",x!==v);$("tbar").classList.toggle("hide",v!=="exam");$("tabs").classList.toggle("hide",v==="exam");
 for(const b of $("tabs").children)b.classList.toggle("on",b.dataset.v===v);window.scrollTo(0,0)}
function schBtn(){const b=$("goSch");if(!b)return;const n=notes(),m=mapIds(n).length,w=pendIds(n).length;
  b.textContent=`La mia mappa · ${m}${w?` · ${w} da decidere`:""}`;b.classList.toggle("hide",!(m||w)||!hasGlossary())}
function home(){
  clearInterval(tick);S=null;show("home");$("sub").textContent="· "+B.length+" domande";
  $("impConf").classList.add("hide");progMsg("");syncUI();
  $("bankN").textContent=B.length;resumeCard();pracCard();
  const w=wrongIds();$("wrongN").textContent=w.length;$("goWrong").disabled=!w.length;$("goWrong").textContent=w.length>WRONG_N?`Ripassa ${WRONG_N} di ${w.length}`:"Ripassa";
  schBtn();
  const qs=qState(),seen=B.filter(q=>qs[q.id]?.n),first=seen.filter(q=>qs[q.id].f).length,today=ymd();
  const due=w.filter(id=>qs[id]?.d!==today).length;
  $("wrongDue").textContent=w.length?(due<w.length?`${due} da ripassare oggi · ${w.length-due} già fatte oggi`:`tutte da ripassare oggi`):"";
  const pc=Math.round(seen.length/(B.length||1)*100),fp=seen.length?Math.round(first/seen.length*100):0;
  $("cov").innerHTML=`<h3>Copertura della banca</h3><div class="weak"><div class="bar"><div class="l"><span>Domande viste</span><span>${seen.length}/${B.length} · ${pc}%</span></div><div class="t"><i style="width:${pc}%"></i></div></div>`
    +(seen.length?`<div class="bar"><div class="l"><span>Giuste al primo tentativo</span><span>${first}/${seen.length} · ${fp}%</span></div><div class="t"><i class="${fp<70?"lo":""}" style="width:${fp}%"></i></div></div>`:"")+`</div>`+(seen.length?`<p class="note" style="margin:6px 0 0">È l'indicatore più affidabile: una domanda già vista si ricorda. Esame e pratica propongono prima le domande che non hai ancora visto.</p>`:"");
  ready();
  const h=LS.get("saa_hist",[]);
  $("hist").innerHTML=h.length?`<h3>Ultimi tentativi</h3><table><thead><tr><th>Data</th><th>Modalità</th><th style="text-align:right">Corrette</th><th style="text-align:right">Stima</th></tr></thead><tbody>${h.slice(0,8).map(r=>`<tr><td>${esc(r.t)}</td><td>${esc(r.m)}</td><td class="n">${r.c}/${r.n}</td><td class="n">${r.s}</td></tr>`).join("")}</tbody></table>`:"";
  const st=LS.get("saa_topic",{});const ws=Object.entries(st).filter(([k,v])=>T[k]&&v.n>=3).map(([k,v])=>[k,v.c/v.n,v.n]).sort((a,b)=>a[1]-b[1]).slice(0,5);
  $("weak").innerHTML=ws.length?`<h3>Argomenti da ripassare</h3><div class="weak">${ws.map(([k,p,n])=>`<div class="bar"><div class="l"><span>${esc(T[k].n)}</span><span>${Math.round(p*100)}% su ${n}</span></div><div class="t"><i class="${p<.7?"lo":""}" style="width:${Math.round(p*100)}%"></i></div></div>`).join("")}</div>`:"";
  // Per reasoning type, from saa_q (answers and right answers per question): no new storage (spec 024, research R8).
  const kc={};for(const q of B){const e=qs[q.id];if(!e?.n||!KINDS[q.kind])continue;const x=kc[q.kind]=kc[q.kind]||{c:0,n:0};x.n+=e.n;x.c+=e.c}
  const kl=Object.keys(KINDS).filter(k=>kc[k]?.n>=5);
  $("kinds").innerHTML=kl.length?`<h3>Tipi di domanda</h3><div class="weak">${kl.map(k=>{const{c,n}=kc[k],p=Math.round(c/n*100);
    return `<div class="bar"><div class="l"><span>${KINDS[k]}</span><span>${c}/${n} · ${p}%</span></div><div class="t"><i class="${p<70?"lo":""}" style="width:${p}%"></i></div></div>`
      +(p<70?`<button class="btn ghost" data-kind="${k}">Pratica su questo tipo</button>`:"")}).join("")}</div>`:"";
  // Per requirement qualifier, from saa_q, weakest first: no new storage (specs/031-qualifier-stats/spec.md).
  const qc=qualStats(qs),ql=Object.keys(QUALS).filter(k=>qc[k]?.n>=QMIN).sort((a,b)=>qc[a].c/qc[a].n-qc[b].c/qc[b].n);
  if($("quals"))$("quals").innerHTML=ql.length?`<h3>Qualificatori</h3><p class="note" style="margin:0 0 6px">Quanto rispondi bene quando la domanda chiede una soluzione «MOST cost-effective», «LEAST operational overhead»…</p><div class="weak">${ql.map(k=>{const{c,n,seen,tot}=qc[k],p=Math.round(c/n*100);
    return `<div class="bar"><div class="l"><span>${QUALS[k]}</span><span>${p}% · ${seen}/${tot} viste</span></div><div class="t"><i class="${p<70?"lo":""}" style="width:${p}%"></i></div></div>`
      +(p<70?`<button class="btn ghost" data-qual="${k}">Pratica su questo qualificatore</button>`:"")}).join("")}</div>`:"";
  // Per exam guide task statement, from saa_q: no new storage (spec 026, research R6).
  const ts=taskStats(qs),tl=Object.keys(GT).filter(id=>ts[id]?.n>=5),wt=weakTask(ts);
  $("tasks").innerHTML=tl.length?`<h3>Task della guida d'esame</h3><div class="weak">${tl.map(id=>{const{c,n,seen}=ts[id],p=Math.round(c/n*100);
    return `<div class="bar"><div class="l"><span>${id} ${esc(GT[id].title)}</span><span>${p}% · ${seen} viste</span></div><div class="t"><i class="${p<70?"lo":""}" style="width:${p}%"></i></div></div>`
      +(id===wt?`<button class="btn ghost" data-task="${id}">Pratica su questo task</button>`:"")}).join("")}</div>`:"";
}
// {task: {c, n, seen}}: right answers, answers given and questions seen per exam guide task statement (spec 026).
function taskStats(qs){const r={};for(const q of B){const e=qs[q.id];if(!e?.n||!GT[q.task])continue;const x=r[q.task]=r[q.task]||{c:0,n:0,seen:0};x.n+=e.n;x.c+=e.c;x.seen++}return r}
// The weakest task with at least 10 answers and under 70% right, or null.
function weakTask(ts){const l=Object.entries(ts).filter(([id,v])=>GT[id]&&v.n>=10&&v.c/v.n<.7).sort((a,b)=>a[1].c/a[1].n-b[1].c/b[1].n);return l.length?l[0][0]:null}
/* ---------- readiness panel (docs/specs/020-readiness.md) ---------- */
// Targets with a margin over the pass mark: 720 on the linear estimate is about 69% right.
const READY={exam:750,first:75,cov:80,topic:70,minSeen:100,sim:85};  // sim: % right in the last 3 exams/sprints (spec 025)
// A final-week exam counts as a full exam in the readiness panel and in the plan (specs/028-final-week-exam, A3).
const isExam=m=>m==="Esame"||m==="Finale";
const dayNum=s=>{const[y,m,d]=s.split("-").map(Number);return Math.round(Date.UTC(y,m-1,d)/864e5)};
// saa_hist stores "DD/MM HH:MM" without a year: the most recent date, up to today, with that day and month.
const histDay=t=>{const m=/^(\d\d)\/(\d\d)/.exec(t||"");if(!m)return null;const today=ymd(),y=+today.slice(0,4);
  const s=`${y}-${m[2]}-${m[1]}`;return s>today?`${y-1}-${m[2]}-${m[1]}`:s};
let editDate=false;
// Study path from the days left (spec 025, research R7): full > 28, fast 7-28, ultra 2-6, light 1, day 0.
const PATHS={full:"completo",fast:"fast",ultra:"ultra-fast",light:"ripasso leggero",day:"giorno dell'esame"};
const pathOf=left=>left===null||left<0?"none":left>28?"full":left>=7?"fast":left>=2?"ultra":left===1?"light":"day";
// Pre-exam checklist by period (adapted from the MIT study roadmap to the app and to the online exam); state in saa_check.
const CHECK={
  w2:["2 settimane prima",[["book","Esame prenotato: controlla data, ora e fuso orario nella conferma"],["id","Documento d'identità valido, con lo stesso nome della prenotazione"],["sys","Esame online: test di sistema di Pearson VUE sul computer e nella stanza che userai"],["path","Completa i 4 domini del percorso"]]],
  w1:["1 settimana prima",[["exams","Almeno 2 esami completi a tempo questa settimana"],["wrong","Lista degli errori ripassata ogni giorno"],["cmp","Rileggi i Confronti e la Sintesi del glossario"],["room","Esame online: scrivania sgombra, stanza tranquilla, connessione stabile"]]],
  d1:["Giorno prima",[["light","Solo ripasso leggero: Tips & tricks e glossario, niente argomenti nuovi"],["docs","Documento pronto e orario confermato"],["sleep","Dormi bene: la lucidità vale più di un'ora di studio"]]],
  d0:["Giorno dell'esame",[["early","Collegati o arriva 30 minuti prima per il check-in"],["qual","Leggi la frase finale di ogni domanda: cerca il qualificatore (MOST, LEAST…)"],["flag","Segna le domande dubbie per la revisione e tornaci alla fine"],["all","Rispondi a tutte: una risposta lasciata vuota conta come sbagliata"]]]};
const CHECK_KEYS=new Set(Object.entries(CHECK).flatMap(([p,[,l]])=>l.map(([k])=>`${p}.${k}`)));
const periodOf=left=>left===null||left<0?null:left===0?"d0":left===1?"d1":left<=7?"w1":left<=14?"w2":null;
// Domain thresholds (spec 028): enough of the domain's questions seen and enough right answers, from saa_q.
const DOM_PASS={seen:80,right:75};
const checkState=()=>{const o=LS.get("saa_check",{});return isObj(o)?o:{}};
/* ---------- domain path (specs/032-domain-path) ---------- */
// saa_path = {end, start, done: {"s:<topic>"|"l:<topic>"|"p:<domain>": true}, v: {"<domain>": last check %}}.
const PATH_DEF={end:"",start:"",done:{},v:{}},PATH_ERR=5,VER_N=30,VER_PASS=75;
const isPathKey=k=>/^(s|l):[a-z0-9]+$/.test(k)||/^p:[1-4]$/.test(k);
const isPct=x=>Number.isInteger(x)&&x>=0&&x<=100;
// Returns the sanitized path, or null if p is not a valid saa_path (used by the import too).
function cleanPath(p){if(!isObj(p))return null;const{end="",start="",done={},v={}}=p;
  if(![end,start].every(s=>s===""||isDate(s))||!isObj(done)||!isObj(v))return null;
  if(!Object.entries(done).every(([k,x])=>isPathKey(k)&&typeof x==="boolean")||!Object.entries(v).every(([k,x])=>/^[1-4]$/.test(k)&&isPct(x)))return null;
  return {end,start,done:Object.fromEntries(Object.entries(done).filter(([,x])=>x)),v:{...v}}}
const pathState=()=>cleanPath(LS.get("saa_path",PATH_DEF))||{end:"",start:"",done:{},v:{}};
const dayStr=n=>new Date(n*864e5).toISOString().slice(0,10);
const shortDay=s=>new Date(s+"T12:00").toLocaleDateString("it-IT",{day:"numeric",month:"short"});
// A topic belongs to the domain with most of its questions (ties: the lower one), in topics.json order (FR-002).
let DT=null,DPAT=null;
function domTopics(){if(DT)return DT;const c={};for(const q of B){const x=c[q.topic]=c[q.topic]||[0,0,0,0,0];x[q.domain]++}
  DT={1:[],2:[],3:[],4:[]};for(const k of Object.keys(T)){const x=c[k];if(!x)continue;let d=1;for(let i=2;i<=4;i++)if(x[i]>x[d])d=i;DT[d].push(k)}return DT}
// A pattern belongs to the domain of the questions that cite it; one never cited goes by its group.
const PATG_DOM={security:1,resilience:2,performance:3,data:3,networking:3,cost:4};
function domPatterns(){if(DPAT)return DPAT;const ks=Object.keys(LN.patterns);if(!ks.length)return {1:[],2:[],3:[],4:[]};
  const c={};for(const q of B)for(const p of q.pat||[]){const x=c[p]=c[p]||[0,0,0,0,0];x[q.domain]++}
  DPAT={1:[],2:[],3:[],4:[]};for(const p of ks){const x=c[p];let d=PATG_DOM[LN.patterns[p].group]||1;if(x){d=1;for(let i=2;i<=4;i++)if(x[i]>x[d])d=i}DPAT[d].push(p)}return DPAT}
const domLabs=d=>Object.values(LABS).filter(l=>domTopics()[d].includes(l.topic));
// End day of each domain stage: from start to end in proportion to the questions of the domains so far (FR-003).
function stageEnds(p){if(!p.end)return null;const s=p.start&&p.start<=p.end?p.start:ymd(),a=dayNum(s),span=Math.max(0,dayNum(p.end)-a);
  const n=[0,1,2,3,4].map(d=>B.filter(q=>q.domain===d).length),tot=n[1]+n[2]+n[3]+n[4]||1;let cum=0;
  return [null,...[1,2,3,4].map(d=>{cum+=n[d];return dayStr(a+Math.round(span*cum/tot))})]}
// Steps of one domain, in study order: {y done, t label, v value, k tick key, act action}.
function domSteps(d,p,qs,w){
  const l=B.filter(q=>q.domain===d),sn=l.filter(q=>qs[q.id]?.n),n=sn.reduce((a,q)=>a+qs[q.id].n,0),c=sn.reduce((a,q)=>a+qs[q.id].c,0);
  const cov=Math.round(sn.length/(l.length||1)*100),pr=n?Math.round(c/n*100):null,we=w.filter(id=>BY_ID[id].domain===d).length,ver=p.v[d],pats=domPatterns()[d];
  const st=[];
  for(const t of domTopics()[d]){st.push({k:"s:"+t,y:!!p.done["s:"+t],t:"Slide · "+T[t].m,top:t,act:"lesson:"+t});
    st.push({k:"l:"+t,y:!!p.done["l:"+t],t:"Lezione letta",top:t,act:"lesson:"+t})}
  // The step stays even without learn.json (slow or missing), so a domain is never completed with patterns not reviewed.
  st.push({k:"p:"+d,y:!!p.done["p:"+d],t:`Pattern d'esame riletti (${pats.length||"non ancora caricati"})`,act:"pats:"+d});
  st.push({y:cov>=DOM_PASS.seen&&pr!==null&&pr>=DOM_PASS.right,t:`Domande: ${DOM_PASS.seen}% viste e ${DOM_PASS.right}% giuste`,v:`${pr===null?"–":pr+"%"} · ${cov}% viste`,act:"dom:"+d});
  st.push({y:we<=PATH_ERR&&cov>=DOM_PASS.seen,t:`Errori del dominio: al massimo ${PATH_ERR} in lista`,v:`${we} in lista`,act:we?"wrongd:"+d:""});
  st.push({y:ver!==undefined&&ver>=VER_PASS,t:`Verifica: ${VER_N} domande in ${VER_N*2} minuti, almeno ${VER_PASS}%`,v:ver===undefined?"mai fatta":`ultima: ${ver}%`,act:"ver:"+d});
  return st}
// Domain stages the user has opened or closed; null = only the stage in progress is open.
let pOpen=null,editEnd=false;
const tickBtn=(k,y,t)=>`<button class="ckb" role="checkbox" aria-checked="${y}" data-pk="${esc(k)}"><i aria-hidden="true">${y?"✓":"○"}</i><span>${esc(t)}</span></button>`;
function stepsHTML(d,st){const out=[],done=new Set();
  for(const s of st){if(s.top){if(done.has(s.top))continue;done.add(s.top);const[a,b]=st.filter(x=>x.top===s.top);
      out.push(`<li class="ptop ${a.y&&b.y?"y":"n"}"><div class="ph"><b>${esc(T[s.top].n)}</b><button class="act" data-act="lesson:${s.top}" aria-label="Apri la lezione: ${esc(T[s.top].n)}">Apri</button></div>${tickBtn(a.k,a.y,a.t)}${tickBtn(b.k,b.y,b.t)}</li>`);continue}
    if(s.k){out.push(`<li class="ptop ${s.y?"y":"n"}">${tickBtn(s.k,s.y,s.t)}<button class="act" data-act="${s.act}">Apri i pattern</button></li>`);
      const labs=domLabs(d);if(labs.length)out.push(`<li class="ptop labs"><b>Laboratori (facoltativi)</b>${labs.map(x=>`<button class="act" data-act="lab:${x.id}">${esc(x.title)}</button>`).join("")}</li>`);continue}
    out.push(`<li class="${s.y?"y":"n"}"><i aria-hidden="true">${s.y?"✓":"○"}</i>${s.act?`<button class="act" data-act="${s.act}">${esc(s.t)}</button>`:`<span>${esc(s.t)}</span>`}<span>${esc(s.v)}</span></li>`)}
  return out.join("")}
function ready(){
  // Dates typed but not saved yet survive a re-render (tick, other date saved, learn.json arrived).
  const draft=["rdDate","rdEndDate"].map(id=>[id,$(id)]).filter(([,x])=>x&&x.value!==x.defaultValue).map(([id,x])=>[id,x.value]);
  // "toggle" fires after the change: a stage opened just before this re-render is noted here.
  $("ready").querySelectorAll("details.pdom").forEach(noteOpen);
  const el=$("ready"),date=LS.get("saa_date",""),today=ymd(),h=LS.get("saa_hist",[]),qs=qState(),w=wrongIds(),p=pathState();
  const has=isDate(date)&&!editDate,left=isDate(date)?dayNum(date)-dayNum(today):null,path=pathOf(left);
  const seen=B.filter(q=>qs[q.id]?.n),first=seen.filter(q=>qs[q.id].f).length;
  const ex=h.filter(r=>isExam(r.m)).slice(0,3),avg=ex.length?Math.round(ex.reduce((a,r)=>a+r.s,0)/ex.length):null;
  const sim=h.filter(r=>(isExam(r.m)||r.m==="Sprint")&&r.n>0).slice(0,3),sp=sim.length?Math.round(sim.reduce((a,r)=>a+r.c/r.n,0)/sim.length*100):null;
  const fp=seen.length?Math.round(first/seen.length*100):null,cov=Math.round(seen.length/(B.length||1)*100);
  const st=LS.get("saa_topic",{}),tops=Object.entries(st).filter(([k,v])=>T[k]&&isObj(v)&&v.n>=5);
  const low=tops.filter(([,v])=>v.c/v.n<READY.topic/100).length;
  const checks=[
    [ex.length>=3&&avg>=READY.exam,`Media degli ultimi 3 esami ≥ ${READY.exam}`,avg===null?"nessun esame":`${avg}${ex.length<3?` · ${ex.length}/3`:""}`],
    [sim.length>=3&&sp>=READY.sim,`${READY.sim}% nelle ultime 3 simulazioni`,sim.length<3?`${sim.length}/3`:`${sp}%`],
    [seen.length>=READY.minSeen&&fp>=READY.first,`Giuste al primo tentativo ≥ ${READY.first}%`,fp===null?"–":`${fp}% su ${seen.length}`],
    [cov>=READY.cov,`Banca vista ≥ ${READY.cov}%`,`${cov}%`],
    [tops.length>0&&!low,`Nessun argomento sotto il ${READY.topic}%`,tops.length?`${low} sotto`:"–"]];
  // Domain stages, in order 1 → 4 (user choice of 2026-12-19); the first not completed is the one in progress.
  const ends=stageEnds(p),doms=[1,2,3,4].map(d=>{const s=domSteps(d,p,qs,w);return {d,s,n:s.filter(x=>x.y).length,ok:s.every(x=>x.y)}});
  const cur=doms.find(x=>!x.ok)?.d??0,open=pOpen||new Set([cur||"f"]);
  const stage=x=>{const e=ends&&ends[x.d],late=e&&!x.ok?dayNum(today)-dayNum(e):null;
    return x.ok?"Completato":late>0?`In ritardo di ${late} ${late===1?"giorno":"giorni"}`:e?(late===0?"In linea · si chiude oggi":`In linea · ${-late===1?"manca 1 giorno":`mancano ${-late} giorni`}`):"Imposta la data di fine percorso"};
  const ok=checks.filter(c=>c[0]).length+doms.filter(x=>x.ok).length,tot=checks.length+4;
  // The next step: the first not done of the stage in progress; after the four domains, an exam.
  const nx=cur?doms[cur-1].s.find(x=>!x.y):null;
  const fwk=left!==null&&left>=0&&left<=7,lastEx=h.find(r=>isExam(r.m)),gap=lastEx&&histDay(lastEx.t)?dayNum(today)-dayNum(histDay(lastEx.t)):null;
  const ago=gap===null?"mai fatto":gap===0?"fatto oggi":gap===1?"fatto ieri":`${gap} giorni fa`;
  const go=nx?[`Continua: dominio ${cur} · ${nx.top?T[nx.top].n+" · "+(nx.k[0]==="s"?"slide":"lezione"):nx.t}`,nx.act||"lesson:"+nx.top]
    :[fwk?"Continua: Esame finale":"Continua: esame completo",fwk?"final":"exam"];
  $("goFinal")?.classList.toggle("pri",fwk);$("goExam").classList.toggle("pri",!fwk);
  const li=l=>l.map(([y,t,v,a])=>`<li class="${y?"y":"n"}"><i aria-hidden="true">${y?"✓":"○"}</i>${a?`<button class="act" data-act="${a}">${esc(t)}</button>`:`<span>${esc(t)}</span>`}<span>${esc(v)}</span></li>`).join("");
  const per=has?periodOf(left):null,cs=checkState();
  const ckl=per?`<h3>Checklist · ${CHECK[per][0]}</h3><ul class="ck ckl" id="rdCheck">${CHECK[per][1].map(([k,t])=>{const id=`${per}.${k}`,on=cs[id]===true;
    return `<li class="${on?"y":"n"}"><button class="ckb" role="checkbox" aria-checked="${on}" data-ck="${id}"><i aria-hidden="true">${on?"✓":"○"}</i><span>${esc(t)}</span></button></li>`}).join("")}</ul>`:"";
  const when=isDate(date)?new Date(date+"T12:00").toLocaleDateString("it-IT",{weekday:"short",day:"numeric",month:"short"}):"";
  const cd=left===null?"":left>1?`Esame tra ${left} giorni`:left===1?"Esame domani":left===0?"Esame oggi: in bocca al lupo!":"La data dell'esame è passata";
  const hasEnd=!!p.end&&!editEnd,sugg=p.end||(left!==null&&left>7?dayStr(dayNum(date)-7):"");
  el.innerHTML=`<div class="rh"><h2>Pronto all'esame?</h2>${has?`<span class="note">${esc(when)}</span>`:""}</div>`
    +(has?`<div class="row"><span class="cd" id="rdCd">${esc(cd)}</span><span style="flex:1"></span><button class="btn ghost" id="rdEdit">Cambia data</button></div>${path!=="none"?`<p class="note" id="rdPath" style="margin:0">Percorso: ${PATHS[path]}</p>`:""}`
     :`<div class="row"><input class="inp" type="date" id="rdDate" aria-label="Data dell'esame" value="${isDate(date)?date:""}"><button class="btn pri" id="rdSave">Salva data</button></div>
       <p class="note" style="margin:0">Imposta la data dell'esame per il conto alla rovescia e la checklist.</p>`)
    +`<p class="rv ${ok===tot?"pass":"fail"}" id="rdVerdict">${ok===tot?"Sì: tutti gli obiettivi raggiunti":`Non ancora: ${ok}/${tot} obiettivi`}</p>`
    +`<h3>Percorso per domini</h3>`
    +(hasEnd?`<div class="row" id="rdEnd"><span>Completa i 4 domini entro <b>${esc(shortDay(p.end))}</b></span><span style="flex:1"></span><button class="btn ghost" id="rdEndEdit">Cambia</button></div>`
      +(isDate(date)&&p.end>date?`<p class="note bad" id="rdEndWarn" style="margin:0">La fine del percorso è dopo l'esame: anticipala per avere tempo per la fase finale.</p>`:"")
     :`<div class="row" id="rdEnd"><label class="note" for="rdEndDate" style="margin:0">Completa i 4 domini entro</label><input class="inp" type="date" id="rdEndDate" min="${today}" value="${sugg}"><button class="btn pri" id="rdEndSave">Salva</button></div>
       <p class="note" id="rdEndMsg" style="margin:0">Ogni dominio avrà la sua data di fine, in proporzione alle sue domande. Nessuna scadenza giornaliera.</p>`)
    +`<button class="btn pri" id="rdGo" data-act="${go[1]}">${esc(go[0])}</button>`
    +`<div id="rdRoute">${doms.map(x=>`<details class="pdom ${x.ok?"y":"n"}" id="rdD${x.d}" data-d="${x.d}" data-o="${open.has(x.d)?1:0}"${open.has(x.d)?" open":""}><summary><i aria-hidden="true">${x.ok?"✓":"○"}</i><span>${x.d} · ${DS[x.d]}${ends?` · entro ${esc(shortDay(ends[x.d]))}`:""}</span><span>${x.n}/${x.s.length}</span></summary>`
      +`<p class="note pst" style="margin:0">${esc(stage(x))}</p><ul class="ck">${stepsHTML(x.d,x.s)}</ul></details>`).join("")}`
    +`<details class="pdom" id="rdFinal" data-d="f" data-o="${open.has("f")?1:0}"${open.has("f")?" open":""}><summary><i aria-hidden="true">${checks.every(c=>c[0])?"✓":"○"}</i><span>Fase finale${has?" · fino all'esame":""}</span><span>${checks.filter(c=>c[0]).length}/${checks.length}</span></summary>`
    +`<p class="note pst" style="margin:0">Dopo i 4 domini: esami completi a tempo fino a raggiungere tutti gli obiettivi.</p><ul class="ck" id="rdChecks">${li(checks)}</ul>`
    +`<ul class="ck" id="rdExam">${li([[gap!==null&&gap<=2,fwk?"Esame finale (65 domande mirate)":"Esame completo (65 domande, 130 minuti)",ago,fwk?"final":"exam"]])}</ul></details></div>${ckl}`;
  for(const[id,v]of draft)if($(id))$(id).value=v;
  if(has)$("rdEdit").onclick=()=>{editDate=true;ready();$("rdDate").focus()};
  else $("rdSave").onclick=()=>{const v=$("rdDate").value;if(!isDate(v)){$("rdDate").focus();return}LS.set("saa_date",v);editDate=false;ready()};
  if(hasEnd)$("rdEndEdit").onclick=()=>{editEnd=true;ready();$("rdEndDate").focus()};
  else $("rdEndSave").onclick=()=>{const v=$("rdEndDate").value;
    if(!isDate(v)||v<today){$("rdEndMsg").textContent="Scegli una data da oggi in poi.";$("rdEndMsg").classList.add("bad");$("rdEndDate").focus();return}
    const q=pathState();LS.set("saa_path",{...q,end:v,start:q.start&&q.start<=today?q.start:today});editEnd=false;pOpen=null;ready()};
}
// Remembers which stages are open, so a tick does not close the one being read ("toggle" does not bubble).
function noteOpen(x){if(x.open===(x.dataset.o==="1"))return;x.dataset.o=x.open?"1":"0";
  if(!pOpen)pOpen=new Set([...$("ready").querySelectorAll("details.pdom[open]")].map(z=>z.dataset.d==="f"?"f":+z.dataset.d));
  const k=x.dataset.d==="f"?"f":+x.dataset.d;if(x.open)pOpen.add(k);else pOpen.delete(k)}
$("ready").addEventListener("toggle",e=>{const x=e.target.closest?.("details.pdom");if(x)noteOpen(x)},true);
// Plan actions, path ticks and checklist (spec 025, 032): delegated, so they keep working after every re-render.
$("ready").addEventListener("click",e=>{
  const c=e.target.closest("[data-ck]");if(c){const s=checkState(),k=c.dataset.ck;if(!CHECK_KEYS.has(k))return;if(s[k])delete s[k];else s[k]=true;LS.set("saa_check",s);ready();return}
  const t=e.target.closest("[data-pk]");if(t){const k=t.dataset.pk;if(!isPathKey(k))return;const p=pathState();if(p.done[k])delete p.done[k];else p.done[k]=true;LS.set("saa_path",p);ready();return}
  const b=e.target.closest("[data-act]");if(!b)return;const a=b.dataset.act,i=a.indexOf(":"),kind=i<0?a:a.slice(0,i),arg=i<0?"":a.slice(i+1);
  if(kind==="lesson")sheetFor("top:"+arg,b);
  else if(kind==="pats"){const ks=domPatterns()[arg]||[];if(!locked())openSheet(`Pattern d'esame · dominio ${arg}`,ks.length?patListHTML(ks):`<p class="note">I pattern non sono ancora caricati. Controlla la connessione e riprova tra poco.</p>`,b)}
  else if(kind==="lab")openLab(arg,b);
  else if(kind==="wrongd")startWrong(+arg);
  else if(kind==="ver")startVer(+arg);
  else if(kind==="exam")startExam();
  else if(kind==="final")startFinal();
  else if(kind==="dom")pracWith({pDom:arg},false)});
// Labs (spec 025, User Story 6) open in the links sheet; set up in the labs section below.
// Interactive labs (spec 025, research R8): open in the links sheet, never during an exam or sprint in progress.
function openLab(id,opener){const l=LABS[id];if(!l||locked())return;openSheet(l.title,labHTML(id),opener);labBind($("shB"))}
// saved = an exam in progress restored from saa_exam (resumed after a reload or from the home card).
// kind: "exam" (65 questions, 130 min), "final" (final-week exam, specs/028-final-week-exam) or "sprint"
// (docs/specs/022-question-timing.md); all use mode "exam". src: {id: source} of a final exam, kept per item.
function build(ids,mode,saved,kind="exam",src={}){
  S=saved?{mode,items:saved.items.map(x=>({id:x.id,o:x.o,sel:x.sel,f:!!x.f,ms:x.ms||0,done:mode!=="exam"&&!!x.done,nw:x.nw,src:x.s})),cur:Math.min(Math.max(0,saved.cur|0),saved.items.length-1),end:saved.end,
      kind:KINDX.has(saved.k)?saved.k:"exam",dur:saved.dur||EXAM_MS}
    :{mode,items:ids.map(id=>({id,o:shuf(BY_ID[id].options.map((_,k)=>k)),sel:[],f:false,ms:0,done:false,src:src[id]})),cur:0,kind,dur:kind==="sprint"?SPRINT_MS:kind==="dom"?ids.length*PACE_MS:EXAM_MS};
  S.wd=saved?.wd||0;S.inRev=false;S.seenRev=false;S.rf="a";S.ti=null;S.t0=0;
  $("revw").classList.add("hide");$("rvConf").classList.add("hide");for(const x of["qbox","ctrl","nav"])$(x).classList.remove("hide");
  if(mode==="exam"){if(!saved)S.end=Date.now()+S.dur}else{$("timer").textContent=mode==="wrong"?"Ripasso":"Pratica";$("timer").classList.remove("warn")}
  $("check").classList.toggle("hide",mode==="exam");$("exam").classList.toggle("pr",mode!=="exam");$("finish").textContent=mode==="exam"?"Consegna":"Termina";$("quit").textContent=mode==="exam"?"Abbandona esame":"Esci e riprendi dopo";
  $("sub").textContent="· "+(mode==="exam"?(S.kind==="sprint"?"sprint":S.kind==="final"?"esame finale":S.kind==="dom"?"verifica di dominio":"esame"):mode==="wrong"?"ripasso errori":"pratica");
  show("exam");render();
  if(mode==="exam"){tick=setInterval(clock,1000);clock()}  // last: clock() may hand in an exam whose time is over
}
/* ---------- exam in progress (docs/specs/012-exam-mode.md) ---------- */
const KINDX=new Set(["exam","final","sprint","dom"]),EX="saa_exam",EXAM_MS=130*60000,SPRINT_MS=20*60000,SPRINT_N=10;
// k, dur and ms (time per question) arrived with spec 022: saved exams without them are still valid.
function saveExam(){if(S&&S.mode==="exam"&&S.end)LS.set(EX,{v:1,end:S.end,cur:S.cur,k:S.kind,dur:S.dur,items:S.items.map(({id,o,sel,f,ms,src})=>({id,o,sel,f,ms:Math.round(ms),...(src?{s:src}:{})}))})}
function clearExam(){try{localStorage.removeItem(EX)}catch(e){}}
// A saved item is usable only if it still matches the question in the bank.
const okItem=it=>{const q=isObj(it)&&BY_ID[it.id];if(!q||!Array.isArray(it.o)||!Array.isArray(it.sel)||(it.ms!==undefined&&!(Number.isFinite(it.ms)&&it.ms>=0))||(it.s!==undefined&&SRC&&!Object.prototype.hasOwnProperty.call(SRC,it.s)))return false;const n=q.options.length;
  return it.o.length===n&&new Set(it.o).size===n&&it.o.every(k=>Number.isInteger(k)&&k>=0&&k<n)&&it.sel.length<=q.answers.length&&it.sel.every(k=>it.o.includes(k))};
// Returns the saved exam, or null if there is none or it no longer matches the bank.
function loadExam(){const x=LS.get(EX,null);if(x===null)return null;
  const ok=isObj(x)&&x.v===1&&Number.isFinite(x.end)&&(x.dur===undefined||Number.isFinite(x.dur)&&x.dur>0)&&Array.isArray(x.items)&&x.items.length>0&&x.items.every(okItem);
  if(!ok){clearExam();return null}return x}
/* ---------- practice in progress (docs/specs/039-study-flow.md) ---------- */
// Same idea as the exam, without a timer. Checked answers are already in the statistics: resuming never counts them twice.
const PR="saa_prac";
function savePrac(){if(S&&S.mode!=="exam"&&S.items.some(x=>x.done||x.sel.length))LS.set(PR,{v:1,mode:S.mode,wd:S.wd,cur:S.cur,items:S.items.map(({id,o,sel,f,ms,done,nw})=>({id,o,sel,f,ms:Math.round(ms),done,nw:!!nw}))})}
function clearPrac(){try{localStorage.removeItem(PR)}catch(e){}}
function loadPrac(){const x=LS.get(PR,null);if(x===null)return null;
  const ok=isObj(x)&&x.v===1&&["prac","wrong"].includes(x.mode)&&Array.isArray(x.items)&&x.items.length>0&&x.items.every(it=>okItem(it)&&(!it.done||it.sel.length>0));
  if(!ok){clearPrac();return null}return x}
function pracCard(){const x=loadPrac(),c=$("resumeP");if(!c)return;c.classList.toggle("hide",!x);if(!x){c.innerHTML="";return}
  c.innerHTML=`<h2>${x.mode==="wrong"?"Ripasso errori":"Pratica"} in corso</h2><p>${x.items.filter(i=>i.done).length}/${x.items.length} domande verificate. Le risposte già verificate sono salvate.</p><div class="row"><button class="btn" id="prDrop">Chiudi pratica</button><span style="flex:1"></span><button class="btn pri" id="prGo">Riprendi</button></div>`;
  $("prGo").onclick=()=>{const y=loadPrac();if(y)build(null,y.mode,y);else home()};$("prDrop").onclick=()=>{clearPrac();pracCard()}}
const mmss=ms=>{const s=Math.round(ms/1000);return `${Math.floor(s/60)}:${String(s%60).padStart(2,"0")}`};
function resumeCard(){
  const x=loadExam(),rc=$("resume");if(!x){rc.classList.add("hide");rc.innerHTML="";return}
  const left=x.end-Date.now(),n=x.items.length,a=x.items.filter(i=>i.sel.length).length;
  const sp=x.k==="sprint",fi=x.k==="final",dv=x.k==="dom";
  rc.innerHTML=`<h2>${sp?"Sprint in corso":fi?"Esame finale in corso":dv?"Verifica di dominio in corso":"Esame in corso"}</h2><p>${left>0?`${a}/${n} risposte date · ${Math.ceil(left/60000)} minuti rimasti. Il timer continua anche ad app chiusa.`:`Il tempo è scaduto: ${a}/${n} risposte date.`}</p><p class="pmsg" id="resMsg" role="status"></p><div class="row" id="resRow"><button class="btn" id="resDrop">Abbandona</button><span style="flex:1"></span><button class="btn pri" id="resGo">${left>0?(sp?"Riprendi sprint":fi?"Riprendi esame finale":"Riprendi esame"):"Vedi risultato"}</button></div>`;
  rc.classList.remove("hide");
  $("resGo").onclick=()=>{const y=loadExam();if(y)build(null,"exam",y);else home()};
  $("resDrop").onclick=()=>{$("resRow").innerHTML=`<span>Abbandonare l'esame? Le risposte andranno perse.</span><span style="flex:1"></span><button class="btn" id="resKeep">No</button><button class="btn pri" id="resYes">Sì, abbandona</button>`;
    $("resKeep").onclick=resumeCard;$("resYes").onclick=()=>{clearExam();home()}};
}
function showRev(){stamp();S.ti=null;S.inRev=true;S.seenRev=true;for(const x of["qbox","ctrl","nav"])$(x).classList.add("hide");
  $("revw").classList.remove("hide");$("rvConf").classList.add("hide");renderRev();window.scrollTo(0,0)}
function hideRev(){S.inRev=false;$("revw").classList.add("hide");for(const x of["qbox","ctrl","nav"])$(x).classList.remove("hide");render();window.scrollTo(0,0)}
function renderRev(){
  const n=S.items.length,un=S.items.filter(x=>!x.sel.length).length,fl=S.items.filter(x=>x.f).length;
  const left=Math.max(0,S.end-Date.now());
  $("rvSum").textContent=`Risposte date: ${n-un}/${n} · senza risposta: ${un} · segnate: ${fl}.${un?` Tempo rimasto: ${mmss(left)}, circa ${mmss(left/un)} per ogni domanda senza risposta.`:""} Tocca una domanda per tornarci.`;
  for(const b of $("rvF").children)b.classList.toggle("on",b.dataset.rf===S.rf);
  const list=S.items.map((it,i)=>({it,i})).filter(({it})=>S.rf==="a"||(S.rf==="u"&&!it.sel.length)||(S.rf==="f"&&it.f));
  $("rvList").innerHTML=list.length?list.map(({it,i})=>{const st=it.sel.length?"Risposta: "+it.sel.map(k=>L[it.o.indexOf(k)]).sort().join(", "):"Senza risposta";
    return `<button class="rvi${it.sel.length?"":" u"}${it.f?" f":""}" data-ri="${i}" aria-label="Domanda ${i+1}: ${st}${it.f?", segnata":""}"><b>${i+1}${it.f?" ⚑":""}</b><span>${st}</span></button>`}).join("")
    :`<p class="note">Nessuna domanda in questo filtro.</p>`;
  saveExam()}
function askSubmit(){
  const un=S.items.filter(x=>!x.sel.length).length,c=$("rvConf");
  c.innerHTML=`${un?`<b>${un}</b> ${un===1?"domanda senza risposta conta":"domande senza risposta contano"} come ${un===1?"sbagliata":"sbagliate"}. `:""}Dopo la consegna non potrai più cambiare le risposte.<div class="row" style="margin-top:10px"><button class="btn" id="rvNo">Continua la revisione</button><button class="btn pri" id="rvYes">Sì, consegna</button></div>`;
  c.classList.remove("hide");$("rvNo").onclick=()=>c.classList.add("hide");$("rvYes").onclick=finish;c.scrollIntoView({block:"nearest"})}
function startExam(e,long){if(loadExam()){resumeCard();$("resMsg").textContent="Riprendi o abbandona l'esame in corso prima di iniziarne uno nuovo.";$("resMsg").className="pmsg bad";$("resume").scrollIntoView({block:"nearest"});return}
  let ids=[];for(const d of[1,2,3,4]){const pool=fresh(B.filter(q=>q.domain===d&&(!long||isLong(q))).map(q=>q.id));ids=ids.concat(pool.slice(0,MIX[d]))}build(shuf(ids),"exam")}
// Sprint: SPRINT_N questions from all domains in SPRINT_MS, like the exam (2 minutes each), unseen ones first.
function startSprint(){if(loadExam()){startExam();return}build(shuf(fresh(B.map(q=>q.id)).slice(0,SPRINT_N)),"exam",null,"sprint")}
// Final-week exam (specs/028-final-week-exam): 65 questions from review, weak points, unseen and the rest, by domain.
function startFinal(){if(loadExam()){startExam();return}if(!composeFinal)return;
  const l=composeFinal({bank:B,qs:qState(),wrong:wrongIds(),topics:LS.get("saa_topic",{}),mix:MIX});
  build(l.map(x=>x.id),"exam",null,"final",Object.fromEntries(l.map(x=>[x.id,x.src])))}
// Practice on the filters of the "Pratica mirata" card; all=true takes every matching question instead of pN.
function startPrac(all){const v=k=>$(k).value,d=+v("pDom"),t=v("pTop"),k=v("pKind"),g=v("pTask"),u=$("pQual")?.value||"",n=all?999:+v("pN");
  const pool=B.filter(q=>(!d||q.domain===d)&&(!t||q.topic===t)&&(!k||(k==="long"?isLong(q):q.kind===k))&&(!g||q.task===g)&&(!u||q.qual===u)).map(q=>q.id);
  pracMsg(pool.length?"":"Nessuna domanda con questi filtri: togline uno.");if(pool.length)build(shuf(fresh(pool).slice(0,n)),"prac")}
function pracMsg(t){const m=$("pMsg");if(m){m.textContent=t;m.classList.toggle("hide",!t)}}
// Sets some practice filters, resets the others and starts the practice (shortcuts from home, atlas and plan).
const PF={pDom:"0",pTop:"",pKind:"",pTask:"",pQual:""};
function pracWith(o,all=true){for(const k in PF)if($(k))$(k).value=o[k]??PF[k];startPrac(all)}
for(const k in PF)$(k)?.addEventListener("change",()=>pracMsg(""));
// Practice on one exam guide task statement (spec 026): the other filters are cleared, the domain follows the task.
function startTask(id){if(locked()||!GT[id])return;pracWith({pDom:id[0],pTask:id})}
// Domain check (specs/032-domain-path): VER_N questions of one domain, 2 minutes each, least seen first.
function startVer(d){if(loadExam()){startExam();return}const pool=B.filter(q=>q.domain===d).map(q=>q.id);if(pool.length)build(shuf(fresh(pool).slice(0,VER_N)),"exam",null,"dom")}
// Questions not yet reviewed today come first; d limits the review to one domain (domain path).
// Groups of WRONG_N, so a session has an end; skip = questions of the group just finished, which go last.
const WRONG_N=20,wrongOf=d=>wrongIds().filter(id=>!d||BY_ID[id].domain===d);
function startWrong(d,skip=[]){const w=wrongOf(d),qs=qState(),today=ymd(),k=id=>(qs[id]?.d===today)+(skip.includes(id));
  if(w.length){build(shuf(w).sort((a,b)=>k(a)-k(b)).slice(0,WRONG_N),"wrong");S.wd=d||0}}
function clock(){const r=Math.max(0,S.end-Date.now()),m=Math.floor(r/60000),s=Math.floor(r%60000/1000);$("timer").textContent=`${m}:${String(s).padStart(2,"0")}`;$("timer").classList.toggle("warn",r<Math.min(600000,S.dur/4));if(r<=0)finish()}
const isRight=it=>{const a=Q(it).answers;return it.sel.length===a.length&&a.every(x=>it.sel.includes(x))};
function optsHTML(it,reveal){
  const q=Q(it),multi=q.answers.length>1;
  return it.o.map((k,p)=>{let c="opt"+(multi?" multi":"");
    if(reveal){if(q.answers.includes(k))c+=" ok";else if(it.sel.includes(k))c+=" no"}else if(it.sel.includes(k))c+=" sel";
    return `<button class="${c}" data-k="${k}" role="${multi?"checkbox":"radio"}" aria-checked="${it.sel.includes(k)}"><span class="k">${L[p]}</span><span>${esc(q.options[k])}</span></button>`}).join("");
}
// Readable label for a refs URL: "lambda › configuration-memory", "aws.amazon.com › lambda/pricing".
const srcLabel=u=>{try{const x=new URL(u),p=x.pathname.split("/").filter(Boolean);
  if(x.hostname==="docs.aws.amazon.com"&&p.length>1)return `${p[0]} › ${p[p.length-1].replace(/\.html$/,"")}`;
  return p.length?`${x.hostname} › ${p.join("/")}`:x.hostname}catch(e){return u}};
// Content adapted from the MIT repository (docs/specs/025-mit-repo-import.md) shows its provenance.
const originHTML=x=>x&&x.origin==="mit-saa-c03"?`<div class="src origin"><span>Adattata da:</span><a href="credits.txt" target="_blank" rel="noopener">repository open SAA-C03 (MIT) ↗</a></div>`:"";
const srcHTML=q=>{const r=q.refs||[];if(!r.length)return"";
  return `<div class="src"><span>${r.length>1?"Fonti":"Fonte"}:</span>${r.map(u=>`<a href="${esc(u)}" target="_blank" rel="noopener">${esc(srcLabel(u))} ↗</a>`).join("")}</div>`+originHTML(q)};
// With a mini-lesson (docs/specs/023-feynman-lessons.md) it replaces the English explanation; without one, nothing changes.
// Classification line (spec 027, contracts/ui.md §1): domain, pillar from the domain (research R4), task, pattern chips.
const PIL=["","Sicurezza","Resilienza","Prestazioni","Costi"];
function clsHTML(q){const t=GT[q.task],tt=DN[q.domain]+(t?" · "+q.task+" "+t.title:"");
  const chips=(q.pat||[]).filter(p=>LN.patterns[p]).map(p=>{const r=LN.patterns[p].req,s=r.length>60?r.slice(0,57).trimEnd()+"…":r;
    return `<button class="chip" data-sh="pat:${esc(p)}">Pattern: ${esc(s)}</button>`}).join("");
  return `<div class="cls"><span title="${esc(tt)}">Dominio ${q.domain} · ${PIL[q.domain]||""}${q.task?" · Task "+esc(q.task):""}</span>${chips?`<div class="row">${chips}</div>`:""}</div>`}
function expHTML(it){const q=Q(it),ok=isRight(it),head=`<b style="color:var(${ok?"--ok":"--bad"})">${ok?"Corretta":it.sel.length?"Sbagliata":"Senza risposta"} · risposta: ${q.answers.map(k=>L[it.o.indexOf(k)]).join(", ")}</b>`;
  return LN.questions[q.id]?head+clsHTML(q)+lessonHTML(q,it,T,L)+noteSec(q.id)+studyBtn(q,it)+srcHTML(q)+reportLink(q):head+clsHTML(q)+esc(q.explanation)+noteSec(q.id)+studyBtn(q,it)+srcHTML(q)+refHTML(q.topic)+reportLink(q)}
// Under the explanation: the question enters the map only after the user's yes (spec 040).
const pathHTML=(id,v)=>`<p class="note mpath">${esc(T[topOf(id,v)]?.n||"")} › <b>${esc(branchOf(id,v))}</b></p>`;
const phraseHTML=(id,v)=>{const p=phraseOf(id,v);return p?`<p class="mph">✎ ${esc(p)}</p>`:""};
const askMapHTML=(id,t="")=>{const v=notes()[id];return `<h3>Vuoi inserirlo nella tua mappa?</h3>${pathHTML(id,v)}<pre class="tree">${esc(cueOf(id,v))}</pre>
  <textarea class="inp nta" rows="2" maxlength="${NMAX}" aria-label="La tua frase per ricordarlo" placeholder="La tua frase per ricordarlo (facoltativa)">${esc(t||v?.t||"")}</textarea>
  <div class="row"><button class="btn" data-na="no">No</button><button class="btn pri" data-na="yes">Sì, inserisci</button></div>`};
const noteIn=id=>{const v=notes()[id];return v?.s?`<h3>Nella tua mappa ✓</h3>${pathHTML(id,v)}<pre class="tree">${esc(cueOf(id,v))}</pre>${phraseHTML(id,v)}<div class="row"><button class="btn lnk" data-na="edit">Modifica</button><button class="btn lnk" data-na="del">Togli dalla mappa</button></div>`
  :v?askMapHTML(id):`<button class="btn lnk" data-na="add">+ Aggiungi alla mia mappa</button>`};
const noteSec=id=>`<section class="ln-my" data-ns="${id}">${noteIn(id)}</section>`;
function setNote(id,v){const n=notes();if(v)n[id]=v;else delete n[id];LS.set("saa_note",n);
  if(view==="gl"&&G.t==="m")renderGl();else for(const x of document.querySelectorAll(`#exam [data-ns="${id}"],#res [data-ns="${id}"]`))x.innerHTML=noteIn(id);
  mapBtn()}
// "Avanti" after a mistake or a doubt asks once, if the user has not answered under the explanation.
function askMap(){const it=S.items[S.cur];if(S.mode==="exam"||!it.done||notes()[it.id]?.s!==0||(S.asked||=new Set()).has(it.id))return false;
  S.asked.add(it.id);const t=document.querySelector(`#exp [data-ns="${it.id}"] textarea`)?.value||"";
  openSheet("La mia mappa",`<section class="ln-my" data-ns="${it.id}" data-go="1">${askMapHTML(it.id,t)}</section>`,$("next"));return true}
// Form for a new entry (id "") or to change sentence and branch of an existing one; the topic only for entries by hand.
function mapForm(id,o,opener){const own=!BY_ID[id],names=[...new Set(Object.keys(LN.glossary).map(gName))].sort();
  openSheet(id?"Modifica la voce":"Aggiungi alla mia mappa",`<form id="mf" data-id="${esc(id)}">${own?`<label for="mfP">Argomento</label><select id="mfP">${Object.entries(T).map(([k,x])=>`<option value="${k}"${k===o.p?" selected":""}>${esc(x.n)}</option>`).join("")}</select>`:`<pre class="tree">${esc(cueOf(id,o))}</pre>`}
    <label for="mfB">Ramo</label><input class="inp" id="mfB" list="mfL" maxlength="${BMAX}" autocomplete="off" value="${esc(o.b||"")}"><datalist id="mfL">${names.map(x=>`<option value="${esc(x)}">`).join("")}</datalist>
    <label for="mfT">${own?"Concetto da ricordare (la prima riga è il titolo)":"La tua frase per ricordarlo"}</label><textarea class="inp nta" id="mfT" rows="5" maxlength="${NMAX}">${esc(o.t||"")}</textarea>
    <p class="pmsg bad" id="mfM" role="status"></p><div class="row"><button class="btn" type="button" id="mfX">Annulla</button><button class="btn pri" type="submit">Salva</button></div></form>`,opener);
  $("mfX").onclick=closeSheet;
  $("mf").onsubmit=e=>{e.preventDefault();const t=$("mfT").value.trim(),b=$("mfB").value.trim();
    if(own&&!t){$("mfM").textContent="Scrivi il concetto da ricordare.";$("mfT").focus();return}
    const k=id||"u-"+Date.now().toString(36),v={t,d:notes()[id]?.d||ymd(),s:1,...(o.i?{i:1}:{})};
    if(b&&b!==branchOf(id,null))v.b=b;if(own)v.p=$("mfP").value;
    if(id&&!notes()[id])dropImp(id);setNote(k,v);closeSheet()}}
document.addEventListener("click",e=>{if(locked())return;
  const m=e.target.closest("[data-madd]");
  if(m){const[k,x]=m.dataset.madd.split(":"),g=k==="gl"&&LN.glossary[x],c=k==="cmp"&&LN.compare[x];
    mapForm("",g?{p:g.topics?.[0],b:gName(x),t:""}:c?{p:c.topics?.[0],b:"Confronti",t:[plainT(c.t),...c.rows.map(r=>plainT(r[0])+" → "+plainT(r[1]))].join("\n").slice(0,NMAX)}:{},sheetOpen()?shOpener:m);return}
  const b=e.target.closest("[data-na]"),sec=b?.closest("[data-ns]");if(!sec)return;
  const id=sec.dataset.ns,a=b.dataset.na,v=notes()[id];if(!BY_ID[id]&&!v)return;
  if(a==="del"&&v?.i)refuse([id]);
  if(a==="add"){sec.innerHTML=askMapHTML(id);sec.querySelector("textarea").focus({preventScroll:true})}
  else if(a==="edit")mapForm(id,{...v,b:branchOf(id,v)},b);
  else if(a==="yes"||a==="no"||a==="del"){const go=sec.dataset.go,t=(sec.querySelector("textarea")?.value??v?.t??"").trim();
    if(go)closeSheet();
    setNote(id,a==="yes"?{...v,t,d:v?.d||ymd(),s:1}:null);
    if(go&&view==="exam")$("next").click()}});
// Mistakes still to be decided, offered after an exam, a sprint or a practice.
function mapBtn(){const b=$("goMap");if(!b)return;const w=pendIds().length;b.classList.toggle("hide",!w||!hasGlossary());b.textContent=`Scegli cosa mettere nella mappa · ${w}`}
/* ---------- "Segnala domanda" (spec 030): a prefilled GitHub issue, only public data of the question ---------- */
const ISSUES="https://github.com/IvanTiz/-saa-simulator/issues/new";
function reportURL(q){const short=q.question.length>160?q.question.slice(0,157)+"…":q.question;
  const body=`Domanda: ${q.id} · dominio ${q.domain} · argomento ${q.topic} · task ${q.task||"-"}\n> ${short}\n\nRisposta giusta nella banca:\n${q.answers.map(k=>"- "+q.options[k]).join("\n")}\n\nCosa non va (fatto sbagliato, opzione ambigua, link rotto, refuso…):\n\n\nFonte AWS, se ce l'hai:\n`;
  return `${ISSUES}?labels=bug&title=${encodeURIComponent(`[${q.id}] Segnalazione domanda`)}&body=${encodeURIComponent(body)}`}
const reportLink=q=>`<a class="btn lnk stbtn rpt" data-report="${esc(q.id)}" href="${esc(reportURL(q))}" target="_blank" rel="noopener">⚑ Segnala un errore in questa domanda</a>`;
/* ---------- study explanation (spec 027, contracts/ui.md §2-3) ---------- */
// study/index.json says which questions have one; the explanation itself is loaded only when opened.
let SIDX=new Set();const STUDY={};
const studyBtn=(q,it)=>SIDX.has(q.id)&&S?`<button class="btn lnk stbtn" data-study="${esc(q.id)}" data-ix="${S.items.indexOf(it)}">📖 Spiegazione di studio</button>`:"";
function openStudy(id,it,opener){if(locked())return;const q=BY_ID[id];if(!q)return;const title="Spiegazione · "+id;
  openSheet(title,'<p class="note">Caricamento…</p>',opener);
  const show=html=>{if(sheetOpen()&&$("shT").textContent===title)$("shB").innerHTML=html};
  const data=STUDY[id]?Promise.resolve(STUDY[id]):fetch("study/"+id+".json").then(r=>{if(!r.ok)throw new Error("http "+r.status);return r.json()});
  Promise.all([import("./study.js"),data]).then(([m,x])=>{STUDY[id]=x;
    const p0=(q.pat||[]).find(p=>LN.patterns[p]);
    show(m.studyHTML(q,it,x,L,{dn:DN[q.domain],task:GT[q.task]?.title,topic:T[q.topic]?.n,pat:p0,patReq:p0?LN.patterns[p0].req:""}))})
  .catch(e=>{const off=!navigator.onLine||e instanceof TypeError;
    show(`<p>${off?"Spiegazione non disponibile offline: aprila una volta con la rete.":"Spiegazione non disponibile."}</p><button class="btn" data-shx>Chiudi</button>`)})}
/* ---------- time per question (docs/specs/022-question-timing.md) ---------- */
// S.ti = index of the question being timed (null when none), S.t0 = start of the current stretch.
// A stretch is capped at STRETCH_MS so a phone left on the table does not count as thinking time.
const STRETCH_MS=10*60000;
function stamp(){if(!S||S.ti===null||!S.t0)return;const it=S.items[S.ti];if(it)it.ms=(it.ms||0)+Math.min(STRETCH_MS,Math.max(0,Date.now()-S.t0));S.t0=Date.now()}
// In practice only the time before "Verifica" counts, not reading the explanation.
function timeFrom(){stamp();const it=S.items[S.cur];S.ti=S.mode==="exam"||!it.done?S.cur:null;S.t0=Date.now()}
document.addEventListener("visibilitychange",()=>{if(!S||view!=="exam")return;if(document.hidden)stamp();else if(S.ti!==null)S.t0=Date.now()});
function render(){
  if(!S.inRev)timeFrom();
  const it=S.items[S.cur],q=Q(it),multi=q.answers.length>1,n=S.items.length;
  $("qpos").textContent=`${S.cur+1}/${n}`;$("qDom").textContent=`Dominio ${q.domain} · ${DS[q.domain]}`;$("qMulti").classList.toggle("hide",!multi);$("qMulti").textContent=chooseN(q);
  const rev=S.mode!=="exam"&&it.done;
  // Domain and topic are hints: never in the exam, in practice only after "Verifica" (spec 039).
  $("qDom").classList.toggle("hide",!rev);$("qTop").textContent=rev?(T[q.topic]?.n||""):"";$("qTop").classList.toggle("hide",!rev);
  $("qText").innerHTML=askHTML(q.question);
  $("qKind").textContent=kindTag(q);$("qKind").classList.toggle("hide",!rev||!kindTag(q));  // never during an exam or sprint
  $("opts").innerHTML=optsHTML(it,rev);
  const e=$("exp");if(rev){e.innerHTML=expHTML(it);e.classList.remove("hide")}else e.classList.add("hide");
  $("check").disabled=it.done||it.sel.length!==q.answers.length;setTimeout(paint,0);
  const last=S.cur===n-1,ex=S.mode==="exam";
  $("prev").disabled=S.cur===0;
  const other=S.items.some((x,i)=>!x.done&&i!==S.cur);
  $("next").textContent=ex?(last?"Revisione →":"Avanti →"):!last?(it.done?"Avanti →":"Salta →"):other?"Domande saltate →":"Termina";
  $("next").disabled=!ex&&last&&!it.done&&!other;mainBtn();
  $("toRev").classList.toggle("hide",!(ex&&S.seenRev));
  // In practice the flag means "not sure": a right answer given with a doubt goes to the review list.
  $("flag").classList.toggle("on",it.f);$("flag").textContent=ex?(it.f?"Segnata ✓":"Segna da rivedere"):(it.f?"Non sicuro ✓":"Non sono sicuro");
  $("flag").disabled=!ex&&it.done;$("flag").classList.toggle("hide",!ex&&it.done&&!it.f);
  $("grid").innerHTML=S.items.map((x,i)=>{let c=[];if(x.sel.length)c.push("a");if(x.f)c.push("f");if(i===S.cur)c.push("cur");if(S.mode!=="exam"&&x.done)c.push(isRight(x)?"r":"w");return `<button class="${c.join(" ")}" data-i="${i}" aria-label="Domanda ${i+1}">${i+1}</button>`}).join("");
  $("tbGl").classList.toggle("hide",S.mode==="exam"||!hasGlossary());
  $("conf").classList.add("hide");saveExam();savePrac();
}
// One main button in practice (spec 039): Salta (nothing chosen) → Verifica → Avanti or Termina.
function mainBtn(){const it=S.items[S.cur],ex=S.mode==="exam",ck=!ex&&!it.done&&(it.sel.length>0||$("next").disabled);
  $("check").classList.toggle("hide",!ck);$("next").classList.toggle("hide",ck);$("next").classList.toggle("pri",ex||it.done)}
function pick(k){
  const it=S.items[S.cur];if(it.done)return;const need=Q(it).answers.length;
  if(need===1)it.sel=[k];else{if(it.sel.includes(k))it.sel=it.sel.filter(x=>x!==k);else if(it.sel.length<need)it.sel=it.sel.concat(k);else it.sel=it.sel.slice(1).concat(k)}
  paint();saveExam();savePrac();
}
function paint(){
  const it=S.items[S.cur],need=Q(it).answers.length;
  if(!it.done)for(const b of $("opts").querySelectorAll(".opt")){const on=it.sel.includes(+b.dataset.k);b.classList.toggle("sel",on);b.setAttribute("aria-checked",on)}
  const ls=it.sel.map(k=>L[it.o.indexOf(k)]).sort().join(", ");
  $("pickInfo").textContent=it.done?"":need>1?(it.sel.length?`Selezionate ${it.sel.length}/${need}: ${ls}`:`Scegli ${need} risposte`):(it.sel.length?`Risposta registrata: ${ls} ✓`:"Tocca una risposta");
  $("check").disabled=it.done||it.sel.length!==need;mainBtn();
  const g=$("grid").children[S.cur];if(g)g.classList.toggle("a",it.sel.length>0);
}
function check(){const it=S.items[S.cur];if(!it.sel.length)return;stamp();S.ti=null;it.done=true;track([it]);render();
  const e=$("exp");e.focus({preventScroll:true});e.scrollIntoView({block:"start"})}
// Review list (spaced): a wrong answer, or a right one given with a doubt (flag), puts the question in saa_wrong;
// it leaves the list after OUT right and sure answers on different days (docs/specs/018-study-tracking.md).
function track(items){const w=new Set(wrongIds()),st=LS.get("saa_topic",{}),qs=qState(),today=ymd(),nt=notes();
  for(const it of items){if(!it.sel.length&&S.mode!=="exam")continue;const ok=isRight(it),id=it.id;
    const e=qs[id]||{n:0,c:0,f:0,r:0,d:""};// legacy entries of saa_wrong (before spec 018) have no state but were already seen
    it.nw=e.n===0&&!w.has(id);if(!e.n)e.f=it.nw&&ok?1:0;e.n++;if(ok)e.c++;
    if(!ok||it.f)nt[id]={t:"",s:0,...nt[id],d:today};
    if(!ok){w.add(id);e.r=0;e.d=""}
    else if(it.f){if(!w.has(id)){w.add(id);e.r=OUT-1;e.d=today}}
    else if(w.has(id)&&e.d!==today){e.r++;e.d=today;if(e.r>=OUT){w.delete(id);e.r=0;e.d=""}}
    qs[id]=e;const t=Q(it).topic;st[t]=st[t]||{c:0,n:0};st[t].n++;if(ok)st[t].c++}
  LS.set("saa_wrong",[...w]);LS.set("saa_topic",st);LS.set("saa_q",qs);LS.set("saa_note",nt)}
function askFinish(){
  if(S.mode==="exam"){showRev();return}
  const un=S.items.filter(x=>!x.sel.length).length,fl=S.items.filter(x=>x.f).length;const c=$("conf");
  c.innerHTML=`${un?`<b>${un}</b> domande senza risposta. `:""}${fl?`<b>${fl}</b> segnate da rivedere. `:""}Confermi? <div class="row" style="margin-top:10px"><button class="btn" id="cNo">Continua</button><button class="btn pri" id="cYes">Sì, consegna</button></div>`;
  c.classList.remove("hide");$("cNo").onclick=()=>c.classList.add("hide");$("cYes").onclick=finish;
}
function finish(){
  stamp();S.ti=null;clearInterval(tick);const exam=S.mode==="exam";if(exam){track(S.items);clearExam()}else clearPrac();
  const used=exam?Math.min(S.dur,S.dur-Math.max(0,S.end-Date.now())):0;
  const items=exam?S.items:S.items.filter(x=>x.done);
  const n=items.length,c=items.filter(isRight).length,pct=n?c/n:0,sc=Math.round(100+900*pct);
  // A domain check passes at VER_PASS %, like its step in the path; everything else uses the exam pass mark.
  const ver=exam&&S.kind==="dom",pass=ver?Math.round(pct*100)>=VER_PASS:sc>=720;
  $("sc").textContent=n?sc:"–";$("vd").textContent=!n?"Nessuna risposta verificata":pass?(ver?"Verifica superata":"Superato (stima)"):`Non ancora (soglia ${ver?VER_PASS+"%":720})`;$("vd").className="verdict "+(pass?"pass":"fail");
  // Score on the questions seen for the first time: repeated ones are remembered, so this is the honest number.
  const nw=items.filter(x=>x.nw),nc=nw.filter(isRight).length;
  $("sd").textContent=`${c} corrette su ${n} · ${Math.round(pct*100)}%`+(nw.length&&nw.length<n?` · mai viste prima: ${nc}/${nw.length} (${Math.round(nc/nw.length*100)}%)`:"")+(exam?` · tempo usato ${mmss(used)}`:"");
  slowHTML(items);
  if($("srcs"))$("srcs").innerHTML=exam&&S.kind==="final"?srcsHTML(items):"";
  $("bars").innerHTML=[1,2,3,4].map(d=>{const its=items.filter(x=>Q(x).domain===d);if(!its.length)return"";const ok=its.filter(isRight).length,p=Math.round(ok/its.length*100);return `<div class="bar"><div class="l"><span>${d} · ${DN[d]}</span><span>${ok}/${its.length} · ${p}%</span></div><div class="t"><i class="${p<70?"lo":""}" style="width:${p}%"></i></div></div>`}).join("");
  const tm={};for(const it of items){const t=Q(it).topic;tm[t]=tm[t]||[0,0];tm[t][1]++;if(isRight(it))tm[t][0]++}
  const wk=Object.entries(tm).filter(([,v])=>v[0]<v[1]).sort((a,b)=>a[1][0]/a[1][1]-b[1][0]/b[1][1]).slice(0,6);
  $("tweak").innerHTML=wk.length?`<h3>Da ripassare in questo tentativo</h3><div class="row">${wk.map(([k,v])=>`<button class="btn ghost" data-top="${k}">${esc(T[k]?.n||k)} · ${v[0]}/${v[1]}</button>`).join("")}</div>`:"";
  if(n){const d=new Date(),t=`${String(d.getDate()).padStart(2,"0")}/${String(d.getMonth()+1).padStart(2,"0")} ${String(d.getHours()).padStart(2,"0")}:${String(d.getMinutes()).padStart(2,"0")}`;
  const h=LS.get("saa_hist",[]);const vd=exam&&S.kind==="dom"?Q(items[0]).domain:0;
  if(vd){const p=pathState();p.v[vd]=Math.round(pct*100);LS.set("saa_path",p)}
  h.unshift({t,m:S.mode==="exam"?(S.kind==="sprint"?"Sprint":S.kind==="final"?"Finale":vd?"Verifica "+vd:"Esame"):S.mode==="wrong"?"Ripasso":"Pratica",c,n,s:sc,u:[nc,nw.length]});LS.set("saa_hist",h.slice(0,30))}
  S.items=items;show("res");
  if($("moreW")){const ids=items.map(x=>x.id),qs=qState(),today=ymd(),m=S.mode==="wrong"?wrongOf(S.wd).filter(id=>qs[id]?.d!==today&&!ids.includes(id)).length:0,d=S.wd;
    $("moreW").classList.toggle("hide",!m);$("moreW").textContent=`Altri ${Math.min(m,WRONG_N)} errori`;$("moreW").onclick=()=>startWrong(d,ids)}
  mapBtn();review();
}
// Right answers by source of a final exam (specs/028-final-week-exam, contracts/ui.md §4).
function srcsHTML(items){if(!SRC)return"";
  const rows=Object.keys(SRC).map(k=>{const its=items.filter(x=>x.src===k);if(!its.length)return"";const ok=its.filter(isRight).length,p=Math.round(ok/its.length*100);
    return `<div class="bar"><div class="l"><span>${SRC[k]}</span><span>${ok}/${its.length} · ${p}%</span></div><div class="t"><i class="${p<70?"lo":""}" style="width:${p}%"></i></div></div>`}).join("");
  return `<h3>Da dove venivano le domande</h3>${items.every(x=>x.src==="u")?`<p class="note" style="margin:0 0 8px">Tutte mai viste: nessun progresso da cui partire.</p>`:""}<div class="weak">${rows}</div>`}
// Average time and the slowest questions of the attempt; the exam allows 2 minutes per question.
const PACE_MS=120000;
function slowHTML(items){const timed=items.filter(x=>x.ms>0),el=$("slow");if(!timed.length){el.innerHTML="";return}
  const avg=timed.reduce((a,x)=>a+x.ms,0)/timed.length,over=timed.filter(x=>x.ms>PACE_MS).length;
  const top=items.map((it,i)=>({it,i})).filter(({it})=>it.ms>0).sort((a,b)=>b.it.ms-a.it.ms).slice(0,5);
  el.innerHTML=`<h3>Tempo</h3><p class="note" style="margin:0 0 8px">Media: <b>${mmss(avg)}</b> a domanda (all'esame hai 2:00) · sopra i 2 minuti: ${over} su ${timed.length}.</p>`
    +`<div class="row">${top.map(({it,i})=>`<button class="btn ghost" data-slow="${i}">#${i+1} · ${mmss(it.ms)} ${isRight(it)?"✓":"✗"}</button>`).join("")}</div>`}
function review(){
  const f=$("filt").value;let list=S.items.map((it,i)=>({it,i})).filter(({it})=>f==="a"||f==="s"||(f==="w"&&!isRight(it))||(f==="f"&&it.f));
  if(f==="s")list=list.filter(({it})=>it.ms>0).sort((a,b)=>b.it.ms-a.it.ms).slice(0,10);
  $("rev").innerHTML=list.length?list.map(({it,i})=>{const q=Q(it),ok=isRight(it);return `<div class="item ${ok?"r":"w"}" id="rv-${i}"><div class="meta"><span class="tag">#${i+1} · ${DS[q.domain]}</span>${it.ms>0?`<span class="tag">⏱ ${mmss(it.ms)}</span>`:""}<span class="tag">${esc(T[q.topic]?.n||"")}</span>${q.answers.length>1?`<span class="tag multi">${chooseN(q)}</span>`:""}${kindTag(q)?`<span class="tag">${kindTag(q)}</span>`:""}</div><p class="qt">${esc(q.question)}</p><div class="opts">${optsHTML(it,true)}</div><div class="exp">${expHTML(it)}</div></div>`}).join(""):`<p class="note" style="margin:20px 0">Nessuna domanda in questo filtro.</p>`;
}
function atlas(){
  const cnt={};for(const q of B)cnt[q.topic]=(cnt[q.topic]||0)+1;
  const keys=Object.keys(T);
  const lc={};for(const id in LN.questions){const q=BY_ID[id];if(q)lc[q.topic]=(lc[q.topic]||0)+1}
  const cmps=cmpList(),anyL=Object.keys(LN.questions).length+Object.keys(LN.topics).length>0;
  $("jump").innerHTML=`<button data-j="tips">Tips &amp; tricks</button>`+`<button data-j="labs">Laboratori</button>`+(cmps.length?`<button data-j="cmp">Confronti</button>`:"")+keys.map(k=>`<button data-j="${k}">${esc(T[k].n)}</button>`).join("");
  const labs=Object.values(LABS),labSec=`<section class="tcard" id="t-labs"><h2>Laboratori</h2><div class="src">Calcoli e regole d'esame da provare con i tuoi numeri (spec 025)</div><div class="labl">${labs.map(l=>`<button class="btn lnk" data-lab="${l.id}">${esc(l.title)} <span class="note">· ${esc(T[l.topic]?.n||l.topic)}</span></button>`).join("")}</div></section>`;
  $("tcards").innerHTML=labSec+(cmps.length?`<section class="tcard" id="t-cmp"><h2>Confronti</h2><div class="src">Servizi che l'esame mette uno contro l'altro (spec 023)</div><div class="row">${cmps.map(c=>`<button class="btn lnk" data-sh="cmp:${c}">${esc(LN.compare[c].t)}</button>`).join("")}</div></section>`:"")
  +keys.map(k=>{const x=T[k],[la,lb]=topicLessonParts(k);return `<section class="tcard" id="t-${k}"><h2>${esc(x.n)}</h2><div class="src">Architecting on AWS course guide: ${esc(x.m)}</div>${anyL?`<p class="note lcov">Mini-lezioni: ${lc[k]||0} su ${cnt[k]||0} domande</p>`:""}${la}${diag(k)}${lb}<ul>${x.p.map(p=>`<li>${esc(p)}</li>`).join("")}</ul><div class="links">${x.l.map(([n,u])=>`<a href="${esc(u)}" target="_blank" rel="noopener">${esc(n)} ↗</a>`).join("")}</div><div class="row" style="margin-top:14px"><button class="btn pri" data-top="${k}">Pratica su questo argomento · ${cnt[k]||0} domande</button>${labs.filter(l=>l.topic===k).map(l=>`<button class="btn" data-lab="${l.id}">Laboratorio: ${esc(l.title)}</button>`).join("")}</div></section>`}).join("");
}
$("goExam").onclick=startExam;if($("goLong"))$("goLong").onclick=()=>startExam(null,true);$("goSprint").onclick=startSprint;if($("goFinal"))$("goFinal").onclick=startFinal;
$("slow").onclick=e=>{const b=e.target.closest("[data-slow]");if(!b)return;$("filt").value="a";review();const x=$("rv-"+b.dataset.slow);if(x)x.scrollIntoView({behavior:"smooth",block:"start"})};
$("goPrac").onclick=()=>startPrac(false);$("goWrong").onclick=()=>startWrong();
$("opts").onclick=e=>{const b=e.target.closest(".opt");if(b)pick(+b.dataset.k)};
$("prev").onclick=()=>{if(S.cur>0){S.cur--;render();window.scrollTo(0,0)}};
$("next").onclick=()=>{if(askMap())return;if(S.cur<S.items.length-1){S.cur++;render();window.scrollTo(0,0)}else if(S.mode==="exam")showRev();
  else{const i=S.items.findIndex(x=>!x.done);if(i<0)finish();else if(i!==S.cur){S.cur=i;render();window.scrollTo(0,0)}}};
$("toRev").onclick=showRev;$("rvBack").onclick=hideRev;$("rvSubmit").onclick=askSubmit;
$("rvF").onclick=e=>{const b=e.target.closest("[data-rf]");if(b){S.rf=b.dataset.rf;renderRev()}};
$("rvList").onclick=e=>{const b=e.target.closest("[data-ri]");if(b){S.cur=+b.dataset.ri;hideRev()}};
$("flag").onclick=()=>{const it=S.items[S.cur];it.f=!it.f;render()};
$("check").onclick=check;
$("grid").onclick=e=>{const b=e.target.closest("button");if(b){S.cur=+b.dataset.i;render();window.scrollTo(0,0)}};
$("expBtn").onclick=exportProg;$("impBtn").onclick=()=>$("impFile").click();$("impFile").onchange=e=>importProg(e.target.files[0]);
$("finish").onclick=askFinish;
$("quit").onclick=()=>{if(S.mode!=="exam"){home();return}const c=$("conf");
  c.innerHTML=`Vuoi abbandonare l'esame? Le risposte andranno perse e l'esame non comparirà nello storico.<div class="row" style="margin-top:10px"><button class="btn" id="qNo">Continua l'esame</button><button class="btn pri" id="qYes">Abbandona</button></div>`;
  c.classList.remove("hide");$("qNo").onclick=()=>c.classList.add("hide");$("qYes").onclick=()=>{clearExam();home()}};$("home2").onclick=home;$("filt").onchange=review;
$("tabs").onclick=e=>{const b=e.target.closest("button");if(!b)return;if(b.dataset.v==="home")home();else if(b.dataset.v==="gl")openGl();else show("atlas")};
document.addEventListener("click",e=>{const dk=e.target.closest("[data-kind]");if(dk){pracWith({pKind:dk.dataset.kind});return}const dq=e.target.closest("[data-qual]");if(dq){pracWith({pQual:dq.dataset.qual});return}const lb=e.target.closest("[data-lab]");if(lb){openLab(lb.dataset.lab,lb);return}const t=e.target.closest("[data-top]");if(t){if(locked())return;if(sheetOpen())closeSheet();pracWith({pTop:t.dataset.top})}const tk=e.target.closest("[data-task]");if(tk){startTask(tk.dataset.task);return}const j=e.target.closest("[data-j]");if(j)$("t-"+j.dataset.j).scrollIntoView({behavior:"smooth",block:"start"})});
document.addEventListener("keydown",e=>{if(sheetOpen()){if(e.key==="Escape")closeSheet();return}if(view!=="exam"||!S||S.inRev||["SELECT","SUMMARY","A","INPUT","TEXTAREA"].includes(e.target.tagName))return;
  if(e.key==="ArrowRight")$("next").click();else if(e.key==="ArrowLeft")$("prev").click();
  else{const p="abcde".indexOf(e.key.toLowerCase());const it=S.items[S.cur];if(p>=0&&p<it.o.length)pick(it.o[p])}});
// learn.json is optional and never delays the start (docs/specs/023-feynman-lessons.md, research R5).
const learnReq=fetch("learn.json").then(r=>r.ok?r.json():null).catch(()=>null);
const studyReq=fetch("study/index.json").then(r=>r.ok?r.json():null).catch(()=>null);
const schReq=fetch("study/schema.json").then(r=>r.ok?r.json():null).catch(()=>null);
// guide.json is optional: without it the task filter and the task statistics stay hidden (spec 026).
let GT={};
const guideReq=fetch("guide.json").then(r=>r.ok?r.json():null).catch(()=>null);
function guideSetup(g){
  GT=g&&Array.isArray(g.tasks)?Object.fromEntries(g.tasks.filter(t=>isObj(t)&&typeof t.id==="string"&&typeof t.title==="string").map(t=>[t.id,t])):{};
  const ids=Object.keys(GT).filter(id=>B.some(q=>q.task===id));
  $("pTask").classList.toggle("hide",!ids.length);
  $("pTask").innerHTML='<option value="">Tutti i task</option>'+[1,2,3,4].map(d=>{const l=ids.filter(id=>GT[id].domain===d);
    return l.length?`<optgroup label="Dominio ${d}">${l.map(id=>`<option value="${id}">${id} · ${esc(GT[id].title)}</option>`).join("")}</optgroup>`:""}).join("");
  $("pTask").onchange=()=>{const v=$("pTask").value;if(v)$("pDom").value=v[0]};
  $("pDom").addEventListener("change",()=>{const v=$("pTask").value;if(v&&v[0]!==$("pDom").value)$("pTask").value=""});
}
Promise.all([fetch("bank.json").then(r=>r.json()),fetch("topics.json").then(r=>r.json()),guideReq,finalReq,schemaReq]).then(([b,t,g])=>{
  B=b;T=t;BY_ID=Object.fromEntries(B.map(q=>[q.id,q]));migrateLS();if(LS.get("saa_note",null)===null)LS.set("saa_note",seedNotes(wrongIds()));try{localStorage.removeItem("saa_cards")}catch{}  /* flashcards removed */
  $("pTop").innerHTML+=Object.entries(T).map(([k,v])=>`<option value="${k}">${esc(v.n)}</option>`).join("");
  $("pKind").innerHTML+=Object.entries(KINDS).filter(([k])=>B.some(q=>q.kind===k)).map(([k,v])=>`<option value="${k}">${v}</option>`).join("");
  if($("pQual"))$("pQual").innerHTML+=Object.entries(QUALS).filter(([k])=>B.some(q=>q.qual===k)).map(([k,v])=>`<option value="${k}">${v}</option>`).join("");guideSetup(g);
  $("goExam").disabled=false;if($("goLong"))$("goLong").disabled=false;$("goSprint").disabled=false;if($("goFinal"))$("goFinal").disabled=!composeFinal;$("goPrac").disabled=false;$("impBtn").disabled=false;atlas();home();
  learnReq.then(x=>{if(!setLearn(x))return;atlas();glSetup();if(view==="home"){ready();schBtn()}  /* the day plan offers the glossary once learn.json is loaded */
    if(view==="exam"&&S&&S.mode!=="exam"&&!S.inRev)render();else if(view==="res")review()});
  studyReq.then(x=>{if(!x||!Array.isArray(x.ids))return;SIDX=new Set(x.ids.filter(id=>typeof id==="string"));
    if(view==="exam"&&S&&S.mode!=="exam"&&!S.inRev)render();else if(view==="res")review()});
  schReq.then(x=>{if(!x||!isObj(x.q))return;SCH=x.q;if([...document.querySelectorAll(".nta")].some(t=>t.value))return;
    if(view==="gl")renderGl();else if(view==="exam"&&S&&S.mode!=="exam"&&!S.inRev)render();else if(view==="res")review()});
}).catch(()=>{$("sub").textContent="· errore nel caricamento della banca domande"});
/* ---------- links sheet and glossary (docs/specs/023-feynman-lessons.md) ---------- */
// The sheet shows a topic, a comparison or a glossary card over the current screen, so the session never changes.
let shOpener=null;
const sheetOpen=()=>!$("sheet").classList.contains("hide");
function openSheet(title,html,opener){if(!sheetOpen())shOpener=opener||document.activeElement;
  $("shT").textContent=title;$("shB").innerHTML=html;$("sheet").classList.remove("hide");$("shB").scrollTop=0;$("shX").focus({preventScroll:true})}
function closeSheet(){$("sheet").classList.add("hide");$("shB").innerHTML="";const o=shOpener;shOpener=null;if(o&&document.contains(o))o.focus({preventScroll:true})}
// Before an exam or sprint is handed in there are no lessons, no glossary and no links (contracts/ui.md §4).
const locked=()=>view==="exam"&&S&&S.mode==="exam";
const maddHTML=k=>`<div class="row madd"><button class="btn lnk" data-madd="${esc(k)}">+ Aggiungi alla mia mappa</button></div>`;
function sheetFor(sh,opener){if(locked())return;const i=sh.indexOf(":"),kind=sh.slice(0,i),k=sh.slice(i+1);
  if(kind==="top"&&T[k])openSheet(T[k].n,topicSheetHTML(k,T),opener);
  else if(kind==="cmp"&&LN.compare[k])openSheet(LN.compare[k].t,cmpHTML(k)+maddHTML("cmp:"+k),opener);
  else if(kind==="gl"&&LN.glossary[k])openSheet(LN.glossary[k].name,glSheetHTML(k)+maddHTML("gl:"+k),opener);
  else if(kind==="pat"&&LN.patterns[k])openSheet("Pattern d'esame",patListHTML([k],true),opener);}
$("shX").onclick=closeSheet;
$("sheet").onclick=e=>{if(e.target.id==="sheet"){closeSheet();return}};
document.addEventListener("click",e=>{const b=e.target.closest("[data-sh]");if(b){e.preventDefault();sheetFor(b.dataset.sh,sheetOpen()?shOpener:b)}});
document.addEventListener("click",e=>{const b=e.target.closest("[data-study]");if(b&&S){e.preventDefault();openStudy(b.dataset.study,S.items[+b.dataset.ix]||null,b)}
  else if(e.target.closest("[data-shx]"))closeSheet()});
// Glossary view: always available except during an exam or sprint in progress; from a question it returns to it unchanged.
const G={t:"c",mine:false,mem:false,q:"",cat:"",top:"",prev:"home",y:0};
function glSetup(){const on=hasGlossary();$("tabGl").classList.toggle("hide",!on);if(!on)return;
  const cs=new Set(Object.values(LN.glossary).map(g=>g.cat)),ts=new Set(Object.values(LN.glossary).flatMap(g=>g.topics||[]));
  $("glCat").innerHTML=`<option value="">Tutte le categorie</option>`+CATS.filter(c=>cs.has(c)).map(c=>`<option value="${c}">${CATL[c]}</option>`).join("");
  $("glTop").innerHTML=`<option value="">Tutti gli argomenti</option>`+Object.entries(T).filter(([k])=>ts.has(k)).map(([k,v])=>`<option value="${k}">${esc(v.n)}</option>`).join("");
  if(S&&view==="exam")$("tbGl").classList.toggle("hide",S.mode==="exam")}
function openGl(){if(locked()||!hasGlossary())return;
  if(view!=="gl"){G.prev=view;G.y=window.scrollY;if(view==="exam"&&S){stamp();S.ti=null}}
  show("gl");$("glBack").classList.toggle("hide",!["exam","res"].includes(G.prev));$("glRet").textContent=G.prev==="res"?"← Torna al risultato":"← Torna alla domanda";renderGl()}
function glReturn(){if(G.prev==="exam"&&S){show("exam");render();window.scrollTo(0,G.y)}else if(G.prev==="res"&&S){show("res");mapBtn();window.scrollTo(0,G.y)}else home()}
// Questions answered wrong, or still to review, that cite each glossary card; "Dai miei errori" keeps only those, most cited first.
const errIds=()=>{const w=new Set(wrongIds()),q=qState();return B.map(x=>x.id).filter(id=>w.has(id)||q[id]&&q[id].n>q[id].c)};
function glCards(){const cnt={};for(const id of errIds())for(const k of LN.questions[id]?.gl||[])cnt[k]=(cnt[k]||0)+1;
  const l=glFilter(G);return {cnt,list:G.mine?l.filter(x=>cnt[x.k]).sort((a,b)=>cnt[b.k]-cnt[a.k]):l}}
const glPats=()=>{const l=patFilter(G);if(!G.mine)return l;const s=new Set(errIds().flatMap(id=>BY_ID[id].pat||[]));return l.filter(k=>s.has(k))};
/* ---------- "Importa i miei appunti" (docs/specs/041-import-notes.md) ---------- */
// G.imp = blocks of the user's file still to be decided (only in memory); saa_impno = ids refused on this device.
const refused=()=>{const r=LS.get("saa_impno",[]);return Array.isArray(r)?r.filter(x=>typeof x==="string"):[]};
const refuse=ids=>LS.set("saa_impno",[...new Set([...refused(),...ids])].slice(-2000));
const dropImp=id=>{G.imp=(G.imp||[]).filter(x=>x.id!==id)};
const ACR={ALB:"elb",NLB:"elb",CLB:"elb",GWLB:"elb","Load Balancer":"elb",ASG:"ec2-auto-scaling","Auto Scaling":"ec2-auto-scaling",Spot:"ec2","Placement Group":"ec2","Session Manager":"systems-manager","NAT gateway":"vpc",NACL:"vpc","Security group":"vpc","Internet gateway":"vpc","Transit gateway":"transit-gateway",TGW:"transit-gateway",SCP:"organizations",SSE:"kms",DAX:"dynamodb",Firehose:"data-firehose"};
const PILRE=/Well-Architected|Operational Excellence|Performance Efficiency|Cost Optimization|Sustainability|\bReliability\b|^Security\b|Shared Responsibility/m;
// Topic and branch proposed for each block: the service named most, first of all in title and heading.
function guessNotes(bl){const rx=s=>new RegExp("(?<![\\p{L}\\d])"+s.replace(/[.*+?^${}()|[\]\\]/g,"\\$&")+"(?![\\p{L}\\d])","giu");
  const names=Object.entries(LN.glossary).flatMap(([k,g])=>[...new Set([gName(k),g.short].filter(Boolean))].map(x=>[k,rx(x)])).concat(Object.entries(ACR).filter(([,k])=>LN.glossary[k]).map(([x,k])=>[k,rx(x)]));
  let last="wa";
  return bl.map(x=>{const[ti,...r]=x.t.split("\n"),body=r.join("\n"),sc={};
    for(const[k,re]of names){const n=(ti.match(re)?6:0)+(x.head.match(re)?4:0)+Math.min(3,(body.match(re)||[]).length);if(n)sc[k]=(sc[k]||0)+n}
    const k=Object.keys(sc).sort((a,b)=>sc[b]-sc[a])[0],pil=T.wa&&PILRE.test(ti+"\n"+x.head)||!(k&&sc[k]>3)&&T.wa&&PILRE.test(x.t);
    const p=pil?"wa":T[LN.glossary[k]?.topics?.[0]]?LN.glossary[k].topics[0]:last;last=p;
    return {id:x.id,t:x.t.slice(0,NMAX),p,b:pil?"Well-Architected":k?gName(k):x.head.slice(0,BMAX)||"Altri concetti"}})}
async function importNotes(file){const say=(t,k)=>{const m=$("impMsg");if(m){m.textContent=t;m.className="pmsg "+k}};
  try{if(file.size>PMAX)throw new Error("il file è più grande di 1 MB");
    const all=SM.splitNotes(SM.readUtf8(await file.arrayBuffer())),n=notes(),no=new Set(refused()),nw=all.filter(x=>!n[x.id]),l=nw.filter(x=>!no.has(x.id));
    G.imp=guessNotes(l);G.impAll=nw.length>l.length?nw:null;G.mem=false;renderGl();
    const s=nw.length-l.length;say(l.length?`${l.length} ${l.length===1?"blocco":"blocchi"} da decidere. Il file è stato solo letto.`:`Nessun blocco nuovo in ${file.name}${s?`: ${s} li avevi già scartati`:""}.`,l.length?"ok":"");
  }catch(e){say(`Importazione non riuscita: ${e?.message||"errore sconosciuto"}.`,"bad")}}
const IMP_N=10;  // blocks shown at a time
function impHTML(){const l=G.imp||[],back=G.impAll?`<button class="btn lnk" id="impBack">Riproponi i blocchi scartati</button>`:"";
  return (l.length?`<section class="glc mimp"><h3>Dai tuoi appunti · ${l.length} da decidere</h3><p class="note">Controlla argomento e ramo: sono una proposta. Entra nella mappa solo quello a cui dici Sì.</p>
    <div class="row"><button class="btn" data-iall="0">Scarta tutti</button><button class="btn" data-iall="1">Inserisci tutti</button></div>
    ${l.slice(0,IMP_N).map(x=>{const[ti,...r]=x.t.split("\n");return `<section class="mask" data-imp="${x.id}"><p class="note mpath">${esc(T[x.p]?.n||"")} › <b>${esc(x.b)}</b></p><p><b>${esc(ti)}</b></p>${r.length?`<pre class="tree">${esc(r.join("\n"))}</pre>`:""}<div class="row"><button class="btn" data-ia="no">No</button><button class="btn" data-ia="edit">Modifica</button><button class="btn pri" data-ia="yes">Sì, inserisci</button></div></section>`}).join("")}
    ${l.length>IMP_N?`<p class="note">Altri ${l.length-IMP_N} dopo questi.</p>`:""}</section>`:"")+`<p class="pmsg" id="impMsg" role="status"></p>`+back}
const impNote=x=>({t:x.t,d:ymd(),s:1,b:x.b,p:x.p,i:1});
$("glList").addEventListener("change",e=>{if(e.target.id==="impNotes"&&e.target.files[0])importNotes(e.target.files[0])});
$("glList").addEventListener("click",e=>{const b=e.target.closest("[data-ia],[data-iall],#impBack,#mImp");if(!b)return;
  if(b.id==="mImp"){$("impNotes").value="";$("impNotes").click();return}
  if(b.id==="impBack"){const l=G.impAll.filter(x=>!notes()[x.id]&&!(G.imp||[]).some(y=>y.id===x.id)),k=new Set(l.map(x=>x.id));LS.set("saa_impno",refused().filter(x=>!k.has(x)));G.imp=(G.imp||[]).concat(guessNotes(l));G.impAll=null;renderGl();return}
  if(b.dataset.iall){const y=b.dataset.iall==="1";if(!b.dataset.sure){b.dataset.sure="1";b.textContent=y?`Conferma: inserisci ${G.imp.length}`:`Conferma: scarta ${G.imp.length}`;return}
    if(y){const n=notes();for(const x of G.imp)n[x.id]=impNote(x);LS.set("saa_note",n)}else refuse(G.imp.map(x=>x.id));G.imp=[];renderGl();return}
  const x=G.imp.find(y=>y.id===b.closest("[data-imp]").dataset.imp);if(!x)return;
  if(b.dataset.ia==="edit"){mapForm(x.id,impNote(x),b);return}
  dropImp(x.id);if(b.dataset.ia==="yes")setNote(x.id,impNote(x));else{refuse([x.id]);renderGl()}});
// The map: topics from the weakest, then branches (services) from the one with most open mistakes, then concepts.
function mapData(all){const n=notes(),w=new Set(wrongIds()),st=LS.get("saa_topic",{}),q=all?"":G.q.trim().toLowerCase(),by={};
  for(const id of mapIds(n)){const v=n[id],t=topOf(id,v),b=branchOf(id,v);if(!all&&G.top&&t!==G.top)continue;
    if(q&&!`${T[t].n} ${b} ${cueOf(id,v)} ${v.t}`.toLowerCase().includes(q))continue;
    const bs=by[t]||={},x=bs[b.toLowerCase()]||={name:b,ids:[]};x.ids.push(id)}
  const gk=Object.fromEntries(Object.keys(LN.glossary).map(k=>[gName(k).toLowerCase(),k])),qs=qState(),open={};
  for(const id of w)open[BY_ID[id].topic]=(open[BY_ID[id].topic]||0)+1;
  const pct=t=>t.n>=3?t.c/t.n:1;
  return Object.entries(by).map(([k,bs])=>{const c=st[k]?.c||0,m=st[k]?.n||0,o=open[k]||0;
    return {k,name:T[k].n,open:o,c,n:m,level:SM.level(o,c,m),branches:Object.entries(bs).map(([bk,x])=>{const g=LN.glossary[gk[bk]],rel=r=>(g?.rel||[]).filter(y=>y.r===r).map(y=>y.to);
      const leaves=x.ids.map(id=>({id,cue:cueOf(id,n[id]),note:phraseOf(id,n[id]),own:!BY_ID[id],imp:n[id].i===1,err:qs[id]?qs[id].n-qs[id].c:0,wrong:w.has(id),ok:!!qs[id]&&qs[id].n>qs[id].c&&!w.has(id)})).sort((a,b)=>b.wrong-a.wrong||b.err-a.err||(a.id<b.id?-1:1));
      return {bk,name:x.name,g:gk[bk]||"",one:plainT(g?.one),leaves,open:leaves.filter(l=>l.wrong).length,confK:rel("confused"),relK:rel("with")}}).sort((a,b)=>b.open-a.open||b.leaves.length-a.leaves.length||(a.name<b.name?-1:1))}})
    .sort((a,b)=>b.level-a.level||b.open-a.open||pct(a)-pct(b)||(a.name<b.name?-1:1))}
const relLab=k=>k.startsWith("text:")?k.slice(5):gName(k)||k;
const schemaOut=()=>SM.mapText(mapData(true).map(t=>({...t,branches:t.branches.map(b=>({...b,conf:b.confK.map(relLab),rel:b.relK.map(relLab)}))})),new Date().toLocaleDateString("it-IT"));
const relRow=(t,ks)=>ks.length?`<div class="rel"><span>${t}:</span> ${ks.map(k=>LN.glossary[k]?`<button class="lnkt" data-sh="gl:${esc(k)}">${esc(relLab(k))}</button>`:`<span class="plain">${esc(relLab(k))}</span>`).join(" · ")}</div>`:"";
// By heart (G.mem): the user opens topic, branch and concept one at a time, and the answer appears only at the end.
function leafHTML(l){const q=BY_ID[l.id],i=l.cue.indexOf(" → "),m=G.mem,cue=!m?l.cue:i>0?l.cue.slice(0,i)+" → ?":q?plainT(LN.questions[l.id]?.req)||"?":l.cue,ph=l.note&&!l.own?`<span class="mph">✎ ${esc(l.note)}</span>`:"";
  return `<details class="mleaf" id="n-${l.id}"><summary><span class="mcue">${esc(cue)}</span>${m?"":ph}${l.wrong?`<span class="tag bad">${l.err>1?l.err+" errori":"da ripassare"}</span>`:l.ok?`<span class="tag">✓ recuperato</span>`:""}</summary>
    <div class="glb">${m?`<p><b>${esc(l.cue)}</b></p>${ph}`:""}${l.own&&l.note?`<pre class="tree">${esc(l.note)}</pre>`:""}${SCH[l.id]?.[1]?`<pre class="tree">${esc(SCH[l.id][1].trimEnd())}</pre>`:""}<section class="row" data-ns="${l.id}">${q?`<button class="btn lnk" data-sq="${l.id}">📖 Domanda e spiegazione</button>`:""}<button class="btn lnk" data-na="edit">Modifica</button><button class="btn lnk" data-na="del">Togli dalla mappa</button></section></div></details>`}
function renderMap(){
  if(!SM?.mapText){$("glN").textContent="";$("glList").innerHTML=`<p class="note">La mappa non è ancora caricata: controlla la connessione e riapri l'app.</p>`;return}
  const L0=$("glList"),was=G.keep===G.mem?Object.fromEntries([...L0.querySelectorAll("details[id]")].map(d=>[d.id,d.open])):{};G.keep=G.mem;
  const ts=mapData(false),n=notes(),pd=pendIds(n),any=mapIds(n).length>0,f=SM.linked(),tot=ts.reduce((a,t)=>a+t.branches.reduce((b,x)=>b+x.leaves.length,0),0);
  const op=(id,d)=>(was[id]??d)?" open":"";
  $("glN").textContent=`${tot} ${tot===1?"concetto":"concetti"}`;
  const pend=pd.length?`<details class="glc mpend" id="mpend"${op("mpend",!any)}><summary><span class="gn">Da decidere · ${pd.length}</span><span class="go">Errori e dubbi che non hai ancora messo nella mappa</span></summary>
    ${pd.length>1?`<div class="row"><button class="btn" data-mall="0">Scarta tutti</button><button class="btn" data-mall="1">Inserisci tutti</button></div>`:""}
    ${pd.map(id=>`<section class="mask" data-ns="${id}">${pathHTML(id,n[id])}<p>${esc(cueOf(id,n[id]))}</p><div class="row"><button class="btn" data-na="no">No</button><button class="btn pri" data-na="yes">Sì, inserisci</button></div></section>`).join("")}</details>`:"";
  const file=!(any||f||SM.canLink())?"":`<div class="row" id="schF">${SM.canLink()?`${f?`<button class="btn pri" data-sf="up">Aggiorna ${esc(f)}</button>`:""}<button class="btn${f?"":" pri"}" data-sf="link">${f?"Cambia file":"Collega il mio file .txt"}</button>`:""}${any?`<button class="btn" data-sf="dl">Scarica .txt</button><button class="btn" data-sf="copy">Copia tutto</button>`:""}</div>`
    +(SM.canLink()?`<p class="note">Nel file collegato cambia solo la sezione del simulatore: i tuoi appunti non vengono toccati. Chiudi il file nel Blocco note prima di aggiornarlo.</p>`:`<p class="note">Per aggiornare un file sul computer apri il simulatore in Chrome o Edge sul PC, dopo aver sincronizzato i progressi.</p>`);
  const tree=ts.map(t=>`<details class="glc mtop l${t.level}" id="mt-${t.k}"${op("mt-"+t.k,!G.mem&&t.level>1)}><summary><span class="gn">${esc(t.name)}</span><span class="mlev">${esc(SM.topicInfo(t))}</span></summary>
    ${t.branches.map((b,i)=>{const id=`mb-${t.k}-${esc(b.bk)}`,qn=b.leaves.filter(l=>BY_ID[l.id]).length;
      return `<details class="mbr" id="${id}"${op(`mb-${t.k}-${b.bk}`,!G.mem)}><summary><b>${G.mem?`Ramo ${i+1}: ?`:esc(b.name)}</b>${!G.mem&&b.one?`<span class="go">${esc(b.one)}</span>`:""}</summary><div class="mkids">${G.mem?`<p><b>${esc(b.name)}</b>${b.one?" → "+esc(b.one):""}</p>`:""}${b.leaves.map(leafHTML).join("")}
      <div class="glb">${relRow("Non confondere con",b.confK)}${relRow("Collegato a",b.relK)}${qn?`<button class="btn lnk" data-mr="${esc(t.k)}|${esc(b.bk)}">Ripassa ${qn===1?"questa domanda":`queste ${qn} domande`}</button>`:""}</div></div></details>`}).join("")}</details>`).join("");
  L0.innerHTML=`<p class="note">${G.mem?"A memoria: guarda l'argomento, prova a dire i rami e i concetti, poi aprili uno alla volta per controllare.":"Prima gli argomenti più deboli. Nella mappa entra solo quello che scegli tu."}</p>
    <div class="row"><button class="btn${G.mem?" pri":""}" id="mMem" aria-pressed="${G.mem}"${any?"":" disabled"}>${G.mem?"Mostra la mappa":"Ripassa a memoria"}</button><button class="btn" id="mNew">+ Nuova voce</button><button class="btn" id="mImp">Importa i miei appunti</button><input type="file" class="hide" id="impNotes" accept=".txt,.md,text/plain" aria-label="File dei tuoi appunti"></div>
    ${G.mem?"":impHTML()}
    ${pend}${tree||`<p class="note">${any?"Nessuna voce in questo filtro.":"La mappa è vuota: quando sbagli una domanda ti chiedo se vuoi inserirla."}</p>`}${file}<p class="pmsg" id="schMsg" role="status"></p>`}
$("glList").addEventListener("click",e=>{const b=e.target.closest("#mMem,#mNew,[data-mall],[data-mr]");if(!b)return;
  if(b.id==="mMem"){G.mem=!G.mem;renderGl()}
  else if(b.id==="mNew")mapForm("",{p:G.top},b);
  else if(b.dataset.mall){if(!b.dataset.sure){b.dataset.sure="1";b.textContent=b.dataset.mall==="1"?"Conferma: inserisci tutti":"Conferma: scarta tutti";return}
    const n=notes();for(const id of pendIds(n))if(b.dataset.mall==="1")n[id].s=1;else delete n[id];LS.set("saa_note",n);renderGl()}
  else{const i=b.dataset.mr.indexOf("|"),t=b.dataset.mr.slice(0,i),k=b.dataset.mr.slice(i+1),x=mapData(false).find(y=>y.k===t)?.branches.find(y=>y.bk===k);if(!x)return;
    if(loadPrac()&&!b.dataset.sure){b.dataset.sure="1";b.textContent="Conferma: chiude la pratica in corso";return}
    build(shuf(x.leaves.map(l=>l.id).filter(id=>BY_ID[id])),"prac")}});
$("glList").addEventListener("click",async e=>{
  const s=e.target.closest("[data-sq]");if(s){openStudy(s.dataset.sq,null,s);return}
  const b=e.target.closest("[data-sf]");if(!b||!SM)return;const a=b.dataset.sf,say=(t,k)=>{const m=$("schMsg");if(m){m.textContent=t;m.className="pmsg "+k}};
  try{
    if(a==="dl"){const u=URL.createObjectURL(new Blob([schemaOut().replace(/\n/g,"\r\n")],{type:"text/plain;charset=utf-8"})),x=document.createElement("a");
      x.href=u;x.download=`saa-mappa-${ymd()}.txt`;document.body.appendChild(x);x.click();x.remove();setTimeout(()=>URL.revokeObjectURL(u),60000);say(`File scaricato: ${x.download}`,"ok")}
    else if(a==="copy"){await navigator.clipboard.writeText(schemaOut());say("Mappa copiata.","ok")}
    else if(a==="link"){const n=await SM.link();renderGl();say(`File collegato: ${n}. Ora premi «Aggiorna».`,"ok")}
    else{const n=await SM.updateFile(schemaOut());say(`${n} aggiornato.`,"ok")}
  }catch(x){if(x?.name!=="AbortError")say(`Operazione non riuscita: ${x?.name==="NotFoundError"?"il file non si trova più, collegalo di nuovo":x?.message||"errore sconosciuto"}.`,"bad")}});
if($("glMine"))$("glMine").onclick=()=>{G.mine=!G.mine;renderGl()};
for(const k of["goSch","goMap"])if($(k))$(k).onclick=()=>{G.t="m";G.mem=false;G.q=G.top="";$("glQ").value="";$("glTop").value="";openGl()};
function renderGl(){
  for(const b of $("glTabs").children){const on=b.dataset.gt===G.t;b.classList.toggle("on",on);b.setAttribute("aria-pressed",on)}
  const me=G.t==="m",mn=$("glMine");
  if(mn){mn.classList.toggle("hide",me||G.t==="f");mn.classList.toggle("on",G.mine);mn.setAttribute("aria-pressed",G.mine)}
  $("glCat").classList.toggle("hide",G.t!=="c"&&G.t!=="s");$("glMd").classList.toggle("hide",me);
  if(me){renderMap();return}
  const{list,cnt}=glCards();
  if(G.t==="p"){const ps=glPats();$("glN").textContent=`${ps.length} pattern`;
    $("glList").innerHTML=ps.length?patListHTML(ps):`<p class="note">Nessun pattern in questo filtro.</p>`;return}
  if(G.t==="f"){const fs=faqFilter(G);$("glN").textContent=`${fs.length} ${fs.length===1?"voce":"voci"} FAQ`;
    $("glList").innerHTML=fs.length?fs.map(faqHTML).join(""):`<p class="note">Nessuna voce in questo filtro.</p>`;return}
  $("glN").textContent=`${list.length} ${list.length===1?"scheda":"schede"}`;
  if(G.t==="s"){const bl=summaryBlocks(list);$("glList").innerHTML=bl.length?`<h3 class="glsh">🎯 Sintesi da memorizzare</h3>`+bl.map(([c,txt])=>`<h4>${CATL[c]}</h4><pre class="tree">${esc(txt)}</pre>`).join(""):`<p class="note">Nessuna scheda in questo filtro.</p>`;return}
  $("glList").innerHTML=list.length?list.map(({k,hl})=>glCardHTML(k,hl,!!hl).replace(/<\/details>$/,maddHTML("gl:"+k)+"</details>").replace("</summary>",cnt[k]?`<span class="tag bad">${cnt[k]} ${cnt[k]===1?"errore":"errori"}</span></summary>`:"</summary>")).join(""):`<p class="note">Nessuna scheda in questo filtro.</p>`}
$("tbGl").onclick=openGl;$("glRet").onclick=glReturn;
$("glTabs").onclick=e=>{const b=e.target.closest("[data-gt]");if(b){G.t=b.dataset.gt;renderGl()}};
$("glQ").oninput=e=>{G.q=e.target.value;renderGl()};
$("glQ").onkeydown=e=>{if(e.key==="Escape"){e.target.value="";G.q="";renderGl()}};
$("glCat").onchange=e=>{G.cat=e.target.value;renderGl()};$("glTop").onchange=e=>{G.top=e.target.value;renderGl()};
$("glMd").onclick=()=>{const{list}=glCards(),day=ymd(),lab=[G.mine&&"dai miei errori",G.cat&&CATL[G.cat],G.top&&T[G.top]?.n,G.q&&`"${G.q}"`].filter(Boolean).join(", ")||"tutte le schede";
  const blob=new Blob([exportMd(list,faqFilter(G),lab,day,glPats())],{type:"text/markdown;charset=utf-8"}),u=URL.createObjectURL(blob),a=document.createElement("a");
  a.href=u;a.download=`saa-glossario-${day}.md`;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),1000)};
// Print / PDF: every card open while printing, then back as it was.
$("glPr").onclick=()=>{const ds=[...$("glList").querySelectorAll("details")],was=ds.map(d=>d.open);ds.forEach(d=>d.open=true);
  const back=()=>{ds.forEach((d,i)=>d.open=was[i]);document.body.classList.remove("pgl");window.removeEventListener("afterprint",back)};
  document.body.classList.add("pgl");window.addEventListener("afterprint",back);window.print()};
// Offline use and installation (docs/specs/008-pwa.md). Optional: without it the app works as before.
try{if("serviceWorker" in navigator&&location.protocol.startsWith("http"))navigator.serviceWorker.register("sw.js").catch(()=>{})}catch(e){}
