// "La mia mappa" (docs/specs/040-concept-map.md): concept map of the weak topics, as text, and update of the
// user's own .txt file on a computer (spec 039). Pure functions first, file access at the end.
const START="===== MAPPA DI RIPASSO (sezione scritta dal simulatore: modifica le voci nell'app) =====";
const END="===== FINE MAPPA DI RIPASSO =====";
// Markers of spec 039: a section written with them is replaced by the map.
const OLD_START="===== SCHEMA DAGLI ERRORI (sezione scritta dal simulatore: modifica le voci nell'app) =====";
const OLD_END="===== FINE SCHEMA DAGLI ERRORI =====";

// Weakness of a topic: open = questions still in the review list, c right answers out of n given.
export function level(open,c,n){const p=n>=3?c/n:null;
  return open>=4||(open&&p!==null&&p<.6)?3:open||(p!==null&&p<.7)?2:1}
export const LEVEL={3:"●●● debole",2:"●● da rinforzare",1:"● a posto"};
export function topicInfo(t){return [t.open||t.n?LEVEL[t.level]:"○ nessuna domanda ancora",t.open?`${t.open} ${t.open===1?"errore aperto":"errori aperti"}`:"",t.n>=3?`${Math.round(t.c/t.n*100)}% giuste`:""].filter(Boolean).join(" · ")}

// topics = [{name, level, open, c, n, branches: [{name, one, leaves: [{cue, note, ok, own}], conf: [], rel: []}]}]
export function mapText(topics,day){
  const n=topics.reduce((a,t)=>a+t.branches.reduce((b,x)=>b+x.leaves.length,0),0);
  const out=[START,`Aggiornata il ${day} · ${n} ${n===1?"concetto":"concetti"} · prima gli argomenti più deboli`,""];
  topics.forEach((t,i)=>{out.push(`${i+1}. ${t.name.toUpperCase()}   ${topicInfo(t)}`);
    t.branches.forEach((b,j)=>{const last=j===t.branches.length-1,pre=last?"    ":"│   ";
      out.push("│",(last?"└── ":"├── ")+b.name+(b.one?` ─ ${b.one}`:""));
      const kids=b.leaves.map(l=>[(l.ok?"✓ ":"")+l.cue].concat(l.imp?["✎ nei tuoi appunti, in questo file"]:l.note?l.note.split(/\r?\n/).filter(x=>x.trim()).map((x,k)=>(k?"  ":"✎ ")+x):[]));
      if(b.conf.length)kids.push(["NON CONFONDERE CON: "+b.conf.join(", ")]);
      if(b.rel.length)kids.push(["COLLEGATO A: "+b.rel.join(", ")]);
      kids.forEach((ls,k)=>{const end=k===kids.length-1;ls.forEach((l,x)=>out.push(pre+(x?(end?"    ":"│   "):end?"└── ":"├── ")+l))})});
    out.push("","")});
  return out.join("\n").trimEnd()+"\n\n"+END}

// Replaces only the simulator's section, or appends it; everything the user wrote stays byte for byte.
export function mergeInto(text,block){
  const eol=text.includes("\r\n")||!text.includes("\n")?"\r\n":"\n",b=block.replace(/\r?\n/g,eol);
  const at=ms=>ms.flatMap(m=>{const r=[];for(let i=text.indexOf(m);i>=0;i=text.indexOf(m,i+1))r.push([i,m.length]);return r});
  const s=at([START,OLD_START]),e=at([END,OLD_END]);
  if(!s.length&&!e.length)return text?text+eol+eol+eol+b+eol:b+eol;
  if(s.length!==1||e.length!==1||e[0][0]<s[0][0])throw new Error("nel file la sezione del simulatore è incompleta o ripetuta: cancellala e riprova");
  return text.slice(0,s[0][0])+b+text.slice(e[0][0]+e[0][1])}

/* ---------- import of the user's notes (docs/specs/041-import-notes.md): the file is only read ---------- */
// The user's notes without the simulator's section.
export function ownNotes(text){for(const[a,b]of[[START,END],[OLD_START,OLD_END]]){const i=text.indexOf(a),j=text.indexOf(b,i);if(i>=0)text=text.slice(0,i)+(j>=0?text.slice(j+b.length):"")}return text}
const hash=s=>{let a=5381,b=52711;for(const c of s){const x=c.codePointAt(0);a=Math.imul(a,33)^x;b=Math.imul(b,31)^x}return (a>>>0).toString(36)+(b>>>0).toString(36)};
// Blocks separated by blank lines → [{id, head, t}]: t starts with a title line; head = last heading above the block.
// The id depends only on the words, so a second import recognises the blocks already decided.
export function splitNotes(text){
  const out=[],seen=new Set();let head="",used=false;
  const ls=ownNotes(text).replace(/^\uFEFF/,"").split(/\r?\n/).map(l=>l.replace(/\t/g,"    ").trimEnd());
  for(const raw of ls.join("\n").split(/\n(?:[ │]*\n)+(?![ ]*[│├└])/)){
    let b=raw.split("\n").filter(l=>l.trim());if(!b.length)continue;
    if(/^[^→│├└]+->/.test(b[0])||b.length===1&&!b[0].includes("→")){head=b[0].trim().replace(/\s*->\s*/g," › ").replace(/[:›\s]+$/,"");used=false;b=b.slice(1);if(!b.length)continue}
    // A list takes the heading as its title only once; later lists are named after their first items.
    const list=b[0].includes("→"),one=list&&b.length===1,terms=b.filter(l=>l.includes("→")).map(l=>l.split("→")[0].trim());
    const title=list?(head&&!used?head:terms.slice(0,3).join(", ")+(terms.length>3?"…":"")):b[0].trim().replace(/:$/,"");
    if(list&&!one)used=true;
    const body=one?[]:list?b:b.slice(1),min=Math.min(...body.map(l=>l.search(/\S/)));
    // First lines are often indented less or more than the others: measured without them when possible.
    const t=[one?b[0].trim():title,...body.map(l=>l.slice(Math.min(min,l.search(/\S/))))].join("\n");
    if(!/[\p{L}\d]/u.test(t))continue;
    const id="u-"+hash(t.replace(/\s+/g," "));if(seen.has(id))continue;seen.add(id);out.push({id,head,t})}
  return out}
// Strict UTF-8, so a file in another encoding is refused instead of being read with broken letters.
export const readUtf8=buf=>{try{return new TextDecoder("utf-8",{fatal:true}).decode(buf)}catch(e){throw new Error("il file non è in UTF-8: salvalo in UTF-8 dal Blocco note e riprova")}};

/* ---------- the user's file: File System Access API, Chrome and Edge on a computer ---------- */
export const canLink=()=>typeof window.showOpenFilePicker==="function";
const db=()=>new Promise((ok,no)=>{const r=indexedDB.open("saa-schema",1);r.onupgradeneeded=()=>r.result.createObjectStore("f");r.onsuccess=()=>ok(r.result);r.onerror=()=>no(r.error)});
const tx=async(mode,fn)=>{const d=await db();try{return await new Promise((ok,no)=>{const t=d.transaction("f",mode),r=fn(t.objectStore("f"));t.oncomplete=()=>ok(r.result);t.onerror=t.onabort=()=>no(t.error)})}finally{d.close()}};
let H=null;
export const linked=()=>H?H.name:"";
export async function restore(){try{H=await tx("readonly",s=>s.get("h"))||null}catch(e){H=null}return linked()}
export async function link(){
  const[h]=await window.showOpenFilePicker({types:[{description:"File di testo",accept:{"text/plain":[".txt",".md"]}}]});
  H=h;try{await tx("readwrite",s=>s.put(h,"h"))}catch(e){}return h.name}
export async function updateFile(block){
  if(!H)throw new Error("nessun file collegato");
  if(H.requestPermission&&await H.requestPermission({mode:"readwrite"})!=="granted")throw new Error("il browser non ha il permesso di scrivere nel file");
  let old;const buf=await(await H.getFile()).arrayBuffer();
  // Strict UTF-8, keeping a BOM: a file in another encoding is refused instead of being damaged.
  try{old=new TextDecoder("utf-8",{fatal:true,ignoreBOM:true}).decode(buf)}catch(e){throw new Error("il file non è in UTF-8: salvalo in UTF-8 dal Blocco note e riprova")}
  const w=await H.createWritable();  // the original is replaced only when close() succeeds
  try{await w.write(mergeInto(old,block));await w.close()}catch(e){try{await w.abort()}catch(x){}throw e}
  return H.name}
