#!/usr/bin/env python3
"""Glossary and FAQ test (docs/specs/023-feynman-lessons.md, User Story 5) on a 360 px phone, light and dark.

Checks: "Glossario" tab from home and atlas; "Glossario" button in practice, return to the same question;
hidden during a sprint in progress; every card shows the sections in the order of contracts/ui.md §4;
a relation opens the target card; search "flow logs" finds Amazon VPC with the feature highlighted;
category filter; "Sintesi" blocks with aligned arrows; FAQ links; Markdown export as in
contracts/export-md.md, without personal data; print view; works offline once loaded;
44 px targets; no horizontal scroll.

Run:  python3 -m http.server 8791 --directory public   (in another terminal)
      python3 tests/glossary_test.py
"""
import asyncio
import json
import sys
from pathlib import Path
from playwright.async_api import async_playwright

URL = "http://localhost:8791/index.html"
ROOT = Path(__file__).resolve().parent.parent
LEARN = json.loads((ROOT / "public" / "learn.json").read_text(encoding="utf-8"))
BANK = json.loads((ROOT / "public" / "bank.json").read_text(encoding="utf-8"))
GL, FAQ, PAT = LEARN["glossary"], LEARN["faq"], LEARN.get("patterns", {})
ORDER = ["In una riga", "Cosa ha", "Cosa non ha / non fa", "Funzionalità chiave", "Correlazioni",
         "Trucchi per l'esame", "Requisito → Servizio → Funzionalità", "Note", "Confronti"]


async def js(page, expr):
    return await page.evaluate(expr)


async def open_app(browser, scheme, seed=None):
    ctx = await browser.new_context(viewport={"width": 360, "height": 780}, has_touch=True, is_mobile=True,
                                    color_scheme=scheme, accept_downloads=True)
    page = await ctx.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    if seed:
        await ctx.add_init_script(
            "if(!sessionStorage.getItem('seeded')){sessionStorage.setItem('seeded','1');"
            + "".join(f"localStorage.setItem({json.dumps(k)},{json.dumps(json.dumps(v))});" for k, v in seed.items())
            + "}")
    await page.goto(URL)
    await page.wait_for_function("!document.querySelector('#goPrac').disabled")
    await page.wait_for_function("!document.querySelector('#tabGl').classList.contains('hide')")
    return ctx, page, errors


async def run(browser, scheme, failures):
    def fail(msg):
        failures.append(f"[{scheme}] {msg}")

    ctx, page, errors = await open_app(browser, scheme, {"saa_hist": [{"t": "01/12 10:00", "m": "Esame", "c": 1, "n": 2, "s": 550}]})
    # Tab from the home; every card has the sections in the fixed order.
    await page.tap('#tabs button[data-v="gl"]')
    if await js(page, "document.querySelector('#gl').classList.contains('hide')"):
        fail("Glossario tab does not open the glossary")
    if await js(page, "!document.querySelector('#glBack').classList.contains('hide')"):
        fail("'Torna alla domanda' shown when opened from the home")
    n = await js(page, "document.querySelectorAll('#glList details.glc').length")
    if n != len(GL) or f"{len(GL)} schede" not in await page.text_content("#glN"):
        fail(f"{n} cards shown, expected {len(GL)}")
    heads = await js(page, "[...document.querySelectorAll('#glList details.glc')].map(d=>[...d.querySelectorAll('.glb > h4')].map(h=>h.textContent))")
    for k, hs in zip(sorted(GL, key=lambda x: GL[x]["name"]), heads):
        pos = [ORDER.index(h) for h in hs if h in ORDER]
        if pos != sorted(pos) or not {"In una riga", "Cosa ha", "Cosa non ha / non fa", "Trucchi per l'esame", "Requisito → Servizio → Funzionalità"} <= set(hs):
            fail(f"card {k}: sections {hs}")
    refs = await js(page, "[...document.querySelectorAll('#glList details.glc')].every(d=>d.querySelector('.src a'))")
    if not refs:
        fail("a card has no source link")
    # Relation → target card in the sheet.
    await page.tap("#glList details.glc >> nth=0 >> summary")
    rel = await page.query_selector("#glList details.glc[open] .rel [data-sh^='gl:']")
    if rel:
        target = (await rel.get_attribute("data-sh"))[3:]
        await rel.tap()
        if await page.text_content("#shT") != GL[target]["name"]:
            fail(f"relation opens {await page.text_content('#shT')!r}, expected {GL[target]['name']!r}")
        await page.tap("#shX")
    else:
        fail("first card has no relation button")
    # Search through a feature alias.
    await page.fill("#glQ", "flow logs")
    names = await js(page, "[...document.querySelectorAll('#glList .gn')].map(e=>e.textContent)")
    hl = await js(page, "[...document.querySelectorAll('#glList li.hl')].map(e=>e.textContent)")
    if "Amazon VPC" not in names or not any("VPC Flow Logs" in h for h in hl):
        fail(f"search 'flow logs': {names}, highlighted {hl}")
    await page.fill("#glQ", "")
    await page.select_option("#glCat", "networking")
    nn = await js(page, "document.querySelectorAll('#glList details.glc').length")
    if not 0 < nn < len(GL) or nn != sum(g["cat"] == "networking" for g in GL.values()):
        fail(f"category filter: {nn} cards")
    await page.select_option("#glCat", "")
    # Sintesi: aligned arrows in each block.
    await page.tap("#glTabs [data-gt='s']")
    blocks = await js(page, "[...document.querySelectorAll('#glList pre.tree')].map(p=>p.textContent)")
    if not blocks:
        fail("Sintesi: no blocks")
    for b in blocks:
        cols = {line.index("→") for line in b.split("\n")}
        if len(cols) != 1:
            fail(f"Sintesi: arrows not aligned in {b.splitlines()[0]!r}")
    # FAQ with links.
    await page.tap("#glTabs [data-gt='f']")
    nf = await js(page, "document.querySelectorAll('#glList details.faq').length")
    if nf != len(FAQ):
        fail(f"FAQ: {nf} items, expected {len(FAQ)}")
    await page.tap("#glList details.faq >> nth=0 >> summary")
    await page.tap("#glList details.faq[open] [data-sh] >> nth=0")
    if await js(page, "document.querySelector('#sheet').classList.contains('hide')"):
        fail("FAQ link does not open the sheet")
    await page.tap("#shX")
    # Exam patterns (spec 025): grouped list, search, service link to its card.
    await page.tap("#glTabs [data-gt='p']")
    npat = await js(page, "document.querySelectorAll('#glList details.pat').length")
    if npat != len(PAT) or npat < 40:
        fail(f"patterns: {npat} shown, expected {len(PAT)} (>= 40)")
    groups = await js(page, "[...document.querySelectorAll('#glList h3.glsh')].map(h=>h.textContent)")
    if len(groups) != len({p['group'] for p in PAT.values()}):
        fail(f"patterns: groups {groups}")
    await page.fill("#glQ", "NAT gateway")
    nn = await js(page, "document.querySelectorAll('#glList details.pat').length")
    want = sum(1 for p in PAT.values() if "nat gateway" in (p["req"] + " " + p["arch"] + " " + p["trap"]).lower())
    if nn < 1 or nn > want + 2:
        fail(f"patterns search 'NAT gateway': {nn}")
    await page.fill("#glQ", "")
    await js(page, "document.querySelector('#glQ').dispatchEvent(new Event('input'))")
    await page.tap("#glList details.pat >> nth=0 >> summary")
    if not await js(page, "!!document.querySelector('#glList details.pat[open] a[href=\"credits.txt\"]')"):
        fail("pattern without provenance link")
    await page.tap("#glList details.pat[open] [data-sh^='gl:'] >> nth=0")
    if await js(page, "document.querySelector('#sheet').classList.contains('hide')"):
        fail("pattern service link does not open the glossary card")
    await page.tap("#shX")
    if await js(page, "document.documentElement.scrollWidth > 360"):
        fail("horizontal scroll in the patterns")
    await page.tap("#glTabs [data-gt='c']")
    # Touch targets and width.
    hs = await js(page, "[...document.querySelectorAll('#glTabs button, #glMd, #glPr, #glQ, #glList summary')].map(b=>b.getBoundingClientRect().height)")
    if min(hs) < 44:
        fail(f"glossary control {min(hs):.0f}px high (< 44)")
    if await js(page, "document.documentElement.scrollWidth > 360"):
        fail("horizontal scroll in the glossary")
    # Markdown export, offline once loaded.
    await ctx.set_offline(True)
    async with page.expect_download() as dl:
        await page.tap("#glMd")
    d = await dl.value
    text = Path(await d.path()).read_text(encoding="utf-8")
    await ctx.set_offline(False)
    if not d.suggested_filename.startswith("saa-glossario-") or not d.suggested_filename.endswith(".md"):
        fail(f"export file name {d.suggested_filename!r}")
    for must in ("# Glossario SAA-C03", "## 🎯 Sintesi da memorizzare", "```text", "└── ", "## Schede", "### Amazon VPC",
                 "**Cosa non ha / non fa**", "## Pattern d'esame", "## FAQ", "## Confronti", "| Service | What it does | Question it answers | Keywords |"):
        if must not in text:
            fail(f"export: missing {must!r}")
    if "saa_hist" in text or "550" in text.split("## Schede")[0]:
        fail("export contains personal data")
    if text.count("```") % 2:
        fail("export: unbalanced code fences")
    # Print view: every card open, bars and buttons hidden.
    await js(page, "window.print=()=>{}")
    await page.tap("#glPr")
    closed = await js(page, "[...document.querySelectorAll('#glList details')].filter(d=>!d.open).length")
    if closed:
        fail(f"print: {closed} cards not expanded")
    await page.emulate_media(media="print")
    hidden = await js(page, "['.strip','#glMd','#glTabs'].map(s=>getComputedStyle(document.querySelector(s)).display)")
    if any(h != "none" for h in hidden):
        fail(f"print: bars/buttons still visible {hidden}")
    await page.emulate_media(media="screen")
    await js(page, "dispatchEvent(new Event('afterprint'))")
    # From the atlas.
    await page.tap('#tabs button[data-v="atlas"]')
    await page.tap('#tabs button[data-v="gl"]')
    if await js(page, "document.querySelector('#gl').classList.contains('hide')"):
        fail("Glossario tab does not open from the atlas")
    failures.extend(f"[{scheme}] page error {e}" for e in errors)
    await ctx.close()

    # From practice and back to the same question; hidden during a sprint.
    ctx, page, errors = await open_app(browser, scheme)
    await page.tap("#goPrac")
    await page.tap("#opts .opt >> nth=0")
    q = BANK[[x["question"] for x in BANK].index(await page.text_content("#qText"))]
    for i in range(1, len(q["answers"])):
        await page.tap(f"#opts .opt >> nth={i}")
    await page.tap("#check")
    before = await js(page, "[document.querySelector('#qText').textContent,document.querySelector('#exp').innerHTML,document.querySelector('#qpos').textContent]")
    if await js(page, "document.querySelector('#tbGl').classList.contains('hide')"):
        fail("Glossario button missing in practice")
    await page.tap("#tbGl")
    if await js(page, "document.querySelector('#glBack').classList.contains('hide')"):
        fail("'Torna alla domanda' missing when opened from practice")
    await page.tap("#glRet")
    after = await js(page, "[document.querySelector('#qText').textContent,document.querySelector('#exp').innerHTML,document.querySelector('#qpos').textContent]")
    if before != after:
        fail("practice question changed after visiting the glossary")
    await page.tap("#quit")
    await page.tap("#goSprint")
    vis = await js(page, "[!document.querySelector('#tbGl').classList.contains('hide'), !document.querySelector('#tabs').classList.contains('hide')]")
    if any(vis):
        fail(f"glossary reachable during a sprint {vis}")
    failures.extend(f"[{scheme}] page error {e}" for e in errors)
    await ctx.close()


async def main() -> int:
    failures = []
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        for scheme in ("light", "dark"):
            await run(browser, scheme, failures)
        await browser.close()
    for f in failures:
        print("FAIL", f)
    print("OK" if not failures else f"{len(failures)} failure(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
