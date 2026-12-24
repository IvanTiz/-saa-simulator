"""Playwright test of the practice flow and of "La mia mappa" (docs/specs/039-study-flow.md, 040-concept-map.md).
Needs the server: python3 -m http.server 8791 --directory public
"""
import asyncio
import json
import sys

from playwright.async_api import async_playwright

URL = "http://localhost:8791/"
READY = "!document.querySelector('#goPrac').disabled"
OWN = "I miei appunti\r\n\tNLB → L4\r\n└── perché è così\r\n"


async def js(page, code, arg=None):
    return await page.evaluate(code, arg)


async def vis(page, sel):
    return await js(page, "s=>{const e=document.querySelector(s);return !!e&&e.getClientRects().length>0}", sel)


async def answer(page, right):
    """Answer the current practice question right or wrong; returns its id."""
    qid = await js(page, """async right=>{const b=window.__b||(window.__b=await (await fetch('bank.json')).json());
      const p=JSON.parse(localStorage.getItem('saa_prac')||'null');
      const t=document.querySelector('#qText').textContent,os=[...document.querySelectorAll('#opts .opt')];
      const q=b.find(x=>x.question===t&&x.options.length===os.length&&os.every(o=>o.lastElementChild.textContent===x.options[+o.dataset.k]));
      const ks=q.options.map((_,i)=>i),want=right?q.answers:ks.filter(k=>!q.answers.includes(k)).concat(q.answers).slice(0,q.answers.length);
      for(const k of want){const o=document.querySelector(`#opts .opt[data-k="${k}"]`);if(!o.classList.contains("sel"))o.click()}return q.id}""", right)
    await page.tap("#check")
    return qid


async def run(browser, scheme, bad):
    fail = lambda m: bad.append(f"{scheme}: {m}")  # noqa: E731
    ctx = await browser.new_context(viewport={"width": 360, "height": 780}, has_touch=True, is_mobile=True, color_scheme=scheme)
    page = await ctx.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    await page.goto(URL)
    await page.wait_for_function(READY)

    # 1. Practice: no hints before Verifica, one main button, explanation on screen after it.
    await page.select_option("#pN", "10")
    await page.tap("#goPrac")
    if await vis(page, "#qDom") or await vis(page, "#qTop"):
        fail("domain or topic visible before Verifica")
    if await vis(page, "#check") or (await page.text_content("#next")).strip() != "Salta →":
        fail("with nothing chosen the main button must be Salta")
    await page.tap("#opts .opt")
    if await vis(page, "#next") or not await vis(page, "#check"):
        fail("with an answer chosen the main button must be Verifica")
    q1 = await answer(page, False)
    if not (await vis(page, "#qDom") and await vis(page, "#qTop")):
        fail("domain and topic missing after Verifica")
    if await vis(page, "#check") or not await vis(page, "#next"):
        fail("after Verifica the only main button must be Avanti")
    top = await js(page, "document.querySelector('#exp').getBoundingClientRect().top")
    if not -2 <= top <= 200:
        fail(f"explanation not at the top of the screen after Verifica (top {top})")

    # 2. The app asks before adding the mistake to the map: under the explanation, and once with "Avanti".
    state = "id=>JSON.parse(localStorage.saa_note)[id]"
    if (await js(page, state, q1) or {}).get("s") != 0 or "Vuoi inserirlo" not in await page.text_content("#exp .ln-my"):
        fail("a mistake must wait for the user's yes")
    await page.fill("#exp .nta", "Frase <b>mia</b>")
    await page.press("#exp .nta", "ArrowRight")
    if await js(page, "document.querySelector('#qpos').textContent") != "1/10":
        fail("typing in the map box moved to another question")
    await page.tap("#next")
    if not await vis(page, "#sheet [data-na=yes]") or await page.input_value("#sheet .nta") != "Frase <b>mia</b>":
        fail("Avanti does not ask, or loses the sentence already written")
    await page.tap("#shX")
    if await js(page, "document.querySelector('#qpos').textContent") != "1/10":
        fail("closing the question of the map left the question")
    await page.tap("#exp [data-na=yes]")
    if (await js(page, state, q1) or {}).get("s") != 1 or "<b>mia</b>" not in await page.text_content("#exp .mph"):
        fail("yes does not add the entry with the sentence, or it is not escaped")
    await page.tap("#exp [data-na=edit]")
    await page.fill("#mfT", "Il mio requisito")
    await page.fill("#mfB", "Ramo mio")
    await page.tap("#mf [type=submit]")
    if "Il mio requisito" not in await page.text_content("#exp .mph") or "Ramo mio" not in await page.text_content("#exp .mpath"):
        fail("sentence or branch not changed")
    if await js(page, "document.documentElement.scrollWidth>document.documentElement.clientWidth"):
        fail("360px: horizontal scroll with the map entry")

    # 2b. "Avanti" asks and moves on after the answer: no, then yes; a refused question can still be added by hand.
    await page.tap("#next")
    no = await answer(page, False)
    await page.tap("#next")
    await page.tap("#sheet [data-na=no]")
    if await js(page, state, no) or await vis(page, "#sheet") or await js(page, "document.querySelector('#qpos').textContent") != "3/10":
        fail("No must leave the map as it is and go to the next question")
    yes = await answer(page, False)
    await page.tap("#next")
    await page.tap("#sheet [data-na=yes]")
    if (await js(page, state, yes) or {}).get("s") != 1 or await js(page, "document.querySelector('#qpos').textContent") != "4/10":
        fail("Sì must add the entry and go to the next question")
    await page.tap("#prev")
    await page.tap("#prev")
    if not await vis(page, "#exp [data-na=add]"):
        fail("a refused question cannot be added later")
    await page.tap("#next")

    # 3. A right answer stays out of the map; reload and resume without counting answers twice.
    await page.tap("#next")
    q2 = await answer(page, True)
    if q2 in await js(page, "JSON.parse(localStorage.saa_note)"):
        fail("a right answer entered the map")
    before = await js(page, "[localStorage.saa_q,localStorage.saa_prac]")
    await page.reload()
    await page.wait_for_function(READY)
    if not await vis(page, "#resumeP") or "4/10" not in await page.text_content("#resumeP"):
        fail("practice in progress not offered after a reload")
    await page.tap("#prGo")
    if await js(page, "document.querySelector('#qpos').textContent") != "4/10" or not await vis(page, "#exp"):
        fail("practice not resumed on the same question")
    if await js(page, "[localStorage.saa_q,localStorage.saa_prac]") != before:
        fail("resuming changed the answers or the statistics")

    # 4. Skip question 5, reach the end, come back to it, then finish with one tap.
    await page.tap("#next")
    await page.tap("#next")
    for n in range(6, 11):
        await answer(page, True)
        label = (await page.text_content("#next")).strip()
        if label != ("Avanti →" if n < 10 else "Domande saltate →"):
            fail(f"question {n}: button is {label!r}")
        await page.tap("#next")
    if await js(page, "document.querySelector('#qpos').textContent") != "5/10":
        fail("skipped question not reopened")
    await answer(page, True)
    await page.tap("#grid button:last-child")
    if (await page.text_content("#next")).strip() != "Termina":
        fail("last question: the button is not Termina")
    await page.tap("#next")
    if not await vis(page, "#res") or await js(page, "localStorage.getItem('saa_prac')") is not None:
        fail("Termina does not close the practice")
    if "7 corrette su 10" not in await page.text_content("#sd"):
        fail("wrong result after resuming")

    # 5. Mistakes in groups of 20, then the next group without repeating them.
    ids = await js(page, "(async()=>(await (await fetch('bank.json')).json()).map(q=>q.id).slice(0,25))()")
    await js(page, "ids=>localStorage.setItem('saa_wrong',JSON.stringify(ids))", ids)
    await page.tap("#home2")
    if (await page.text_content("#goWrong")).strip() != "Ripassa 20 di 25":
        fail("review button does not show the group size")
    await page.tap("#goWrong")
    first = [await answer(page, True)]
    for _ in range(19):
        await page.tap("#next")
        first.append(await answer(page, True))
    await page.tap("#next")
    if (await page.text_content("#moreW")).strip() != "Altri 5 errori":
        fail(f"next group button: {await page.text_content('#moreW')!r}")
    await page.tap("#moreW")
    if await answer(page, True) in first:
        fail("the next group repeats a question just reviewed")
    await page.tap("#quit")

    # 6. The map in the glossary: topic, branch, concept; pending mistakes; by heart; small screen.
    await js(page, "ids=>{const n=JSON.parse(localStorage.saa_note);for(const i of ids)n[i]={t:'',d:'2026-12-20'};localStorage.saa_note=JSON.stringify(n)}", ids[:3])
    await page.tap("#tabs [data-v=home]")
    await page.wait_for_function("!document.querySelector('#goSch').classList.contains('hide')")
    if "da decidere" not in await page.text_content("#goSch"):
        fail("home does not show the mistakes to decide")
    await page.tap("#goSch")
    if "Il mio requisito" not in await page.text_content(f"#n-{q1} summary") or not await js(page, "id=>document.getElementById('n-'+id).closest('.mbr').querySelector('summary').textContent.includes('Ramo mio')", q1):
        fail("entry not listed in the map under its branch")
    lev = await js(page, "[...document.querySelectorAll('.mtop')].map(x=>+x.className.match(/l(\\d)/)[1])")
    if not lev or lev != sorted(lev, reverse=True):
        fail(f"topics not ordered from the weakest: {lev}")
    await page.tap("#mpend > summary")
    asks = await js(page, "document.querySelectorAll('.mask').length")
    await page.tap(".mask >> nth=0 >> [data-na=yes]")
    if await js(page, "document.querySelectorAll('.mask').length") != asks - 1 or not await vis(page, ".mask"):
        fail("Sì in the list to decide does not move the entry, or closes the list")
    await page.tap("[data-mall='0']")
    if await js(page, "document.querySelectorAll('.mask').length") != asks - 1:
        fail("Scarta tutti acts without a confirmation")
    await page.tap("[data-mall='0']")
    if await vis(page, "#mpend"):
        fail("Scarta tutti leaves entries to decide")
    await page.tap("#mNew")
    await page.tap("#mf [type=submit]")
    if not await vis(page, "#mf"):
        fail("an empty entry was accepted")
    await page.select_option("#mfP", "s3")
    await page.fill("#mfT", "Regola <i>scritta</i> da me")
    await page.tap("#mf [type=submit]")
    if "Regola <i>scritta</i> da me" not in await page.text_content("#mt-s3"):
        fail("entry written by hand not in its topic")
    await js(page, "document.querySelectorAll('#glList details').forEach(d=>d.open=true)")
    if await js(page, "document.documentElement.scrollWidth>document.documentElement.clientWidth"):
        fail("360px: horizontal scroll in the map")
    small = await js(page, "[...document.querySelectorAll('#gl button')].filter(b=>b.getClientRects().length&&b.getBoundingClientRect().height<44).map(b=>b.textContent)")
    if small:
        fail(f"buttons lower than 44 px: {small}")
    await page.tap(f"#n-{q1} [data-sq]")
    await page.wait_for_selector("#shB .st")
    await page.tap("#shX")
    await page.tap("#mMem")
    if await js(page, "[...document.querySelectorAll('#glList .mtop')].some(d=>d.open)") or await js(page, "[...document.querySelectorAll('.mcue')].some(e=>/ → (?!\\?$)/.test(e.textContent))"):
        fail("by heart: something is already open or an answer is visible")
    await page.tap("#mMem")
    await page.tap("[data-gt=c]")
    await page.tap("#glList .glc summary >> nth=0")
    await page.tap("#glList .glc[open] [data-madd]")
    await page.fill("#mfT", "Dal glossario")
    await page.tap("#mf [type=submit]")
    if "Dal glossario" not in await js(page, "localStorage.saa_note"):
        fail("glossary card not added to the map")
    total = await js(page, "document.querySelectorAll('#glList .glc').length")
    await page.tap("#glMine")
    mine = await js(page, "document.querySelectorAll('#glList .glc').length")
    if not 0 < mine < total:
        fail(f"'Dai miei errori' shows {mine} of {total} cards")

    # 6b. Import of the user's notes: only after a yes, blocks already decided never come back, file only read.
    notes = ("Elastic Load Balancer\r\n\r\n\tNLB → L4\r\n\tALB → <b>L7</b>\r\n\r\nArchiviare dati freddi\r\n    └── Amazon S3\r\n         └── Glacier\r\n\r\n"
             "Code in ordine → SQS FIFO\r\n\r\n===== MAPPA DI RIPASSO (sezione scritta dal simulatore: modifica le voci nell'app) =====\r\nnon importare → mai\r\n===== FINE MAPPA DI RIPASSO =====\r\n")
    own = "Object.values(JSON.parse(localStorage.saa_note)).filter(v=>v.i)"

    async def load(raw):
        await page.set_input_files("#impNotes", {"name": "note.txt", "mimeType": "text/plain", "buffer": raw})
        await page.wait_for_function("document.querySelector('#impMsg').textContent!==''")
        return await js(page, "[...document.querySelectorAll('.mimp [data-imp]')].map(e=>e.textContent)")
    await page.tap("[data-gt=m]")
    got = await load(notes.encode())
    if len(got) != 3 or "Elastic Load Balancing" not in got[0] or "<b>L7</b>" not in got[0] or "S3" not in got[1] or "SQS" not in got[2]:
        fail(f"notes not split or placed as expected: {got}")
    if await js(page, own):
        fail("notes entered the map without a yes")
    await page.tap("[data-imp] >> nth=0 >> [data-ia=yes]")
    await page.tap("[data-imp] >> nth=0 >> [data-ia=no]")
    await page.tap("[data-imp] >> nth=0 >> [data-ia=edit]")
    await page.fill("#mfB", "Code mie")
    await page.tap("#mf [type=submit]")
    saved = await js(page, own)
    if [(v["p"], v["b"]) for v in saved] != [("elb", "Elastic Load Balancing"), ("msg", "Code mie")] or await vis(page, ".mimp"):
        fail(f"imported entries wrong: {saved}")
    if await load(notes.encode()) or not await vis(page, "#impBack"):
        fail("a second import proposes blocks already decided")
    await page.tap("#impBack")
    if await js(page, "document.querySelectorAll('.mimp [data-imp]').length") != 1:
        fail("refused blocks cannot be proposed again")
    await page.tap("[data-imp] [data-ia=no]")
    await load(b"citt\xe0")
    if "UTF-8" not in await page.text_content("#impMsg"):
        fail("notes not in UTF-8 accepted")
    small = await js(page, "[...document.querySelectorAll('#gl button')].filter(b=>b.getClientRects().length&&b.getBoundingClientRect().height<44).map(b=>b.textContent)")
    if small or await js(page, "document.documentElement.scrollWidth>document.documentElement.clientWidth"):
        fail(f"import: small buttons {small} or horizontal scroll")

    # 7. The linked file: only the simulator's section changes (a real file handle, in the browser's private storage).
    old = OWN + "===== SCHEMA DAGLI ERRORI (sezione scritta dal simulatore: modifica le voci nell'app) =====\r\nvecchia voce\r\n===== FINE SCHEMA DAGLI ERRORI =====\r\n"
    await js(page, """async t=>{const d=await navigator.storage.getDirectory(),h=await d.getFileHandle('note.txt',{create:true});
      const w=await h.createWritable();await w.write(t);await w.close();window.__h=h;window.showOpenFilePicker=async()=>[h]}""", old)
    read = "(async()=>await (await window.__h.getFile()).text())()"
    await page.tap("[data-gt=m]")
    await page.tap("[data-sf=link]")
    await page.tap("[data-sf=up]")
    await page.wait_for_function("document.querySelector('#schMsg').textContent.includes('aggiornato')")
    one = await js(page, read)
    if not one.startswith(OWN) or "✎ Il mio requisito\r\n" not in one or "vecchia voce" in one or "NON CONFONDERE CON" not in one or "nei tuoi appunti" not in one or "ALB →" in one or one.replace("\r\n", "").count("\n"):
        fail("file: the user's notes changed, the entry is missing or line endings are mixed")
    await js(page, "async()=>{const o=await (await window.__h.getFile()).text(),w=await window.__h.createWritable();await w.write(o+'nota aggiunta dopo\\r\\n');await w.close()}")
    await js(page, "id=>{for(let d=document.getElementById('n-'+id);d;d=d.parentElement.closest('details'))d.open=true}", q1)
    await page.tap(f"#n-{q1} [data-na=del]")
    if await js(page, "id=>id in JSON.parse(localStorage.saa_note)", q1):
        fail("entry not removed")
    await page.tap("[data-sf=up]")
    await page.wait_for_function("document.querySelector('#schMsg').textContent.includes('aggiornato')")
    two = await js(page, read)
    if not two.startswith(OWN) or not two.endswith("nota aggiunta dopo\r\n") or "Il mio requisito" in two or two.count("===== MAPPA") != 1:
        fail("file: the second update did not replace only its own section")
    # A file that is not UTF-8 is refused and left as it is.
    await js(page, "async()=>{const w=await window.__h.createWritable();await w.write(new Uint8Array([99,105,116,116,224]));await w.close()}")
    await page.tap("[data-sf=up]")
    await page.wait_for_function("document.querySelector('#schMsg').textContent.includes('UTF-8')")
    if await js(page, "(async()=>(await window.__h.getFile()).size)()") != 5:
        fail("file not in UTF-8 was modified")

    # 8. Progress files: with the schema, without it (older files) and with a broken one.
    async def imp(note):
        d = {"saa_ver": 2, "saa_wrong": ["q-0003"], "saa_topic": {}, "saa_hist": []}
        if note is not None:
            d["saa_note"] = note
        await page.set_input_files("#impFile", {"name": "p.json", "mimeType": "application/json",
                                   "buffer": json.dumps({"app": "saa-c03-simulator", "format": 1, "exported": "2026-12-24T10:00:00Z", "data": d}).encode()})
        await page.wait_for_function("!document.querySelector('#impConf').classList.contains('hide')||document.querySelector('#progMsg').textContent.includes('non riuscita')")
        if await vis(page, "#iYes"):
            await page.tap("#iYes")
            return await js(page, "JSON.parse(localStorage.saa_note)")
        return None
    await page.tap("#tabs [data-v=home]")
    own = {"q-0005": {"t": "mio", "d": "2026-12-24", "s": 1}}
    if await imp(own) != own:
        fail("map lost when importing progress")
    if await imp(None) != {"q-0003": {"t": "", "d": "", "s": 0}}:
        fail("older progress file: schema not started from its mistakes")
    if await imp({"q-0005": {"t": 3, "d": ""}}) is not None:
        fail("broken schema accepted by the import")
    # Entries of spec 039: the ones written by the user stay in the map, the automatic ones must be asked.
    if await imp({"q-0005": {"t": "mio", "d": ""}, "q-0006": {"t": "", "d": ""}}) != {"q-0005": {"t": "mio", "d": "", "s": 1}, "q-0006": {"t": "", "d": "", "s": 0}}:
        fail("entries of spec 039 not converted")

    # 9. Review of one branch, and a sprint whose mistakes are offered in the result.
    await page.tap("#goSch")
    await js(page, "document.querySelectorAll('#glList details').forEach(d=>d.open=true)")
    await page.tap("[data-mr]")
    if not await vis(page, "#gl"):
        fail("a branch review replaced the practice in progress without asking")
    await page.tap("[data-sure]")
    if await js(page, "document.querySelector('#qpos').textContent") != "1/1":
        fail("review of a branch not started on its question")
    await page.tap("#quit")
    await page.tap("#goSprint")
    await page.tap("#opts .opt")
    if await vis(page, "#sheet"):
        fail("the map asks during a sprint")
    await js(page, "(()=>{const x=JSON.parse(localStorage.saa_exam);x.end=Date.now()-1000;localStorage.saa_exam=JSON.stringify(x)})()")
    await page.reload()
    await page.wait_for_function(READY)
    await page.tap("#resGo")
    await page.wait_for_function("!document.querySelector('#goMap').classList.contains('hide')")
    await page.tap("#goMap")
    if not await vis(page, "#mpend"):
        fail("mistakes of the sprint not offered for the map")
    await page.tap("#glRet")
    if not await vis(page, "#res"):
        fail("the map does not go back to the result")
    if errors:
        fail(f"page errors: {errors}")
    await ctx.close()


async def main():
    bad = []
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        await asyncio.gather(*[run(browser, s, bad) for s in ("light", "dark")])
        await browser.close()
    print("\n".join(bad) if bad else "OK: practice flow, map, linked file and import")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
