"""Playwright test of the practice flow and of "Il mio schema" (docs/specs/039-study-flow.md).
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

    # 2. The mistake is in the schema with a proposal; edit it.
    await page.wait_for_function("(document.querySelector('.ln-my pre')||{textContent:''}).textContent.includes('└── ')")
    await page.tap(".ln-my [data-na=edit]")
    await page.fill(".nta", "Il mio requisito\n    └── <b>Servizio</b> perché sì")
    await page.press(".nta", "ArrowRight")
    if await js(page, "document.querySelector('#qpos').textContent") != "1/10":
        fail("typing in the schema moved to another question")
    await page.tap(".ln-my [data-na=save]")
    if "<b>Servizio</b>" not in await js(page, "document.querySelector('.ln-my pre').textContent"):
        fail("edited entry not shown, or not escaped")
    if await js(page, "document.documentElement.scrollWidth>document.documentElement.clientWidth"):
        fail("360px: horizontal scroll with the schema entry")

    # 3. A right answer stays out of the schema; reload and resume without counting answers twice.
    await page.tap("#next")
    q2 = await answer(page, True)
    if q2 in await js(page, "JSON.parse(localStorage.saa_note)"):
        fail("a right answer entered the schema")
    before = await js(page, "[localStorage.saa_q,localStorage.saa_prac]")
    await page.reload()
    await page.wait_for_function(READY)
    if not await vis(page, "#resumeP") or "2/10" not in await page.text_content("#resumeP"):
        fail("practice in progress not offered after a reload")
    await page.tap("#prGo")
    if await js(page, "document.querySelector('#qpos').textContent") != "2/10" or not await vis(page, "#exp"):
        fail("practice not resumed on the same question")
    if await js(page, "[localStorage.saa_q,localStorage.saa_prac]") != before:
        fail("resuming changed the answers or the statistics")

    # 4. Skip question 3, reach the end, come back to it, then finish with one tap.
    await page.tap("#next")
    await page.tap("#next")
    for n in range(4, 11):
        await answer(page, True)
        label = (await page.text_content("#next")).strip()
        if label != ("Avanti →" if n < 10 else "Domande saltate →"):
            fail(f"question {n}: button is {label!r}")
        await page.tap("#next")
    if await js(page, "document.querySelector('#qpos').textContent") != "3/10":
        fail("skipped question not reopened")
    await answer(page, True)
    await page.tap("#grid button:last-child")
    if (await page.text_content("#next")).strip() != "Termina":
        fail("last question: the button is not Termina")
    await page.tap("#next")
    if not await vis(page, "#res") or await js(page, "localStorage.getItem('saa_prac')") is not None:
        fail("Termina does not close the practice")
    if "9 corrette su 10" not in await page.text_content("#sd"):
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

    # 6. Schema in the glossary, filter on the user's mistakes, small screen.
    await page.wait_for_function("!document.querySelector('#goSch').classList.contains('hide')")
    await page.tap("#goSch")
    if "Il mio requisito" not in await page.text_content(f"#n-{q1} summary"):
        fail("schema entry not listed in the glossary")
    if await js(page, "document.documentElement.scrollWidth>document.documentElement.clientWidth"):
        fail("360px: horizontal scroll in the schema")
    small = await js(page, "[...document.querySelectorAll('#gl button')].filter(b=>b.getClientRects().length&&b.getBoundingClientRect().height<44).map(b=>b.textContent)")
    if small:
        fail(f"buttons lower than 44 px: {small}")
    await page.tap(f"#n-{q1} summary")
    await page.tap(f"#n-{q1} [data-sq]")
    await page.wait_for_selector("#shB .st")
    await page.tap("#shX")
    await page.tap("[data-gt=c]")
    total = await js(page, "document.querySelectorAll('#glList .glc').length")
    await page.tap("#glMine")
    mine = await js(page, "document.querySelectorAll('#glList .glc').length")
    if not 0 < mine < total:
        fail(f"'Dai miei errori' shows {mine} of {total} cards")

    # 7. The linked file: only the simulator's section changes (a real file handle, in the browser's private storage).
    await js(page, """async t=>{const d=await navigator.storage.getDirectory(),h=await d.getFileHandle('note.txt',{create:true});
      const w=await h.createWritable();await w.write(t);await w.close();window.__h=h;window.showOpenFilePicker=async()=>[h]}""", OWN)
    read = "(async()=>await (await window.__h.getFile()).text())()"
    await page.tap("[data-gt=m]")
    await page.tap("[data-sf=link]")
    await page.tap("[data-sf=up]")
    await page.wait_for_function("document.querySelector('#schMsg').textContent.includes('aggiornato')")
    one = await js(page, read)
    if not one.startswith(OWN) or "Il mio requisito\r\n" not in one or one.replace("\r\n", "").count("\n"):
        fail("file: the user's notes changed, the entry is missing or line endings are mixed")
    await js(page, "async()=>{const o=await (await window.__h.getFile()).text(),w=await window.__h.createWritable();await w.write(o+'nota aggiunta dopo\\r\\n');await w.close()}")
    await page.tap(f"#n-{q1} summary")
    await page.tap(f"#n-{q1} [data-na=del]")
    if await js(page, "id=>id in JSON.parse(localStorage.saa_note)", q1):
        fail("entry not removed")
    await page.tap("[data-sf=up]")
    await page.wait_for_function("document.querySelector('#schMsg').textContent.includes('aggiornato')")
    two = await js(page, read)
    if not two.startswith(OWN) or not two.endswith("nota aggiunta dopo\r\n") or "Il mio requisito" in two or two.count("===== SCHEMA") != 1:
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
    own = {"q-0005": {"t": "mio", "d": "2026-12-24"}}
    if await imp(own) != own:
        fail("schema lost when importing progress")
    if await imp(None) != {"q-0003": {"t": "", "d": ""}}:
        fail("older progress file: schema not started from its mistakes")
    if await imp({"q-0005": {"t": 3, "d": ""}}) is not None:
        fail("broken schema accepted by the import")
    if errors:
        fail(f"page errors: {errors}")
    await ctx.close()


async def main():
    bad = []
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        await asyncio.gather(*[run(browser, s, bad) for s in ("light", "dark")])
        await browser.close()
    print("\n".join(bad) if bad else "OK: practice flow, schema, linked file and import")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
