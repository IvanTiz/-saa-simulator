// "Il mio schema" (docs/specs/039-study-flow.md): text of the review schema built from the user's mistakes,
// and update of the user's own .txt file on a computer. Pure functions first, file access at the end.
const START="===== SCHEMA DAGLI ERRORI (sezione scritta dal simulatore: modifica le voci nell'app) =====";
const END="===== FINE SCHEMA DAGLI ERRORI =====";
const plain=s=>String(s||"").replace(/\*\*|`/g,"").trim();

// Proposed entry of a question, in the user's own style: requirement → service, decision tree, exam rule.
// m = mini-lesson (learn.json), d = [main service, decision tree] (study/schema.json); both may be missing.
export function proposal(q,m,d){
  const out=[plain(m?.req)||q.question.split(/(?<=[.?!])\s+/).pop()];
  if(d?.[0])out.push("    └── "+plain(d[0]));
  if(d?.[1])out.push("",d[1].trimEnd());
  if(m?.rule)out.push("","Exam → "+plain(m.rule));
  return out.join("\n")}

// groups = [[topic name, [entry text, ...]], ...]
export function schemaText(groups,day){
  const n=groups.reduce((a,g)=>a+g[1].length,0),out=[START,`Aggiornato il ${day} · ${n} ${n===1?"voce":"voci"}`,""];
  for(const[name,list]of groups){out.push(name,"");for(const t of list)out.push(...t.split(/\r?\n/).map(l=>l?"\t"+l:""),"","")}
  return out.join("\n").trimEnd()+"\n\n"+END}

// Replaces only the simulator's section, or appends it; everything the user wrote stays byte for byte.
export function mergeInto(text,block){
  const eol=text.includes("\r\n")||!text.includes("\n")?"\r\n":"\n",b=block.replace(/\r?\n/g,eol);
  const s=text.indexOf(START),e=text.indexOf(END);
  if(s<0&&e<0)return text?text+eol+eol+eol+b+eol:b+eol;
  if(s<0||e<s||text.indexOf(START,s+1)>=0||text.indexOf(END,e+1)>=0)throw new Error("nel file la sezione del simulatore è incompleta o ripetuta: cancellala e riprova");
  return text.slice(0,s)+b+text.slice(e+END.length)}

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
